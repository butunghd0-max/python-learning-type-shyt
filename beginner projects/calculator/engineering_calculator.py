from __future__ import annotations
import math
LENGTH_TO_METERS = {
    "m": 1.0,
    "cm": 0.01,
    "mm": 0.001,
    "in": 0.0254,
    "ft": 0.3048,
}
def get_float(prompt: str) -> float:
    while True:
        raw = input(prompt).strip()
        try:
            return float(raw)
        except ValueError:
            print("Invalid number. Please enter a numeric value (example: 12.5).")


def get_choice(prompt: str, valid_choices: set[str]) -> str:
    while True:
        choice = input(prompt).strip().lower()
        if choice in valid_choices:
            return choice
        print(f"Invalid choice. Valid options: {', '.join(sorted(valid_choices))}")


def calc_power(voltage: float, current: float) -> float:
    return voltage * current


def calc_current(voltage: float, resistance: float) -> float:
    if resistance == 0:
        raise ValueError("Resistance cannot be zero for I = V / R.")
    return voltage / resistance


def calc_voltage(current: float, resistance: float) -> float:
    return current * resistance


def calc_resistance(voltage: float, current: float) -> float:
    if current == 0:
        raise ValueError("Current cannot be zero for R = V / I.")
    return voltage / current


def calc_kinetic_energy(mass: float, velocity: float) -> float:
    return 0.5 * mass * (velocity**2)


def convert_length_to_meters(value: float, unit: str) -> float:
    if unit not in LENGTH_TO_METERS:
        raise ValueError(f"Unsupported unit: {unit}")
    return value * LENGTH_TO_METERS[unit]


def calc_cylinder_volume(radius_m: float, height_m: float) -> float:
    return math.pi * (radius_m**2) * height_m


def electrical_mode() -> None:
    while True:
        print("\nElectrical Mode")
        print("1. Power (P = V * I)")
        print("2. Current (I = V / R)")
        print("3. Voltage (V = I * R)")
        print("4. Resistance (R = V / I)")
        print("B. Back to Main Menu")

        choice = get_choice("Choose an option: ", {"1", "2", "3", "4", "b"})

        try:
            if choice == "1":
                voltage = get_float("Voltage (V): ")
                current = get_float("Current (A): ")
                power = calc_power(voltage, current)
                print(f"Power: {power:.6g} W")
            elif choice == "2":
                voltage = get_float("Voltage (V): ")
                resistance = get_float("Resistance (ohms): ")
                current = calc_current(voltage, resistance)
                print(f"Current: {current:.6g} A")
            elif choice == "3":
                current = get_float("Current (A): ")
                resistance = get_float("Resistance (ohms): ")
                voltage = calc_voltage(current, resistance)
                print(f"Voltage: {voltage:.6g} V")
            elif choice == "4":
                voltage = get_float("Voltage (V): ")
                current = get_float("Current (A): ")
                resistance = calc_resistance(voltage, current)
                print(f"Resistance: {resistance:.6g} ohms")
            else:
                return
        except ValueError as exc:
            print(f"Calculation error: {exc}")


def mechanical_mode() -> None:
    print("\nMechanical Mode")
    mass = get_float("Mass (kg): ")
    velocity = get_float("Velocity (m/s): ")
    ke = calc_kinetic_energy(mass, velocity)
    print(f"Kinetic Energy: {ke:.6g} J")


def geometry_mode() -> None:
    print("\nGeometry Mode (Cylinder Volume)")
    radius = get_float("Radius value: ")
    height = get_float("Height value: ")
    print("Supported units: m, cm, mm, in, ft")
    unit = get_choice("Unit for both radius/height: ", set(LENGTH_TO_METERS.keys()))

    radius_m = convert_length_to_meters(radius, unit)
    height_m = convert_length_to_meters(height, unit)

    volume_m3 = calc_cylinder_volume(radius_m, height_m)
    print(f"Volume: {volume_m3:.6g} m^3")


def main() -> None:
    print("Everything Engineering Calculator")

    while True:
        print("\nMain Menu")
        print("1. Electrical Mode")
        print("2. Mechanical Mode")
        print("3. Geometry Mode")
        print("Q. Quit")

        choice = get_choice("Choose a mode: ", {"1", "2", "3", "q"})

        if choice == "1":
            electrical_mode()
        elif choice == "2":
            mechanical_mode()
        elif choice == "3":
            geometry_mode()
        else:
            print("Exiting calculator.")
            break


if __name__ == "__main__":
    main()
