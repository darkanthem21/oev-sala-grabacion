/* US-18: el tooltip del mapa de presión. El contenedor del mapa se desplaza
 * de lado en el celular (overflow-x), y eso recorta lo que sobresale de él: el
 * tooltip de la primera fila o de las columnas de los extremos. Por eso se
 * muestra en un solo elemento fijo, fuera del mapa, encima de la celda o
 * debajo si no cabe, y siempre dentro de la ventana. El contenido es el
 * `.dato` de la celda, que sin este script se ve con CSS.
 *
 * Escucha desde document: htmx reemplaza el dashboard al filtrar. */
(function () {
  const MARGEN = 8;
  const SEPARACION = 6;
  let flotante = null;

  function crear() {
    flotante = document.createElement("div");
    flotante.className = "dato-flotante";
    flotante.setAttribute("aria-hidden", "true");
    document.body.append(flotante);
  }

  function mostrar(celda) {
    const dato = celda.querySelector(".dato");
    if (!dato) return;
    if (!flotante?.isConnected) crear();
    flotante.innerHTML = dato.innerHTML;
    flotante.hidden = false;
    const r = celda.getBoundingClientRect();
    const w = flotante.offsetWidth, h = flotante.offsetHeight;
    let top = r.top - h - SEPARACION;
    if (top < MARGEN) top = r.bottom + SEPARACION;
    const left = Math.min(Math.max(r.left + r.width / 2 - w / 2, MARGEN), innerWidth - w - MARGEN);
    flotante.style.left = left + "px";
    flotante.style.top = Math.min(top, innerHeight - h - MARGEN) + "px";
  }

  function ocultar() {
    if (flotante) flotante.hidden = true;
  }

  document.documentElement.classList.add("con-dato-flotante");
  document.addEventListener("pointerover", (e) => {
    const celda = e.target.closest?.(".mapa .celda");
    if (celda) mostrar(celda);
  });
  document.addEventListener("pointerout", (e) => {
    const celda = e.target.closest?.(".mapa .celda");
    if (celda && !celda.contains(e.relatedTarget)) ocultar();
  });
  // Lo que se desplace bajo el tooltip lo dejaría flotando lejos de su celda.
  addEventListener("scroll", ocultar, true);
  document.addEventListener("htmx:beforeSwap", ocultar);
})();
