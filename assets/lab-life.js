const album = document.querySelector(".album-view");

if (typeof album.showModal === "function") {
  const frame = album.querySelector(".album-image");
  const controls = album.querySelector(".album-controls");
  let photos, position;

  function showPhoto(index) {
    position = (index + photos.length) % photos.length;
    const image = photos[position].cloneNode();
    image.loading = "eager";
    frame.replaceChildren(image);
    controls.querySelector("span").textContent = (position + 1) + " / " + photos.length;
  }

  for (const link of document.querySelectorAll(".photos a")) {
    link.setAttribute("aria-haspopup", "dialog");
    link.addEventListener("click", event => {
      if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
      event.preventDefault();
      const entry = link.closest(".event");
      photos = [...entry.querySelectorAll("img")];
      album.querySelector("h2").textContent = entry.querySelector("h2").textContent;
      controls.hidden = photos.length === 1;
      showPhoto(photos.indexOf(link.querySelector("img")));
      album.showModal();
    });
  }

  for (const button of controls.querySelectorAll("button")) {
    button.addEventListener("click", () => showPhoto(position + Number(button.dataset.step)));
  }
  album.addEventListener("keydown", event => {
    if (event.key === "ArrowRight") showPhoto(position + 1);
    if (event.key === "ArrowLeft") showPhoto(position - 1);
  });
  album.addEventListener("click", event => {
    if (event.target === album) album.close();
  });
}
