# Sato illustration

An isometric illustration of the Sato backend, as Blender scenes and as a WebGL page. Click `%harness` in the page to open it up and see how the agent works inside, then follow one request through it in twelve steps. Click the group host's node to see how the members of a group pass posts to each other through the nodes that host it, then follow one post from a friend to every member in eleven steps.

- `sato-backend.blend`: the whole backend, with its fonts packed in
- `sato-harness.blend`: the inside of `%harness`, with its fonts packed in
- `sato-harness-request.blend`: one request through `%harness`, in twelve numbered steps, with its fonts packed in
- `sato-group.blend`: a group, with the nodes that host it and its channels, with its fonts packed in
- `index.html`: the built page. It is one self-contained file, so open it in a browser or put it on any static host. Add `#harness` to the address to start inside `%harness`, `#request` to start at the request's steps, `#group` to start inside a group, or `#post` to start at the post's steps.
- `webgl/viewer.html`: the page's source: layout, shaders, controls, animation and the text of the steps
- `webgl/export_glb.py`: exports the scenes and builds the page
- `webgl/fonts/`: Inter, cut down to the characters the page uses

## Controls

| Control | What it does |
|---|---|
| Click `%harness` or the group host's node | Open it |
| **Follow one request**, inside `%harness` | Show the request's twelve steps |
| **Follow one post**, inside a group | Show the post's eleven steps |
| Click a step or its number, the arrow buttons, or the left and right arrow keys | Go to a step |
| Esc, the browser's Back button, or **Back** | Go back one drawing |
| Drag or arrow keys (with Shift, in the views with steps) | Move the drawing |
| Scroll, pinch, or + and - | Zoom |
| Esc, 0 or **Show all**, when zoomed in or at a step | Show the whole drawing again |

## Rebuild the page

`index.html` is generated, so edit a scene or `webgl/viewer.html` instead, then run these from the top of the repo (built with Blender 5.3.1):

```bash
blender --background sato-backend.blend --python webgl/export_glb.py
```

```bash
blender --background sato-harness.blend --python webgl/export_glb.py
```

```bash
blender --background sato-harness-request.blend --python webgl/export_glb.py
```

```bash
blender --background sato-group.blend --python webgl/export_glb.py
```

After that, a change to one scene only needs that scene's command.

The page matches parts by their object names. `%harness` and `Sato's node plinth` must keep their names in the backend and `%harness` scenes, and `Group host plinth` and `Friend's node plinth` in the backend and group scenes. Most other parts with the same name in two scenes, such as `Sato EYRE cartridge`, move from their place in one drawing to their place in the other. `STAGES` and `POST_STAGES` in `webgl/viewer.html` list the parts each step lights up, also by name.

The post's steps are only in the page. They use the group scene as it is, and `POST_MARKS` in `webgl/viewer.html` places their numbers. The request's numbers come from its own scene.

The backend was drawn from `tloncorp/tlon-apps` at `5922c5d822` and the `%harness` and group drawings at `427221ec7c`, December 2026. Inter and JetBrains Mono are used under the SIL Open Font License 1.1.
