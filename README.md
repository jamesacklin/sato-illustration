# Sato illustration

An isometric illustration of the Sato backend, as Blender scenes and as a WebGL page. Click `%harness` in the page to open it up and see how the agent works inside.

- `sato-backend.blend`: the whole backend, with its fonts packed in
- `sato-harness.blend`: the inside of `%harness`, with its fonts packed in
- `index.html`: the built page. It is one self-contained file, so open it in a browser or put it on any static host. Add `#harness` to the address to start inside `%harness`.
- `webgl/viewer.html`: the page's source: layout, shaders, controls and the opening animation
- `webgl/export_glb.py`: exports the scenes and builds the page
- `webgl/fonts/`: Inter, cut down to the characters the page uses

## Controls

| Control | What it does |
|---|---|
| Click `%harness` | Open it |
| Esc, the browser's Back button, or **Back to the backend** | Close it |
| Drag or arrow keys | Move the drawing |
| Scroll, pinch, or + and - | Zoom |
| Esc, 0 or **Show all**, when zoomed in | Show the whole drawing again |

## Rebuild the page

`index.html` is generated, so edit a scene or `webgl/viewer.html` instead, then run both of these from the top of the repo (built with Blender 5.3.1):

```bash
blender --background sato-backend.blend --python webgl/export_glb.py
```

```bash
blender --background sato-harness.blend --python webgl/export_glb.py
```

After that, a change to one scene only needs that scene's command.

The page matches parts by their object names. `%harness` and `Sato's node plinth` must keep their names in both scenes. Most other parts with the same name in both, such as `Sato EYRE cartridge`, move from their place in one drawing to their place in the other.

The backend was drawn from `tloncorp/tlon-apps` at `5922c5d822` and `%harness` at `427221ec7c`, December 2026. Inter and JetBrains Mono are used under the SIL Open Font License 1.1.
