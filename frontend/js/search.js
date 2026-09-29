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

    return { init, performSearch };
})();

document.addEventListener("DOMContentLoaded", () => {
    Search.init();
});
