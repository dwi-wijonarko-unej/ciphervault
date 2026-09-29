const Search = (() => {
    let debounceTimer = null;
    const DEBOUNCE_DELAY = 300;

    function init() {
        const searchInput = document.getElementById("search-input");
        if (!searchInput) return;

        searchInput.addEventListener("input", (e) => {
            clearTimeout(debounceTimer);
            debounceTimer = setTimeout(() => {
                performSearch(e.target.value);
            }, DEBOUNCE_DELAY);
        });
    }

    async function performSearch(query) {
        try {
            const url = new URL("/files/search", window.location.origin);
            url.searchParams.set("q", query.trim());
            url.searchParams.set("page", "1");
            url.searchParams.set("per_page", "20");

            const response = await window.API.request(
                "GET",
                url.pathname + url.search,
            );
            renderResults(response);
        } catch (err) {
            console.error("Search error:", err);
            window.UI.toast(
                "Search failed: " + (err.message || "Unknown error"),
                "error",
            );
        }
    }

    function renderResults(data) {
        const container = document.getElementById("search-results");
        if (!container) return;

        if (!data || !data.items || data.items.length === 0) {
            container.innerHTML = `
        <div class="empty-state text-center py-12">
          <p class="text-muted">No files found matching your search.</p>
        </div>`;
            return;
        }

        const itemsHtml = data.items
            .map(
                (file) => `
      <div class="file-card p-4 border border-border rounded-lg hover:bg-surface-hover transition-colors">
        <div class="flex items-center justify-between">
          <div>
            <h4 class="font-medium text-primary">${escapeHtml(file.filename_original)}</h4>
            <p class="text-sm text-muted">${file.file_size_formatted || formatSize(file.file_size_original)} · ${file.mime_type}</p>
          </div>
          <a href="/files/${file.id}" class="text-sm text-primary hover:underline">View</a>
        </div>
      </div>
    `,
            )
            .join("");

        container.innerHTML = `
      <div class="space-y-3">
        <p class="text-sm text-muted">Found ${data.total} result${data.total !== 1 ? "s" : ""}</p>
        <div class="grid gap-3">${itemsHtml}</div>
      </div>
    `;
    }

    function formatSize(bytes) {
        if (bytes < 1024) return bytes + " B";
        if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + " KB";
        return (bytes / (1024 * 1024)).toFixed(1) + " MB";
    }

    function escapeHtml(text) {
        const div = document.createElement("div");
        div.textContent = text;
        return div.innerHTML;
    }

    function render(container, onSearchCallback) {
        if (!container) return;
        container.innerHTML = `
            <div class="search-component mb-4">
                <div class="relative">
                    <input id="search-input" type="text" placeholder="Search files..." class="w-full px-4 py-3 rounded-lg border border-border bg-surface text-primary focus:outline-none focus:ring-2 focus:ring-primary/20 transition-all" />
                    <svg class="absolute right-3 top-3.5 w-5 h-5 text-muted" xmlns="http://www.w3.org/2000/svg" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24"><circle cx="11" cy="11" r="8"/><line x1="21" y1="21" x2="16.65" y2="16.65"/></svg>
                </div>
                <div id="search-results" class="mt-3"></div>
            </div>
        `;

        const input = document.getElementById("search-input");
        if (!input) return;

        input.addEventListener("input", (e) => {
            clearTimeout(debounceTimer);
            const query = e.target.value.trim();
            if (query.length === 0) {
                document.getElementById("search-results").innerHTML = "";
                if (onSearchCallback) onSearchCallback("");
                return;
            }
            debounceTimer = setTimeout(async () => {
                try {
                    const url = new URL(
                        "/files/search",
                        window.location.origin,
                    );
                    url.searchParams.set("q", query);
                    url.searchParams.set("page", "1");
                    url.searchParams.set("per_page", "20");
                    const response = await window.API.request(
                        "GET",
                        url.pathname + url.search,
                    );
                    renderResults(response);
                    if (onSearchCallback) onSearchCallback(query);
                } catch (err) {
                    console.error("Search error:", err);
                }
            }, DEBOUNCE_DELAY);
        });
    }

    return { init, performSearch, render };
})();

document.addEventListener("DOMContentLoaded", () => {
    Search.init();
});

// Make Search globally available for app.js
window.Search = Search;
