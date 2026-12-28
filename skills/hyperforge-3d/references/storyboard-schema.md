# Vox3D Storyboard Schema & CC0 `.glb` Catalog Guide

Use this schema when converting a user's natural-language 3D animation prompt into a `*.storyboard.json` file for `hyperforge vox3d`.

## Top-Level Fields
- `title` (string): Display title shown in the 3D HUD.
- `subtitle` (string): Subtitle shown under the title.
- `theme` (string): One of `cyberpunk`, `studio`, `noir`, `matrix`, `sunset`.
- `durationSec` (number): Total animation loop length in seconds (4–120).
- `cameraPreset` (string): One of `drone`, `orbit`, `dolly` (or supply custom `cameraPath`: array of `[x, y, z]` waypoints).
- `lookAt` (`[x, y, z]`): Focal point the auto-camera tracks.
- `objects` (array, required): 3D entities placed in the world.
- `links` (array, optional): Glowing Bezier energy arcs between `{ from, to, color, startTime, speed }`.
- `captions` (array, optional): Timed subtitle beats `{ t, text }`.

## Object Fields
- `id` (string): Unique identifier (referenced by `links`).
- `label` (string): Human-readable label.
- `shape` (string): Procedural fallback geometry — `box`, `cylinder`, `sphere`, `cone`, `torus`, `octahedron`.
- `size` (`[w, h, d]`): Dimensions in 3D world units.
- `position` (`[x, y, z]`): Initial world position.
- `color` (hex string): Primary + emissive accent color.
- `spinSpeed` (number, optional): Radians/sec Y-axis rotation.
- `appearAt` (number, optional): Timestamp (seconds) when the object animates upward into the scene.
- `keyframes` (array, optional): `[{ "t": 0, "pos": [x, y, z] }, { "t": 4, "pos": [x2, y2, z2] }]` for smooth motion paths.
- `glbUrl` (string, optional): Direct URL to a CC0 `.glb` model (for example from `Touhid-HZ/shooter-asset-library`). Automatically falls back to `shape` if offline.
- `scale` (number, optional): Uniform scale multiplier for `.glb` models.
