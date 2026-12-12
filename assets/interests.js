const viewer = document.querySelector(".plate-view");

if (typeof viewer.showModal === "function") {
  for (const button of document.querySelectorAll(".plate-zoom")) {
    const section = button.closest("section, article");
    const image = section.querySelector("img");
    button.addEventListener("click", () => {
      viewer.querySelector("h2").textContent = section.querySelector("h2, h3").textContent;
      const enlarged = image.cloneNode();
      enlarged.loading = "eager";
      const hasDetail = !!image.dataset.detail;
      enlarged.src = image.dataset.detail || image.src.replace(/#thumbnail$/, "");
      viewer.classList.toggle("brain", hasDetail);
      viewer.querySelector(".brain-note").hidden = !hasDetail;
      viewer.querySelector(".brain-sources").hidden = !hasDetail;
      viewer.classList.toggle("wide", section.classList.contains("approach"));
      viewer.querySelector(".plate").replaceChildren(enlarged);
      viewer.showModal();
    });
    button.hidden = false;
  }

  viewer.addEventListener("click", event => {
    if (event.target === viewer) viewer.close();
  });
}
