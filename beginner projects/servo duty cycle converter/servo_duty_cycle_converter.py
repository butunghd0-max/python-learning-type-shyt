from __future__ import annotations

import argparse
from dataclasses import dataclass


@dataclass(frozen=True)
class ServoSpec:
    min_angle: float = 0.0
    max_angle: float = 180.0
    min_pulse_ms: float = 1.0
    max_pulse_ms: float = 2.0
    frequency_hz: float = 50.0

    @property
    def period_ms(self) -> float:
        return 1000.0 / self.frequency_hz


DEFAULT_SPEC = ServoSpec()


def validate_angle(angle: float, spec: ServoSpec = DEFAULT_SPEC) -> None:
    if not (spec.min_angle <= angle <= spec.max_angle):
        raise ValueError(
            f"Angle must be between {spec.min_angle:.1f} and {spec.max_angle:.1f} degrees."
        )


def angle_to_pulse_ms(angle: float, spec: ServoSpec = DEFAULT_SPEC) -> float:
    validate_angle(angle, spec)
    span = spec.max_angle - spec.min_angle
    ratio = (angle - spec.min_angle) / span
    return spec.min_pulse_ms + ratio * (spec.max_pulse_ms - spec.min_pulse_ms)


def pulse_ms_to_duty_cycle(pulse_ms: float, spec: ServoSpec = DEFAULT_SPEC) -> float:
    return (pulse_ms / spec.period_ms) * 100.0


def angle_to_duty_cycle(angle: float, spec: ServoSpec = DEFAULT_SPEC) -> float:
    return pulse_ms_to_duty_cycle(angle_to_pulse_ms(angle, spec), spec)


def duty_cycle_to_counts(duty_cycle_percent: float, resolution_bits: int) -> int:
    if resolution_bits <= 0:
        raise ValueError("resolution_bits must be > 0")
    max_count = (1 << resolution_bits) - 1
    return round((duty_cycle_percent / 100.0) * max_count)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Convert servo angle to duty cycle")
    parser.add_argument("angle", type=float, nargs="?", default=None, help="Target angle in degrees (default range: 0..180)")
    parser.add_argument("--min-angle", type=float, default=DEFAULT_SPEC.min_angle)
    parser.add_argument("--max-angle", type=float, default=DEFAULT_SPEC.max_angle)
    parser.add_argument("--min-pulse-ms", type=float, default=DEFAULT_SPEC.min_pulse_ms)
    parser.add_argument("--max-pulse-ms", type=float, default=DEFAULT_SPEC.max_pulse_ms)
    parser.add_argument("--frequency", type=float, default=DEFAULT_SPEC.frequency_hz, help="PWM frequency in Hz")
    parser.add_argument("--resolution-bits", type=int, default=None, help="Optional PWM timer resolution (e.g. 10, 12, 16)")
    return parser


def main() -> None:
    args = build_parser().parse_args()

    if args.angle is None:
        try:
            args.angle = float(input("Enter angle in degrees: ").strip())
        except ValueError as exc:
            raise ValueError("Angle must be a number.") from exc

    spec = ServoSpec(
        min_angle=args.min_angle,
        max_angle=args.max_angle,
        min_pulse_ms=args.min_pulse_ms,
        max_pulse_ms=args.max_pulse_ms,
        frequency_hz=args.frequency,
    )

    if spec.max_angle <= spec.min_angle:
        raise ValueError("max-angle must be greater than min-angle")
    if spec.max_pulse_ms <= spec.min_pulse_ms:
        raise ValueError("max-pulse-ms must be greater than min-pulse-ms")
    if spec.frequency_hz <= 0:
        raise ValueError("frequency must be > 0")

    pulse_ms = angle_to_pulse_ms(args.angle, spec)
    duty = pulse_ms_to_duty_cycle(pulse_ms, spec)

    print(f"Angle: {args.angle:.2f} deg")
    print(f"Pulse width: {pulse_ms:.4f} ms")
    print(f"Duty cycle: {duty:.4f} %")
    print(f"PWM period: {spec.period_ms:.4f} ms ({spec.frequency_hz:.2f} Hz)")

    if args.resolution_bits is not None:
        counts = duty_cycle_to_counts(duty, args.resolution_bits)
        max_count = (1 << args.resolution_bits) - 1
        print(f"Counts ({args.resolution_bits}-bit): {counts} / {max_count}")


if __name__ == "__main__":
    main()
