// Home and Search pages: search form checks and the less-known results button.

const searchForm = document.querySelector("#search-form");
const searchInput = searchForm.querySelector("input");
const searchButton = searchForm.querySelector("button");

searchForm.addEventListener("submit", (event) => {
    // "required" stops an empty search, but not one that is only spaces.
    if (searchInput.value.trim() === "") {
        event.preventDefault();
        searchInput.value = "";
        searchInput.focus();
        return;
    }
    searchButton.disabled = true;
    searchButton.textContent = "Searching...";
});

// Reset the button when the browser's Back button returns to this page.
window.addEventListener("pageshow", () => {
    searchButton.disabled = false;
    searchButton.textContent = "Search";
});

// This button only exists when a page of results has less-known games.
const lessKnownButton = document.querySelector("#less-known-button");
const lessKnownResults = document.querySelector("#less-known-results");

if (lessKnownButton) {
    lessKnownButton.addEventListener("click", () => {
        lessKnownResults.hidden = !lessKnownResults.hidden;
        lessKnownButton.setAttribute("aria-expanded", !lessKnownResults.hidden);
        lessKnownButton.textContent = lessKnownResults.hidden
            ? `Show ${lessKnownButton.dataset.label}`
            : `Hide ${lessKnownButton.dataset.label}`;
    });
}
