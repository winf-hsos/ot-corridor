# Corridor model (OT building)

Walkable 3D model of the corridor between the foyer and the courtyard exit, with the
tea kitchen (OT 0012) and glimpses into the conference room (OT 0013) and the post
room (OT 0018). It was modelled after the video `PXL_20261222_144821554.mp4`.

Online: https://winf-hsos.github.io/ot-corridor/

Or open `index.html` with a double click; it contains everything and needs no network.
Walk with W A S D, look with the mouse, hold Shift to walk faster, click a poster or
sign (or press E) to enlarge it, press Esc to pause.

## Files

- `src/engine.js`: modelling helpers and the light baking that runs on loading
- `src/building.js`: walls, doors, ceiling, courtyard
- `src/furnishing.js`: signs, posters, furniture, kitchen
- `src/app.js`, `src/template.html`: start-up, controls and page
- `assets/`: textures; posters, notices and magazines are rectified video frames
- `build.py`: bundles everything into `index.html` (uses `three.js`, r160, MIT licence)

After a change, run `python build.py`.

## Where the dimensions come from

The camera poses of eight video frames and the corridor dimensions were solved
together from hand-measured corner points (median error 3.3 px at 1080 x 1920).
The absolute scale rests on two assumptions, a noticeboard of 1.80 x 1.20 m and door
frames about 2.13 m high. Measuring one real length, such as the corridor width (2.69 m in the
model), is enough to check it.

- Solved: corridor walls, door positions, posters, noticeboard, end door
- Measured in single frames, less precise: sideboard, high table, ceiling lights, kitchen
- Estimated: foyer beyond the glass door, side rooms, courtyard, small objects

Door signs were typeset again from the text legible in the video. The brochures on
the sideboard are simplified, except for the science week poster.
