<div align="center">

# 🚀 BuildForZero

### Build Anything for ₹0.

A sleek, searchable, and filterable directory of free developer tools, hosting, APIs and databases.

[![Live Demo](https://img.shields.io/badge/Live%20Demo-Visit%20Site-22d3ee?style=for-the-badge&logo=githubpages&logoColor=white)](https://ayush739085.github.io/buildforzero/)
[![Weekly Sync](https://img.shields.io/badge/Data-Auto%20Synced%20Weekly-6366f1?style=for-the-badge&logo=github)](.github/workflows/update.yml)
[![License](https://img.shields.io/badge/License-MIT-34d399?style=for-the-badge)](#license)

</div>

---

## ✨ Features

- **Live search** across names, descriptions, categories and tags, with `Ctrl + K` or `/` shortcuts
- **Smart tags** such as *No Credit Card*, *Free Tier*, *Open Source*, *API*, *AI/ML*, *Database* and *Hosting*
- **Category pills** with live tool counts and quick toggle chips for common filters
- **Saved stack** — bookmark tools locally in your browser with one click
- **Copy link** with instant toast feedback and one-click **Open Tool ↗**
- **Zero build step** — plain HTML, Tailwind via CDN and vanilla JavaScript
- **Automatic weekly refresh** via GitHub Actions

---

## 🛠 Tech Stack

| Layer | Technology |
|---|---|
| Frontend | HTML5, Tailwind CSS (CDN), Vanilla JavaScript |
| Styling | Custom CSS (glassmorphism, glow, animations) |
| Data pipeline | Python 3 (`urllib`, standard library only) |
| Automation | GitHub Actions (cron + manual dispatch) |
| Hosting | GitHub Pages |

---

## 📁 Project Structure

```
buildforzero/
├── parser.py                      # Fetches & parses the free-for-dev README
├── data/tools.json                # Generated dataset consumed by the UI
├── index.html                     # Single-page app
├── assets/style.css               # Custom glow, glass and motion styles
├── LICENSE                        # MIT License
└── .github/workflows/update.yml   # Weekly automated refresh
```

---

## ⚙️ Local Setup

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

## 🌐 Deploy to GitHub Pages

1. Push this repository to `Ayush739085/buildforzero`.
2. Go to **Settings → Pages**.
3. Under **Build and deployment**, choose **Deploy from a branch**, select `main`, and choose `/ (root)`.
4. Your site will be live at `https://ayush739085.github.io/buildforzero/`.

To enable the weekly sync, go to **Settings → Actions → General** and make sure **Workflow permissions** is set to *Read and write permissions*.

---

## 🙏 Attribution

Data sourced and inspired from [`ripienaar/free-for-dev`](https://github.com/ripienaar/free-for-dev), a curated list of free-tier software, services and resources. All tool names, links and descriptions remain the property of their respective owners.

---

## 📄 License

Released under the [MIT License](LICENSE).
