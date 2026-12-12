const viewer = document.querySelector(".plate-view");

if (typeof viewer.showModal === "function") {
  for (const button of document.querySelectorAll(".interest-grid .plate button")) {
    const section = button.closest("section");
    const image = section.querySelector("img");
    button.addEventListener("click", () => {
      viewer.querySelector("h2").textContent = section.querySelector("h2").textContent;
      viewer.querySelector(".plate").replaceChildren(image.cloneNode());
      viewer.querySelector(".plate-credit").hidden = !button.parentElement.hasAttribute("data-illustration");
      viewer.showModal();
    });
    button.hidden = false;
  }

  viewer.addEventListener("click", event => {
    if (event.target === viewer) viewer.close();
  });
}
