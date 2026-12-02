# Diagrams

Figures 8–10 (Part II) are Excalidraw drawings. Figures 1–7 (Part I) are embedded in the statement.

| File | Use |
|---|---|
| `src/fig8.excalidraw`, `fig9`, `fig10` | Editable sources. Open at https://excalidraw.com (menu → Open) |
| `png/*.png` | The rendered images embedded in the statement |
| `diagrams.js` | The same figures as Excalidraw element skeletons (source of truth for re-rendering) |
| `render.js`, `index.html`, `package.json` | Re-render pipeline: Excalidraw's own exporter running in headless Chromium |

```bash
cd diagrams
npm install
npx playwright install chromium     # skip if Chromium is already available
python3 -m http.server 8765 &       # index.html loads the library from node_modules
npm run render                      # writes png/ and src/
```
