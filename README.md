# isabelleztseng.com

Source for [isabelleztseng.com](https://isabelleztseng.com), Isabelle Tseng's research and music site.

- `index.html`, `assets/` — the live site, as served
- `src/Main.dc.html` — page source (template + component logic)
- `build.py` — builds `index.html` from `src/` (`python3 build.py`)
- `asset-types.txt` — file extensions for the assets

## The chicken

Every chicken on the site (logo, page-transition walker, progress-bar chick, footer chick and the patrol chicken) is drawn from one object, `Component.CHICK`, in `src/Main.dc.html`. Each chicken in the template is an empty `<span class="chick" data-chick="front">` (or `"side"` for the progress-bar profile); its body and feet, and the points the feet pivot on, come from that object. Fix a chicken there and every chicken changes.

Large media files are stored in `assets/` as `.partN` chunks and reassembled in the browser.

© 2026 Isabelle Tseng
