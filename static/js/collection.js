// Collection page: filter the table, save status changes, and confirm removals.

const rows = document.querySelectorAll("#collection-table tbody tr");
const statusButtons = document.querySelectorAll("#status-filter button");
const platformFilter = document.querySelector("#platform-filter");
const titleFilter = document.querySelector("#title-filter");
const entryCount = document.querySelector("#entry-count");
const noMatches = document.querySelector("#no-matches");

let currentStatus = ""; // "" means all statuses

// Show only the rows that match all three filters.
function applyFilters() {
    const title = titleFilter.value.trim().toLowerCase();
    let shown = 0;

    rows.forEach((row) => {
        const matches =
            (currentStatus === "" || row.dataset.status === currentStatus) &&
            (platformFilter.value === "" || row.dataset.platform === platformFilter.value) &&
            row.dataset.title.toLowerCase().includes(title);
        row.hidden = !matches;
        if (matches) {
            shown++;
        }
    });

    statusButtons.forEach((button) => {
        const selected = button.dataset.status === currentStatus;
        button.classList.toggle("active", selected);
        button.setAttribute("aria-pressed", selected);
    });
    entryCount.textContent = `Showing ${shown} of ${rows.length}`;
    noMatches.hidden = shown > 0;
}

// Changing a status or removing an entry reloads the page, so remember the
// filters until the page comes back.
function rememberFilters() {
    sessionStorage.setItem("filters", JSON.stringify({
        status: currentStatus,
        platform: platformFilter.value,
        title: titleFilter.value,
    }));
}

function restoreFilters() {
    const saved = JSON.parse(sessionStorage.getItem("filters"));
    sessionStorage.removeItem("filters");
    if (saved) {
        currentStatus = saved.status;
        platformFilter.value = saved.platform;
        titleFilter.value = saved.title;
        if (platformFilter.selectedIndex === -1) {
            platformFilter.value = ""; // the last game on that platform was removed
        }
    } else {
        // The home page links here with a status, like /collection?status=playing
        const status = new URLSearchParams(location.search).get("status");
        if ([...statusButtons].some((button) => button.dataset.status === status)) {
            currentStatus = status;
        }
    }
}

// These elements only exist when the collection has entries.
if (rows.length > 0) {
    statusButtons.forEach((button) => {
        button.addEventListener("click", () => {
            currentStatus = button.dataset.status;
            applyFilters();
        });
    });
    platformFilter.addEventListener("change", applyFilters);
    titleFilter.addEventListener("input", applyFilters);

    document.querySelectorAll(".status-form select").forEach((select) => {
        select.addEventListener("change", () => {
            rememberFilters();
            select.form.submit();
        });
    });

    document.querySelectorAll(".delete-form").forEach((form) => {
        form.addEventListener("submit", (event) => {
            if (confirm(`Remove ${form.dataset.name} from your collection?`)) {
                rememberFilters();
            } else {
                event.preventDefault();
            }
        });
    });

    restoreFilters();
    applyFilters();
}
