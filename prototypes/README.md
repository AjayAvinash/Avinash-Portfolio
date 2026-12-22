# Underground prototype

A scroll-driven 3D page (Three.js): a ladder in a sunlit field, down through the soil, into an underground room where six project folders fly out, then on to the desk. Separate from the live site.

- `descent-blender/` is the page. Serve this folder over HTTP and open `index.html`, for example `python -m http.server 5181` inside `prototypes/`, then http://localhost:5181/descent-blender/
- `blender/` holds the Blender scripts that make its pictures and shapes, plus `hit.js`, which checks that no two folders touch.

Folder artwork is a placeholder. `room.py` already describes the next version of the room, lit by the laptop; the pictures in `descent-blender/b/` still show the earlier lamp light.
