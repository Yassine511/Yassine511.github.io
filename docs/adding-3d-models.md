# Adding a 3D board to a project page

The hydroponics board on the home page and its case study is the worked example. The same steps work for any
KiCad board (and, from step 2, for any GLB).

You need: KiCad 8 or later (KiCad 10 was used), Node 20+, Python 3, Chrome. One-time setup:

```powershell
cd tools/js
npm install
```

## 1. Export the board from KiCad to GLB

From the folder that holds the `.kicad_pcb` (work on a copy if you like):

```powershell
& "C:\Program Files\KiCad\10.0\bin\kicad-cli.exe" pcb export glb --force -o board-raw.glb `
  --include-tracks --include-pads --include-zones --include-silkscreen --include-soldermask `
  -D "KICAD10_3DMODEL_DIR=C:/Program Files/KiCad/10.0/share/kicad/3dmodels" `
  "PCB Design.kicad_pcb"
```

- The `-D` line points KiCad at its own 3D library; without it, parts can come out missing.
- Read the warnings. `Could not add 3D model for J1` means that footprint's model file does not exist in your
  library. Either give the footprint a model in KiCad (Footprint properties → 3D models) or accept a bare
  footprint. For the hydroponics board the two Amphenol micro-USB connectors had no model, so the copy used for
  the export points them at `USB_Micro-B_Molex_47346-0001.step`, a micro-USB of the same size. The MP1584
  modules, the charger module and the fuse have no model and show as footprints.
- From Altium or Fusion: export STEP, then convert STEP → GLB (for example in Blender with a STEP importer, or
  FreeCAD → glTF), and continue at step 3.

## 2. Measure where the parts are (for hotspots)

The raw export keeps one node per reference designator (`U1`, `J2`, ...). Print their positions:

```powershell
cd tools/js
node -e "import('@gltf-transform/core').then(async({NodeIO,getBounds})=>{const d=await new NodeIO().read(process.argv[1]);for(const n of d.getRoot().listNodes()){if(/^[A-Z]+\d+$/.test(n.getName())){const b=getBounds(n);console.log(n.getName(),((b.min[0]+b.max[0])/2).toFixed(4),(b.max[1]+0.002).toFixed(4),((b.min[2]+b.max[2])/2).toFixed(4))}}})" path/to/board-raw.glb
```

Each line is `ref x y z` in metres, in the model's own coordinates: exactly what a hotspot needs.
Parts without a 3D model are not listed; take their position from the footprint (board x and y in mm ÷ 1000,
as x and z).

## 3. Optimise for the web

```powershell
node tools/js/prepare-model.mjs path/to/board-raw.glb assets/models/<name>.glb
```

This fixes KiCad's materials (it exports most parts as fully metallic, which looks washed out), darkens the
solder mask and FR4 so the board reads green, joins meshes per material (about 15 draw calls) and compresses
the geometry with meshopt. The hydroponics board goes from 13 MB to 1.4 MB. Aim for under 3 to 5 MB.

## 4. Make the poster (the still shown before the 3D loads)

Start the local server from the site root (`python -m http.server 8640`), then from Git Bash:

```bash
cd tools/js
./make-poster.sh ../../assets/models/<name>.glb "C:\\path\\to\\poster.png" 1600 900 0.78
```

Arguments: model, output PNG, width, height, framing (0.78 for a case-study viewer, 0.68 for the hero). Use the
same aspect ratio as the viewer (16:9 on a case study, 16:11 in the hero) so the poster lines up with the live
model. Convert to WebP (any tool; for example `python -c "from PIL import Image; Image.open('poster.png').save('assets/img/<name>-full.webp', quality=84)"`).
The build makes the smaller copies (`-400`, `-800`, `-1200` .webp) itself, as for every other picture.

## 5. Put it on a page

In `tools/build.py`, inside the project's case-study function:

```python
MY_HOTSPOTS = [
    # (reference, name, x, y, z, what it does)  - coordinates from step 2
    ("U1", "ESP32-S3-WROOM-1 module", 0.0724, 0.0060, 0.1004, "Runs the FreeRTOS firmware..."),
]

lead = model_viewer(
    "board",                                   # unique id on the page
    "../assets/models/<name>.glb",             # the GLB
    "../assets/img/<name>-full.webp", 1600, 900,   # poster and its size
    "Interactive 3D model of the ... PCB",     # accessible label (also the poster's alt text)
    MY_HOTSPOTS,                               # or None for no hotspots
    lead=True, sizes="wrap",                   # when it is the page's main visual, full width
)
```

Pass `scripts=VIEWER_SCRIPT` to that page's `page(...)` call, then run `python tools/build.py`.

What the viewer gives you, with no extra code:

- drag to rotate, pinch to zoom, right-drag to pan, double-click to reset; the mouse wheel zooms only after
  you click the viewer (or focus it with Tab), so scrolling the page past it never gets stuck;
- keyboard on the focused viewer: arrow keys rotate, `+` and `-` zoom, `0` resets;
- Reset view, Top, Bottom, Labels and Wireframe buttons, and a component list that explains each part;
- a slow turn that stops for good on the first interaction, never runs under "reduce motion", and has a
  Pause button;
- lazy loading: the poster is in the HTML, three.js (about 650 KB) and the GLB download only when the viewer
  comes near the screen; with Save-Data on, a "Load the 3D model" button instead;
- fallbacks: no WebGL, a failed download or a shader the GPU rejects all leave the poster in place with a
  one-line note;
- rendering stops when the viewer is off screen or the tab is hidden; GPU memory is released when the page closes
  (but not when it only goes into the back/forward cache, so Back still shows a working viewer).

## 6. Changing the viewer itself

Source: `tools/js/model-viewer.src.js` (and `three-deps.js` for what it imports from three.js). Rebuild with
`npm run build` in `tools/js`; the output goes to `assets/js/mv/`.

## Files to provide for other projects

| Project | What to export | How |
|---|---|---|
| Health Station | `.kicad_pcb` of the custom 2-layer board (only screenshots are in the repo now) | Steps 1–5 |
| Health Station enclosure | STEP of the 3D-printed case, if you want it beside the board | STEP → GLB (FreeCAD or Blender), steps 3–5 |
| Home Guard | STEP or STL of the chassis, or the robot's PCB if it has one | as above |
| Secure Fit | STEP or STL of the 3D-printed lock body | as above |

## From Autodesk Fusion (the hydroponics cases)

The two cases on the hydroponics page come straight from the Fusion designs, with no STEP round trip:

1. Open the designs in Fusion and run `tools/fusion/export_meshes.py` there (Utilities > Scripts, or through the
   Fusion MCP). It writes one JSON mesh dump per open design to `~/fusion-mesh-export/`, printed parts only.
2. `cd tools/js`, then `node fusion-to-glb.mjs <dump.json> raw.glb` and `node prepare-model.mjs raw.glb ../../assets/models/<name>.glb`.
3. Poster and page as in steps 4 and 5. The sensor case uses `fit=1.0` (poster and `model_viewer(..., fit=1.0)`)
   so the HC-SR04 bracket stays in frame.
