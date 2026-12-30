---
name: blender-motion
description: Use when a video needs premium 3D / motion graphics (logo or object reveals, loot-drop / card flips, glossy brand objects, game-UI style scenes, title cards, product spins) for Ross's community videos. Builds scenes with Blender Python headless, renders with Eevee on the NVIDIA GPU (~0.7s/frame at 540x960), adds free CC0 sound effects and assembles with ffmpeg. Triggers - "3D", "Blender", "motion graphics", "make it look premium", "loot drop", "card reveal", "animated title".
---

# Blender + Eevee motion pipeline

Proven 30 Dec 2026 on a loot-drop mock (reference scene: wax seal drop, shake, crack, sparks, card flip, hover, bloom; ask Ross for its local path).

## Setup (already done)
- Blender 4.5 LTS at `~/opt/blender-4.5.*-linux-x64/`, symlink `~/bin/blender`.
- GPU: RTX 2000 Ada 8 GB, reached from WSL2.

## Render engine: Eevee on GPU (default)
```bash
GALLIUM_DRIVER=d3d12 MESA_D3D12_DEFAULT_ADAPTER_NAME=NVIDIA \
  ~/bin/blender -b -P scene.py -- preview eevee
```
- Without those two env vars Eevee falls back to CPU software GL (~14s/frame). The libEGL/ZINK warnings are harmless.
- Engine id: `BLENDER_EEVEE_NEXT`; set `sc.eevee.taa_render_samples = 32`, `use_raytracing = True`.
- Cycles (`sc.cycles.device="GPU"`, OptiX/CUDA) is ~10s/frame: only for a hero shot Eevee can't do (true caustics/glass).
- Speed numbers: Eevee GPU ~0.7s/frame at 540x960 preview; expect ~2-3s at 1080x1920.

## Workflow (Ross's rules apply: `~/community-video/RULES.md`, preview-first memory)
1. **Stills first**: script supports `still` arg rendering 3-4 key frames; show Ross a contact sheet before any animation render.
2. **Preview** at 50% res (`preview` arg) for motion sign-off; full res only after Ross says go.
3. Write frames as PNG to `frames_preview/` or `frames/`, assemble with ffmpeg: `-c:v libx264 -pix_fmt yuv420p` (Windows needs 8-bit). Use `-af apad -t <dur>` so short audio doesn't truncate video.
4. Deliver to `C:\Users\RossMiller\Videos\<Project>\Demos\vN\` (WSL: `/mnt/c/Users/RossMiller/Videos/...`).
5. Run `video-review` (Gemini) before calling anything ready; check frames yourself.

## Scene building patterns (bpy)
- `bpy.ops.wm.read_factory_settings(use_empty=True)` then build everything in code; keyframe with a `key(obj, frame, loc, rot, scale)` helper.
- Brand look: black world, AgX + "AgX - Punchy", 3 area lights (white key, coloured rim, accent fill), compositor Glare FOG_GLOW for bloom, 70mm lens, DOF f/2.8.
- Glossy objects: Principled BSDF with Coat Weight ~0.8, low roughness, noise->bump for organic surfaces, keyframed Emission Strength for charge-ups (keep peak <=3 or it blows out white).
- Splitting/cracking: build the object as two bisected halves (bmesh.bisect_plane + holes_fill), parent pieces, fly apart with QUAD interpolation (set interpolation on the key at the crack frame, not after it), hide_render keyframes after.
- Cards/planes with text: make the face texture in PIL (Spotify Mix fonts in `~/community-video/assets/fonts/`), image texture into Base Color + a little Emission; give the BACK a separate material via Solidify `material_offset=1` or text shows mirrored on flips.
- Sparks: small emissive icospheres keyframed outward + scale to 0 (cheap); or add glow in ffmpeg.
- Reuse: render one hero animation, then swap colour/texture per variant rather than re-modelling.
- Text overlays, captions and the creator's footage go on top in ffmpeg/CapCut, not in Blender (keeps them editable; `vtk/capcut_export.py`).

## Premium upgrades (research 30 Dec 2026; apply in this order)
1. **HDRI studio lighting** from Poly Haven (CC0, e.g. `studio_small_09`, strength 0.5-1) + 1-2 area lights: glossy objects look premium because of what they reflect. Cache HDRIs in `~/community-video/assets/hdri/`.
2. **Motion blur**: Eevee Next has real motion blur (`sc.render.use_motion_blur = True`, shutter 0.5) - turn on for spins/explosions.
3. **Real fracture**: bundled Cell Fracture add-on or Geometry Nodes Voronoi split instead of two bisected halves; ease pieces out with F-curves.
4. **Wax/organic**: Subsurface Weight ~0.2, roughness ~0.35, thin coat.
5. **Holo cards**: Principled **Thin Film** (thickness 300-600 nm, 4.2+) + layer-weight hue ramp.
6. **Camera**: Bezier ease in/out, Noise F-modifier (~0.02) for handheld feel, fast push-in on reveals.
7. Bloom: Eevee Next removed built-in bloom; use compositor Glare (Bloom/Fog Glow) - already in the reference scene.
8. Render RGBA PNG (`film_transparent`) for compositing over backgrounds / creator footage; final encode `-crf 16 -movflags +faststart`.
Pros mostly build in the GUI and grade multipass EXR in AE/Resolve; this code-only route is the free equivalent. TikTok creators mostly use AE + Element 3D, CapCut 3D templates or Spline; Blender is the premium free end. Optional: community `blender-mcp` server to drive a live Blender GUI.

## Sound effects
- `~/community-video/assets/sfx/freesound/` - CC0 previews fetched with the Freesound API (key `~/.config/freesound_key`, filter `license:"Creative Commons 0"`). Search more by query when needed.
- Kenney packs are CC0 too but the site's download is behind a JS donate popup - ask Ross to download zips into `~/community-video/assets/sfx/kenney/` if wanted.
- Mix with ffmpeg `adelay`/`volume`/`amix` timed to frame/24; duck music under voice and SFX (sidechaincompress), cut music highs for chimes and lows under impacts.
- No game soundtracks or recognisable game sounds (rights).

## Don'ts
- Don't recreate a specific existing game's UI, characters, logos or music.
- Don't run Cycles for previews.
- Don't leave Blender jobs running when switching approach - kill your own PID.
