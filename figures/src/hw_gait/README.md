Stride analysis of the two hardware terrain-transition recordings (bag/2026-09-01_15-05-47_0.mcap, bag/2026-09-01_15-08-50_0.mcap), used for Table "tab:r-hw-gait" of the response letter.
Needs Python with mcap, mcap-ros2-support and numpy. Run from the repo root with a work folder W:
  python extract.py bag/2026-09-01_15-05-47_0.mcap W/run_15-05-47   (same for 15-08-50)
  python strides.py W figures/src/data/terrain_transition.json
  python compare.py W
