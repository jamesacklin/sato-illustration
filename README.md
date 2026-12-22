# Sato illustration

An isometric illustration of the Sato backend, as a Blender scene and as a WebGL page you can fly around.

- `sato-backend.blend`: the scene, with its fonts packed in
- `index.html`: the built page. It is one self-contained file, so open it in a browser or put it on any static host.
- `webgl/viewer.html`: the page's source: layout, shaders and controls
- `webgl/export_glb.py`: exports the scene and builds the page
- `webgl/fonts/`: Inter, cut down to the characters the page uses

## Controls

| Control | What it does |
|---|---|
| W A S D | Fly |
| Mouse or arrow keys | Look. Hold the cursor near an edge to keep turning. |
| Scroll | Zoom toward or away from whatever is under the cursor |
| E or Space, Q or C | Up, down |
| Shift | Fly faster |
| R or Esc | Return to the overview |
| H | Hide the controls bar |

## Rebuild the page

`index.html` is generated, so edit the scene or `webgl/viewer.html` instead, then run this from the top of the repo (built with Blender 5.3.1):

```bash
blender --background sato-backend.blend --python webgl/export_glb.py
```

The scene was drawn from `tloncorp/tlon-apps` at `5922c5d822`, December 2026. Inter and JetBrains Mono are used under the SIL Open Font License 1.1.
