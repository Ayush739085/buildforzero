<div align="center">

# 🚀 BuildForZero

### Build Anything for ₹0.

A sleek, searchable, and filterable directory of 1,470+ free developer tools, hosting, APIs, databases, and services across 57 categories.

[![Live Demo](https://img.shields.io/badge/Live%20Demo-Visit%20Site-22d3ee?style=for-the-badge&logo=githubpages&logoColor=white)](https://ayush739085.github.io/buildforzero/)
[![CI / Tests](https://img.shields.io/badge/CI-Passing-34d399?style=for-the-badge&logo=githubactions&logoColor=white)](.github/workflows/ci.yml)
[![Weekly Sync](https://img.shields.io/badge/Data-Auto%20Synced%20Weekly-6366f1?style=for-the-badge&logo=github)](.github/workflows/update.yml)
[![License](https://img.shields.io/badge/License-MIT-34d399?style=for-the-badge)](#license)

</div>

---

## ✨ Features

- **Massive Directory**: 1,470+ free developer tools across 57 categories, weekly auto-updated from [`ripienaar/free-for-dev`](https://github.com/ripienaar/free-for-dev).
- **Advanced Filtering & Search**: Instant search across names, descriptions, categories, and tags with `Ctrl + K` or `/` shortcuts.
- **Robust Sort Options**: Sort results by **Default / Relevance**, **Name A–Z**, **Name Z–A**, **By Category**, or **Most Tagged**.
- **URL State Sync**: Filters, search queries, tags, and sort options are automatically synchronized to URL query parameters (`?q=...&cat=...&tag=...&sort=...`) for easy sharing.
- **Session-Only Bookmarks & Stack Builder**: Bookmark tools in-memory for the current session, build technology stacks, visualize relationships with Mermaid diagrams, and export/share your stack as Markdown + JSON.
- **Offline-Ready PWA**: Fully functional offline caching and service worker (`service-worker.js`) support with app manifest.
- **Robust Error & Empty States**: Graceful failure handling with retry capabilities and helpful empty states.

---

## 🛠 Tech Stack

| Layer | Technology |
|---|---|
| Frontend | HTML5, Tailwind CSS (CDN), Vanilla JavaScript |
| Styling | Custom CSS (glassmorphic dark theme, glow, responsive grid) |
| Data pipeline | Python 3 (`urllib`, standard library only) |
| Testing & QA | Python `unittest` suite, health check validation script |
| Automation | GitHub Actions (CI/CD + weekly parser sync) |
| Hosting | GitHub Pages |

---

## 📁 Project Structure

```
buildforzero/
├── parser.py                      # Fetches & parses the free-for-dev README
├── health_check.py                # Dataset validation script
├── data/tools.json                # Generated dataset consumed by the UI
├── data/tools.js                  # Fallback dataset for file:// protocol
├── index.html                     # Single-page application UI & logic
├── assets/style.css               # Custom design system styles
├── service-worker.js              # PWA offline cache service worker
├── manifest.json                  # PWA web app manifest
├── tests/
│   └── test_parser.py             # Parser unit test suite
├── .github/workflows/
│   ├── ci.yml                     # Automated test & health check pipeline
│   └── update.yml                 # Weekly automated data refresh pipeline
└── LICENSE                        # MIT License
```

---

## ⚙️ Local Development

**Requirements:** Python 3.9+ and a modern browser.

```bash
# 1. Clone the repository
git clone https://github.com/Ayush739085/buildforzero.git
cd buildforzero

# 2. Regenerate the dataset from the live source (optional)
python parser.py

# 3. Serve the site locally (required so fetch() can load data/tools.json)
python -m http.server 8000
```

Then open **http://localhost:8000** in your browser.

> **Note:** Opening `index.html` directly from the file system will block `data/tools.json` in some browsers. Use the local server above.

---

## 🧪 Testing & Health Checks

Run the parser unit tests:
```bash
python -m unittest discover -s tests -v
```

Run the dataset health check:
```bash
python health_check.py
```

---

## 🌐 Deploy to GitHub Pages

1. Push this repository to `Ayush739085/buildforzero`.
2. Go to **Settings → Pages**.
3. Under **Build and deployment**, choose **Deploy from a branch**, select `main`, and choose `/ (root)`.
4. Your site will be live at `https://ayush739085.github.io/buildforzero/`.

---

## 🙏 Attribution

Data sourced and inspired from [`ripienaar/free-for-dev`](https://github.com/ripienaar/free-for-dev), a curated list of free-tier software, services and resources. All tool names, links and descriptions remain the property of their respective owners.

---

## 📄 License

Released under the [MIT License](LICENSE).
