// Navegador mínimo para las pruebas: lo arranca navegador.py con Node, sin dependencias.
// Recibe por la entrada estándar una página ya convertida en árbol, los scripts que carga,
// lo que el navegador tenía guardado y las acciones de la persona. Devuelve por la salida
// lo guardado y cómo quedó el formulario. Imita solo lo que usa el check-out: un script que
// pida otra cosa falla con un error que dice qué falta aquí.
"use strict";
const vm = require("node:vm");
const { pagina, scripts, guardado, acciones } = JSON.parse(require("node:fs").readFileSync(0, "utf8"));

class Evento {
  constructor(type, opciones = {}) { this.type = type; Object.assign(this, { bubbles: false, defaultPrevented: false }, opciones); }
  preventDefault() { this.defaultPrevented = true; }
  stopPropagation() { this.detenido = true; }
}
class Emisor {
  #oyentes = [];
  addEventListener(tipo, oyente) { this.#oyentes.push([tipo, oyente]); }
  removeEventListener(tipo, oyente) { this.#oyentes = this.#oyentes.filter(([t, o]) => t !== tipo || o !== oyente); }
  dispatchEvent(evento) {
    evento.target ??= this;
    for (let nodo = this; nodo; nodo = evento.bubbles && !evento.detenido ? nodo.parentNode ?? null : null) nodo.atender(evento);
    return !evento.defaultPrevented;
  }
  atender(evento) {
    for (const [tipo, oyente] of [...this.#oyentes]) if (tipo === evento.type) (oyente.handleEvent ?? oyente).call(this, evento);
  }
}

const camello = nombre => nombre.replace(/-(\w)/g, (_, letra) => letra.toUpperCase());
const guiones = nombre => nombre.replace(/[A-Z]/g, letra => `-${letra.toLowerCase()}`);

// Selectores: listas con comas de compuestos (`tag#id.clase[atributo="valor"]:checked`) unidos por espacios.
function cumple(nodo, selector) {
  return selector.split(",").some(uno => {
    const partes = uno.trim().split(/\s+/);
    if (!compuesto(nodo, partes.pop())) return false;
    for (let padre = nodo.parentNode; partes.length; padre = padre.parentNode) {
      if (!padre) return false;
      if (compuesto(padre, partes.at(-1))) partes.pop();
    }
    return true;
  });
}
function compuesto(nodo, texto) {
  const piezas = texto.match(/^[\w*-]+|#[\w-]+|\.[\w-]+|\[[\w-]+(?:[\^*$]?="?[^"\]]*"?)?\]|:checked|:disabled/g) ?? [];
  if (piezas.join("") !== texto) throw new Error(`navegador.js no entiende el selector «${texto}»`);
  return piezas.every(pieza => {
    if (pieza[0] === "#") return nodo.id === pieza.slice(1);
    if (pieza[0] === ".") return nodo.classList.contains(pieza.slice(1));
    if (pieza[0] === ":") return nodo[pieza.slice(1)] === true;
    if (pieza[0] !== "[") return pieza === "*" || nodo.localName === pieza;
    const [, nombre, operador, valor] = pieza.match(/^\[([\w-]+)(?:([\^*$]?=)"?([^"\]]*)"?)?\]$/);
    const actual = nodo.getAttribute(nombre);
    if (actual === null || !operador) return actual !== null;
    return { "=": actual === valor, "^=": actual.startsWith(valor), "$=": actual.endsWith(valor), "*=": actual.includes(valor) }[operador];
  });
}

class Elemento extends Emisor {
  constructor(etiqueta, atributos = {}) {
    super();
    this.localName = etiqueta; this.tagName = etiqueta.toUpperCase();
    this.atributos = { ...atributos }; this.hijos = []; this.parentNode = null; this.style = {};
    this.hidden = "hidden" in atributos; this.disabled = "disabled" in atributos; this.required = "required" in atributos;
    this.checked = "checked" in atributos; this.files = [];
    this.valor = null; this.mensaje = "";
    this.dataset = new Proxy({}, {
      get: (_, n) => typeof n === "string" ? this.atributos[`data-${guiones(n)}`] : undefined,
      set: (_, n, v) => { this.atributos[`data-${guiones(n)}`] = String(v); return true; },
      has: (_, n) => `data-${guiones(String(n))}` in this.atributos,
      deleteProperty: (_, n) => delete this.atributos[`data-${guiones(n)}`],
      ownKeys: () => Object.keys(this.atributos).filter(a => a.startsWith("data-")).map(a => camello(a.slice(5))),
      getOwnPropertyDescriptor: (_, n) => ({ value: this.atributos[`data-${guiones(n)}`], enumerable: true, configurable: true }),
    });
    const clases = () => (this.atributos.class ?? "").split(/\s+/).filter(Boolean);
    const fijar = lista => { this.atributos.class = [...new Set(lista)].join(" "); };
    this.classList = {
      contains: c => clases().includes(c), add: (...c) => fijar([...clases(), ...c]),
      remove: (...c) => fijar(clases().filter(x => !c.includes(x))),
      toggle: (c, si = !clases().includes(c)) => { fijar(si ? [...clases(), c] : clases().filter(x => x !== c)); return si; },
    };
  }
  get id() { return this.atributos.id ?? ""; } set id(v) { this.atributos.id = v; }
  get name() { return this.atributos.name ?? ""; } set name(v) { this.atributos.name = v; }
  get className() { return this.atributos.class ?? ""; } set className(v) { this.atributos.class = v; }
  get type() {
    if (this.localName === "input") return this.atributos.type ?? "text";
    if (this.localName === "button") return this.atributos.type ?? "submit";
    return { select: "select-one", textarea: "textarea" }[this.localName] ?? this.atributos.type ?? "";
  }
  get options() { return this.querySelectorAll("option"); }
  get value() {
    if (this.valor !== null) return this.valor;
    if (this.localName === "textarea") return this.textContent.replace(/^\n/, "");
    if (this.localName === "option") return this.atributos.value ?? this.textContent.trim();
    if (this.localName === "select") return (this.options.find(o => "selected" in o.atributos) ?? this.options[0])?.value ?? "";
    return this.atributos.value ?? (["radio", "checkbox"].includes(this.type) ? "on" : "");
  }
  set value(v) { this.valor = String(v); }
  get children() { return this.hijos.filter(h => h instanceof Elemento); }
  get parentElement() { return this.parentNode; }
  get textContent() { return this.hijos.map(h => h instanceof Elemento ? h.textContent : h).join(""); }
  set textContent(v) { this.hijos = [String(v)]; }
  get form() { return this.closest("form"); }
  get elements() { return this.querySelectorAll("input, select, textarea, button"); }
  getAttribute(n) { return this.atributos[n] ?? null; }
  setAttribute(n, v) { this.atributos[n] = String(v); }
  hasAttribute(n) { return n in this.atributos; }
  removeAttribute(n) { delete this.atributos[n]; }
  setCustomValidity(v) { this.mensaje = v; }
  append(...nodos) { nodos.forEach(n => { if (n instanceof Elemento) { n.remove(); n.parentNode = this; } this.hijos.push(n); }); }
  prepend(...nodos) { nodos.reverse().forEach(n => { if (n instanceof Elemento) { n.remove(); n.parentNode = this; } this.hijos.unshift(n); }); }
  before(...nodos) { nodos.forEach(n => { n.remove?.(); n.parentNode = this.parentNode; this.parentNode.hijos.splice(this.parentNode.hijos.indexOf(this), 0, n); }); }
  remove() { if (this.parentNode) this.parentNode.hijos = this.parentNode.hijos.filter(h => h !== this); this.parentNode = null; }
  matches(s) { return cumple(this, s); }
  closest(s) { for (let n = this; n; n = n.parentNode) if (cumple(n, s)) return n; return null; }
  contains(n) { for (; n; n = n.parentNode) if (n === this) return true; return false; }
  querySelectorAll(s) { return this.children.flatMap(h => [...(cumple(h, s) ? [h] : []), ...h.querySelectorAll(s)]); }
  querySelector(s) { return this.querySelectorAll(s)[0] ?? null; }
  focus() {} scrollIntoView() {}
}

class Almacen {
  constructor(datos) { this.datos = new Map(Object.entries(datos)); }
  get length() { return this.datos.size; }
  key(i) { return [...this.datos.keys()][i] ?? null; }
  getItem(k) { return this.datos.get(String(k)) ?? null; }
  setItem(k, v) { this.datos.set(String(k), String(v)); }
  removeItem(k) { this.datos.delete(String(k)); }
  clear() { this.datos.clear(); }
}

const armar = ([etiqueta, atributos, hijos]) => {
  const nodo = new Elemento(etiqueta, atributos);
  hijos.forEach(h => nodo.append(typeof h === "string" ? h : armar(h)));
  return nodo;
};
const documento = armar(pagina);
Object.assign(documento, {
  readyState: "interactive", visibilityState: "visible", documentElement: documento.querySelector("html"), body: documento.querySelector("body"),
  getElementById: id => documento.querySelector(`#${id}`), createElement: etiqueta => new Elemento(etiqueta), cookie: "",
});
const ventana = new Emisor();
documento.parentNode = null;
Object.assign(ventana, {
  window: ventana, self: ventana, document: documento, console, Event: Evento, CustomEvent: Evento, URL,
  sessionStorage: new Almacen(guardado.pestana), localStorage: new Almacen(guardado.equipo),
  navigator: { onLine: true }, setTimeout, clearTimeout, setInterval: () => 0, clearInterval: () => {}, queueMicrotask,
  location: { href: "http://testserver/", pathname: "/", search: "" },
});
["addEventListener", "removeEventListener", "dispatchEvent"].forEach(m => { ventana[m] = Emisor.prototype[m].bind(ventana); });
vm.createContext(ventana);

const conectar = hay => { ventana.navigator.onLine = hay; ventana.dispatchEvent(new Evento(hay ? "online" : "offline")); };
const campos = nombre => documento.querySelectorAll("input, select, textarea").filter(c => c.name === nombre);
const visible = nodo => { for (; nodo; nodo = nodo.parentNode) if (nodo.hidden) return false; return true; };
const hacer = {
  // Marca una opción o escribe en un campo, con los eventos que lanzaría la persona. Sin el campo en la página no hace nada.
  escribir(nombre, valor) {
    const lista = campos(nombre), campo = lista[0]?.type === "radio" ? lista.find(c => c.value === valor) : lista[0];
    if (!campo) return;
    if (campo.type === "radio") lista.forEach(c => { c.checked = c === campo; }); else campo.value = valor;
    ["input", "change"].forEach(tipo => campo.dispatchEvent(new Evento(tipo, { bubbles: true })));
  },
  cortar: () => conectar(false),
  volver: () => conectar(true),
  enviar: id => documento.getElementById(id)?.dispatchEvent(new Evento("submit", { bubbles: true, cancelable: true })),
};

(async () => {
  for (const { ruta, codigo } of scripts) vm.runInContext(codigo, ventana, { filename: ruta });
  documento.readyState = "complete";
  documento.dispatchEvent(new Evento("DOMContentLoaded", { bubbles: true }));
  ventana.dispatchEvent(new Evento("load"));
  ventana.dispatchEvent(new Evento("pageshow", { persisted: false }));
  for (const [accion, ...datos] of acciones) { hacer[accion](...datos); await new Promise(listo => setTimeout(listo)); }
  const formulario = documento.querySelectorAll("form").map(f => [f.id, Object.fromEntries(f.elements
    .filter(c => c.name && !c.disabled && !["file", "submit", "button"].includes(c.type) && (!["radio", "checkbox"].includes(c.type) || c.checked))
    .map(c => [c.name, c.value]))]);
  const visibles = [...new Set(documento.querySelectorAll("input, select, textarea").filter(c => c.type !== "hidden" && !c.disabled && visible(c)).map(c => c.name))];
  process.stdout.write(JSON.stringify({
    guardado: { pestana: Object.fromEntries(ventana.sessionStorage.datos), equipo: Object.fromEntries(ventana.localStorage.datos) },
    formularios: Object.fromEntries(formulario), visibles,
  }));
})();
