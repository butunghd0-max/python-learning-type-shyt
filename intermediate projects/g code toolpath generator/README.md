# G-Code Toolpath Generator

Small Python utility that converts XY coordinates into a `.gcode` file.

## Features
- Absolute positioning (`G90`)
- Rapid positioning to path start (`G0`)
- Linear toolpath moves (`G1`)
- Safe start/end blocks (`G28`, optional `M104`, `M84`)

## Quick Start
Run with default points (a 10mm square):

```powershell
python gcode_generator.py
```

This creates `my_part.gcode`.

## Custom Example
```powershell
python gcode_generator.py `
  --output square_50mm.gcode `
  --points "10,10 10,50 50,50 50,10 10,10" `
  --feedrate-linear 1500 `
  --feedrate-rapid 4000 `
  --nozzle-temp 200
```

## Arguments
- `--output`: output file path (default: `my_part.gcode`)
- `--points`: coordinates as `"x,y x,y ..."`
- `--feedrate-linear`: feedrate for `G1` moves
- `--feedrate-rapid`: feedrate for `G0` moves
- `--nozzle-temp`: optional `M104` temperature
- `--park-x` / `--park-y`: final parking position

## Notes
- Units are set to millimeters (`G21`).
- This script assumes a 2D XY toolpath and does not manage extrusion (`E`) or Z-layering.
- Simulate in a G-code viewer before running on hardware.
