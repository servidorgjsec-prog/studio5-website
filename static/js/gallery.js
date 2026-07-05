document.addEventListener("DOMContentLoaded", () => {
    const photos = Array.from(document.querySelectorAll(".project-photo img")).map(img => img.src);
    const lightbox = document.getElementById("projectLightbox");
    const image = document.getElementById("lightboxImage");
    const counter = document.getElementById("lightboxCounter");
    const closeBtn = document.querySelector(".lightbox-close");
    const prevBtn = document.querySelector(".lightbox-prev");
    const nextBtn = document.querySelector(".lightbox-next");
    const slideshowBtn = document.getElementById("startSlideshow");
    let current = 0;

    function show(index) {
        if (!photos.length) return;
        current = (index + photos.length) % photos.length;
        image.src = photos[current];
        counter.textContent = `${current + 1} / ${photos.length}`;
        lightbox.classList.add("open");
        lightbox.setAttribute("aria-hidden", "false");
        document.body.classList.add("no-scroll");
    }

    function close() {
        lightbox.classList.remove("open");
        lightbox.setAttribute("aria-hidden", "true");
        document.body.classList.remove("no-scroll");
    }

    document.querySelectorAll(".project-photo").forEach(btn => {
        btn.addEventListener("click", () => show(Number(btn.dataset.index || 0)));
    });
    if (slideshowBtn) slideshowBtn.addEventListener("click", () => show(0));
    if (closeBtn) closeBtn.addEventListener("click", close);
    if (prevBtn) prevBtn.addEventListener("click", () => show(current - 1));
    if (nextBtn) nextBtn.addEventListener("click", () => show(current + 1));
    if (lightbox) lightbox.addEventListener("click", event => { if (event.target === lightbox) close(); });
    document.addEventListener("keydown", event => {
        if (!lightbox || !lightbox.classList.contains("open")) return;
        if (event.key === "Escape") close();
        if (event.key === "ArrowLeft") show(current - 1);
        if (event.key === "ArrowRight") show(current + 1);
    });
});
