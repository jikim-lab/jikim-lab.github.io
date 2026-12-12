const filters = document.querySelector(".filters");
const year = filters.querySelector("#year");
const buttons = filters.querySelectorAll("[data-filter]");
const reset = filters.querySelector("#reset-filters");
const count = filters.querySelector("#count");
const papers = document.querySelectorAll(".paper-archive .paper");

function updatePapers() {
  const selected = [...buttons].filter(button => button.getAttribute("aria-pressed") === "true");
  let visible = 0;
  for (const paper of papers) {
    const matchesYear = !year.value || paper.dataset.year === year.value;
    const matchesFilters = selected.every(button =>
      paper.dataset[button.dataset.filter] === button.dataset.value
    );
    paper.hidden = !(matchesYear && matchesFilters);
    if (!paper.hidden) visible++;
  }
  count.textContent = visible + (visible === 1 ? " publication" : " publications");
  reset.hidden = !year.value && !selected.length;
  document.querySelector("#no-results").hidden = visible !== 0;
  for (const button of buttons) {
    const definition = button.getAttribute("aria-describedby");
    if (definition) document.getElementById(definition).hidden = !selected.includes(button);
  }
}

for (const button of buttons) {
  button.addEventListener("click", () => {
    const wasPressed = button.getAttribute("aria-pressed") === "true";
    for (const other of buttons) {
      if (other.dataset.filter === button.dataset.filter) {
        other.setAttribute("aria-pressed", String(other === button && !wasPressed));
      }
    }
    updatePapers();
  });
}
year.addEventListener("change", updatePapers);
reset.addEventListener("click", () => {
  year.value = "";
  for (const button of buttons) button.setAttribute("aria-pressed", "false");
  year.focus();
  updatePapers();
});
window.addEventListener("pageshow", updatePapers);
filters.hidden = false;
updatePapers();
