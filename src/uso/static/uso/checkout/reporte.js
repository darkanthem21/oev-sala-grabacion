// La validación definitiva se ejecuta también en el servidor.
document.querySelectorAll(".checkout-pregunta").forEach(pregunta => {
  const evidencia = pregunta.querySelector(".checkout-evidencia");
  if (!evidencia) return;
  function actualizar() {
    const incumple = pregunta.querySelector('input[type="radio"]:checked')?.value === "no";
    evidencia.hidden = !incumple;
    evidencia.querySelectorAll("textarea, input").forEach(campo => {
      campo.required = incumple && campo.dataset.conservada !== "si";
      campo.disabled = !incumple;
      if (campo.name.startsWith("observacion_")) campo.minLength = 10;
    });
  }
  pregunta.querySelectorAll('input[type="radio"]').forEach(radio => radio.addEventListener("change", actualizar));
  actualizar();
});

const asistenciaForm = document.getElementById("asistencia-form");
if (asistenciaForm) {
  const boton = document.getElementById("continuar-asistencia");
  const actualizarAsistencia = () => {
    const noAsistio = asistenciaForm.querySelector('input[name="asistencia"]:checked')?.value === "no";
    const preview = Boolean(asistenciaForm.querySelector('input[name="secciones"]'));
    boton.textContent = noAsistio ? (preview ? "Probar inasistencia" : "Registrar inasistencia") : "Continuar al listado";
    if (preview) boton.value = noAsistio ? "probar" : "asistencia";
  };
  asistenciaForm.addEventListener("change", actualizarAsistencia);
  actualizarAsistencia();
}

const listadoAsistencia = document.getElementById("listado-asistencia");
if (listadoAsistencia) {
  const formulario = listadoAsistencia.closest("form");
  const actualizar = () => {
    const asistio = formulario.querySelector('input[name="asistencia"]:checked')?.value === "si";
    listadoAsistencia.hidden = !asistio;
    listadoAsistencia.disabled = !asistio;
  };
  formulario.querySelectorAll('input[name="asistencia"]').forEach(campo => campo.addEventListener("change", actualizar));
  actualizar();
}

// Mismo tope que forms.py. Las fotos del celular suelen pesar más: se achican antes de enviarlas.
const PESO_MAXIMO = 5 * 1024 * 1024;

// Dibujar la imagen ya mostrada conserva su orientación. Baja de tamaño solo lo necesario para no perder detalle.
async function achicar(imagen, nombre) {
  const lienzo = document.createElement("canvas");
  let escala = Math.min(1, 4096 / Math.max(imagen.naturalWidth, imagen.naturalHeight));
  for (let intento = 0; intento < 6; intento++, escala *= .75) {
    lienzo.width = Math.round(imagen.naturalWidth * escala);
    lienzo.height = Math.round(imagen.naturalHeight * escala);
    const dibujo = lienzo.getContext("2d");
    dibujo.fillStyle = "#fff"; // JPEG no tiene transparencia: sin fondo saldría negra.
    dibujo.fillRect(0, 0, lienzo.width, lienzo.height);
    dibujo.drawImage(imagen, 0, 0, lienzo.width, lienzo.height);
    const foto = await new Promise(listo => lienzo.toBlob(listo, "image/jpeg", .85));
    if (foto && foto.size <= PESO_MAXIMO) return new File([foto], `${nombre.replace(/\.[^.]*$/, "")}.jpg`, { type: "image/jpeg" });
  }
  return null;
}

document.querySelectorAll(".checkout-carga").forEach(carga => {
  const campo = carga.querySelector('input[type="file"]');
  const figura = carga.querySelector("figure");
  const imagen = figura.querySelector("img");
  const estado = carga.querySelector(".checkout-archivo-estado");
  let url = null;
  const limpiar = () => {
    if (url) URL.revokeObjectURL(url);
    url = null; figura.hidden = true; imagen.removeAttribute("src");
  };
  // Mismo marcado que Django da a un campo con error.
  const quitarError = () => {
    carga.querySelector(".errorlist")?.remove(); campo.setCustomValidity("");
    campo.removeAttribute("aria-invalid"); campo.removeAttribute("aria-describedby");
  };
  const rechazar = mensaje => {
    limpiar(); quitarError(); estado.textContent = "";
    const error = document.createElement("ul"), texto = document.createElement("li");
    error.className = "errorlist"; error.id = `${campo.id}_error`; error.setAttribute("role", "alert");
    texto.textContent = mensaje; error.append(texto); campo.before(error);
    campo.setCustomValidity(mensaje);
    campo.setAttribute("aria-invalid", "true"); campo.setAttribute("aria-describedby", error.id);
  };
  const mostrar = (archivo, nota = "") => {
    limpiar();
    imagen.onload = async () => {
      if (archivo.size <= PESO_MAXIMO) {
        campo.setCustomValidity(""); figura.hidden = false;
        estado.textContent = `${nota}Comprueba que la imagen permita fundamentar la observación registrada.`;
        return;
      }
      let foto = null, lista;
      try {
        lista = new DataTransfer();
        foto = await achicar(imagen, archivo.name);
      } catch { /* Sin memoria para el lienzo o navegador antiguo: se avisa abajo. */ }
      if (campo.files[0] !== archivo) return; // Mientras tanto se eligió otra.
      if (!foto) { rechazar("No se pudo achicar esta fotografía. Selecciona otra de hasta 5 MB."); return; }
      lista.items.add(foto); campo.files = lista.files;
      mostrar(foto, "La foto pesaba más de 5 MB y se achicó para poder enviarla. ");
    };
    imagen.onerror = () => rechazar("No se pudo mostrar esta imagen. Selecciona otra fotografía.");
    url = URL.createObjectURL(archivo); imagen.src = url;
    figura.querySelector("figcaption").textContent = archivo.name;
  };
  campo.addEventListener("change", () => {
    limpiar(); quitarError(); estado.textContent = "";
    const archivo = campo.files[0];
    if (!archivo) return;
    if (!["image/jpeg", "image/png", "image/webp"].includes(archivo.type)) { rechazar("Selecciona una imagen JPEG, PNG o WebP."); return; }
    if (archivo.size > PESO_MAXIMO) {
      estado.textContent = "Achicando la fotografía…";
      campo.setCustomValidity("Espera un momento: la fotografía se está achicando.");
    }
    mostrar(archivo);
  });
});

// Lo escrito queda en la pestaña: recargar, salir o cambiar la asistencia no lo borra.
// No se borra al enviar, porque sin señal el envío falla. Con el check-out hecho, el listado ya no se abre.
const conBorrador = document.querySelector("form[data-borrador]");
if (conBorrador) {
  const clave = `checkout:${conBorrador.dataset.borrador}`;
  const escritos = () => [...conBorrador.elements].filter(campo => campo.name && !["file", "hidden", "submit"].includes(campo.type));
  const restaurar = () => {
    const guardado = JSON.parse(sessionStorage.getItem(clave)) ?? {};
    escritos().filter(campo => campo.name in guardado).forEach(campo => {
      if (campo.type !== "radio") { campo.value = guardado[campo.name]; return; }
      campo.checked = campo.value === guardado[campo.name];
      if (campo.checked) campo.dispatchEvent(new Event("change", { bubbles: true })); // Muestra u oculta la evidencia.
    });
  };
  conBorrador.addEventListener("input", () => {
    const actuales = escritos().filter(campo => campo.type !== "radio" || campo.checked);
    sessionStorage.setItem(clave, JSON.stringify(Object.fromEntries(actuales.map(campo => [campo.name, campo.value]))));
  });
  // Al volver atrás el navegador puede mostrar la página como estaba, con respuestas más viejas que las guardadas.
  window.addEventListener("pageshow", evento => { if (evento.persisted) restaurar(); });
  // Las fotos no se pueden guardar ahí: el navegador pregunta antes de salir, salvo en la salida del propio envío.
  let enviando = false;
  conBorrador.addEventListener("submit", () => { enviando = true; });
  window.addEventListener("beforeunload", evento => {
    const hayFotos = [...conBorrador.querySelectorAll('input[type="file"]')].some(campo => campo.files.length);
    if (hayFotos && !enviando) evento.preventDefault();
    enviando = false;
  });
  restaurar();
}
