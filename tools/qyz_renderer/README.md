# QYZ Renderer / Viewer

Purpose: external visual acceptance for Barotrauma `.sub` files without launching the game.

Current capabilities:
- load gzip or XML `.sub`
- resolve Vanilla + Home & Harbor prefab definitions
- resolve inherited variant sprites with package-relative texture paths
- crop real game PNG atlases
- render Item / Structure sprites with Scale, Rotation, Flip, SpriteDepth and Sprite origin
- optional Hull / Gap / WayPoint / Wire overlays
- interactive Tk viewer with open, reload, pan, zoom, fit and overlay toggles

Local entry points:
- renderer: `D:\cpod\qyz_renderer\qyz_render.py`
- viewer: `D:\cpod\qyz_renderer\qyz_viewer.py`
- desktop launcher: `QYZ Viewer.bat`

Visual calibration:
- current official `DAVKnuckleduster.sub` renders close enough to the in-game editor to expose gross silhouette/layout defects before runtime.
- renderer does not evaluate dynamic light/component state; state-dependent emissive sprites are intentionally omitted in static mode.

Acceptance policy:
- static XML/gate PASS is not sufficient for ship design completion.
- every generated QYZ design must pass external rendered visual review before game/client acceptance.
