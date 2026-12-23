# Sato illustration

An isometric illustration of the Sato backend, as Blender scenes and as a WebGL page. Click `%harness` in the page to open it up and see how the agent works inside, then follow one request through it in twelve steps. Click the group host's node to see how the members of a group pass posts to each other through the nodes that host it, then follow one post from a friend to every member in eleven steps. Click Tlon's push node to see how a notification reaches your phone, then follow one message from a friend's laptop to the alert on your screen in twelve steps.

- `sato-backend.blend`: the whole backend, with its fonts packed in
- `sato-harness.blend`: the inside of `%harness`, with its fonts packed in
- `sato-group.blend`: a group, with the nodes that host it and its channels, with its fonts packed in
- `sato-push.blend`: the path of a push notification, with its fonts packed in
- `index.html`: the built page. It is one self-contained file, so open it in a browser or put it on any static host. Add `#harness` to the address to start inside `%harness`, `#request` to start at the request's steps, `#group` to start inside a group, `#post` to start at the post's steps, `#push` to start inside a notification, or `#alert` to start at the message's steps.
- `webgl/viewer.html`: the page's source: layout, shaders, controls, animation and the text of the steps
- `webgl/export_glb.py`: exports the scenes and builds the page
- `webgl/fonts/`: Inter, cut down to the characters the page uses

## Controls

| Control | What it does |
|---|---|
| The bar at the top: **Backend**, **%harness**, **Group**, **Notification** | Go to that drawing from any other |
| Click `%harness`, the group host's node or the push node in the backend | Open it |
| **Follow one request**, inside `%harness` | Show the request's twelve steps |
| **Follow one post**, inside a group | Show the post's eleven steps |
| **Follow one message**, inside a notification | Show the message's twelve steps |
| Click a step or its number, the arrow buttons, or the left and right arrow keys | Go to a step |
| The round × on the list of steps | Close the steps |
| Esc | Go back one drawing |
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
blender --background sato-group.blend --python webgl/export_glb.py
```

```bash
blender --background sato-push.blend --python webgl/export_glb.py
```

After that, a change to one scene only needs that scene's command.

The page matches parts by their object names. `%harness` and `Sato's node plinth` must keep their names in the backend and `%harness` scenes, `Group host plinth` and `Friend's node plinth` in the backend and group scenes, and `Your node plinth` in the backend and push scenes. `Push plinth` must keep its name in the backend scene. Most other parts with the same name in two scenes, such as `Sato EYRE cartridge`, move from their place in one drawing to their place in the other.

The steps are only in the page, over the `%harness`, group and push scenes as they are. In `webgl/viewer.html`, `REQUEST_STAGES`, `POST_STAGES` and `ALERT_STAGES` hold the text of each step and the names of the parts it lights up, and `REQUEST_MARKS`, `POST_MARKS` and `ALERT_MARKS` place the numbers.

The backend was drawn from `tloncorp/tlon-apps` at `5922c5d822` and the `%harness`, group and push drawings at `427221ec7c`, December 2026. Inter and JetBrains Mono are used under the SIL Open Font License 1.1.
