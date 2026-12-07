# SPROUT

An original single-screen garden platformer for the Clementina 6502
computer. Sprout gathers every berry on a screen, stomps or dodges the
garden's creatures, and runs for the door once it opens; Thorne the bramble
imp chases him through the later stages. 30 stages in five worlds
(MEADOW, ORCHARD, BURROW, CANOPY, FROST), a title screen, a world select,
and original music on all four voices.

Everything is 65C02 assembly except the SDK's generated BASIC loader.
DESIGN.md is the contract between the generators and the engine.

## Build and run

```sh
python3 tools/gen_art.py      # graphics, palettes, title (+ previews)
python3 tools/gen_music.py    # songs and sound effects
python3 tools/gen_levels.py   # stages, with a reachability check (+ previews)
python3 tools/make_manifest.py
clementina build
clementina check
```

Start it with `RUN "BOOT.BAS"`. Arrows move, Z / Space jump, Enter starts
and pauses.

## Testing

- `python3 tools/plan.py [1-1 ...]` plans a route through each stage with
  a Python port of the engine's physics (tools/plans.json).
- `python3 tools/make_manifest.py --cheats && clementina build`, then
  `node tools/playplan.mjs --world N [--measure]` replays the routes in the
  headless emulator frame by frame and checks Sprout's position every
  frame. In the cheats build enemies cannot hurt and Select clears a stage.
  Rebuild with `python3 tools/make_manifest.py` before shipping.

## License

GPLv3. See [LICENSE](LICENSE).
