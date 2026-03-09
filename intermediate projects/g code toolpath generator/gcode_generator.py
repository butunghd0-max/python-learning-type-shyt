from __future__ import annotations

import argparse
from pathlib import Path
from typing import Iterable, List, Sequence, Tuple

Point = Tuple[float, float]


def _fmt(value: float) -> str:
    text = f"{value:.3f}"
    return text.rstrip("0").rstrip(".")


def parse_points(raw_points: str) -> List[Point]:
    points: List[Point] = []
    for token in raw_points.split():
        try:
            x_text, y_text = token.split(",", maxsplit=1)
            points.append((float(x_text), float(y_text)))
        except ValueError as exc:
            raise ValueError(
                f"Invalid point '{token}'. Expected format is x,y (example: 10,25)."
            ) from exc

    if len(points) < 2:
        raise ValueError("At least two points are required to generate a toolpath.")
    return points


def generate_gcode(
    points: Sequence[Point],
    output_path: Path,
    feedrate_linear: int = 1200,
    feedrate_rapid: int = 3000,
    nozzle_temp: int | None = None,
    park_x: float = 0.0,
    park_y: float = 200.0,
) -> None:
    if len(points) < 2:
        raise ValueError("At least two points are required.")

    start_x, start_y = points[0]

    lines = [
        "; --- Start code ---",
        "G28 ; Home all axes",
        "G90 ; Absolute positioning",
        "G21 ; Units in millimeters",
    ]
    if nozzle_temp is not None:
        lines.append(f"M104 S{nozzle_temp} ; Set nozzle temperature")

    lines.extend(
        [
            "; --- Toolpath ---",
            f"G0 X{_fmt(start_x)} Y{_fmt(start_y)} F{feedrate_rapid} ; Rapid move to start",
        ]
    )

    for x, y in points[1:]:
        lines.append(f"G1 X{_fmt(x)} Y{_fmt(y)} F{feedrate_linear}")

    lines.append("; --- End code ---")
    if nozzle_temp is not None:
        lines.append("M104 S0 ; Turn off heater")
    lines.extend(
        [
            f"G0 X{_fmt(park_x)} Y{_fmt(park_y)} F{feedrate_rapid} ; Park position",
            "M84 ; Disable motors",
        ]
    )

    output_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Generate simple 2D G-code toolpaths.")
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("my_part.gcode"),
        help="Output .gcode filename (default: my_part.gcode)",
    )
    parser.add_argument(
        "--points",
        type=str,
        default="0,0 10,0 10,10 0,10 0,0",
        help="Space-separated points in x,y format (default is a 10mm square)",
    )
    parser.add_argument(
        "--feedrate-linear",
        type=int,
        default=1200,
        help="Feedrate for G1 moves (default: 1200)",
    )
    parser.add_argument(
        "--feedrate-rapid",
        type=int,
        default=3000,
        help="Feedrate for G0 moves (default: 3000)",
    )
    parser.add_argument(
        "--nozzle-temp",
        type=int,
        default=None,
        help="Optional nozzle temperature in C (adds M104 start/end commands)",
    )
    parser.add_argument(
        "--park-x",
        type=float,
        default=0.0,
        help="X parking location in mm (default: 0)",
    )
    parser.add_argument(
        "--park-y",
        type=float,
        default=200.0,
        help="Y parking location in mm (default: 200)",
    )
    return parser


def main() -> None:
    parser = build_arg_parser()
    args = parser.parse_args()

    points = parse_points(args.points)
    generate_gcode(
        points=points,
        output_path=args.output,
        feedrate_linear=args.feedrate_linear,
        feedrate_rapid=args.feedrate_rapid,
        nozzle_temp=args.nozzle_temp,
        park_x=args.park_x,
        park_y=args.park_y,
    )
    print(f"G-code file created: {args.output}")


if __name__ == "__main__":
    main()
