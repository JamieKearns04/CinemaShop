const buttons = document.querySelectorAll("[data-slideshow-button]")

buttons.forEach(buttons => {
    buttons.addEventListener("click", () => {
        const offset = buttons.dataset.slideshowButton === "next" ? 1 : -1
        const slides = buttons.closest("[data-slideshow]").querySelector("[data-slides]")
        const activeSlide = slides.querySelector("[data-active]")

        let newIndex = [...slides.children].indexOf(activeSlide) + offset

        if (newIndex < 0) {
            newIndex = slides.children.length - 1
        }

        if (newIndex >= slides.children.length) {
            newIndex = 0
        }

        slides.children[newIndex].dataset.active = true
        delete activeSlide.dataset.active

        console.log("im here")
    })
})