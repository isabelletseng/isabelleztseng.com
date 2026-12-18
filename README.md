# isabelleztseng.com

Source for [isabelleztseng.com](https://isabelleztseng.com), Isabelle Tseng's research and music site.

- `index.html`, `assets/` — the live site, as served
- `src/Main.dc.html` — page source (template + component logic)
- `build.py` — builds `index.html` from `src/` (`python3 build.py`)
- `asset-types.txt` — file extensions for the assets

Large media files are stored in `assets/` as `.partN` chunks and reassembled in the browser.

© 2026 Isabelle Tseng
