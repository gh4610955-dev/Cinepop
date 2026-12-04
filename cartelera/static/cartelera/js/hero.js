
document.addEventListener("DOMContentLoaded", () => {

    const hero = document.querySelector(".hero");

    if (!hero) {
        console.error("No se encontró .hero");
        return;
    }

    const imagenes = [
        hero.dataset.imagen1,
        hero.dataset.imagen2,
        hero.dataset.imagen3
    ].filter(Boolean);

    console.log("Imágenes cargadas:", imagenes);

    if (imagenes.length < 2) {
        console.error("No hay suficientes imágenes");
        return;
    }

    let indice = 0;

    function cambiarFondo() {
        hero.style.setProperty(
            "--hero-image",
            `url("${imagenes[indice]}")`
        );

        console.log("Imagen actual:", imagenes[indice]);
    }

    cambiarFondo();

    setInterval(() => {
        indice = (indice + 1) % imagenes.length;
        cambiarFondo();
    }, 6000);

});
