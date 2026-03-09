from fractions import Fraction
def get_positive_int(prompt: str) -> int:
    while True:
        try:
            value = int(input(prompt))
            if value <= 0:
                print("Please enter a whole number greater than 0.")
                continue
            return value
        except ValueError:
            print("Invalid input. Please enter a whole number.")
def get_non_negative_float(prompt: str) -> float:
    while True:
        try:
            value = float(input(prompt))
            if value < 0:
                print("Please enter a number that is 0 or greater.")
                continue
            return value
        except ValueError:
            print("Invalid input. Please enter a numeric value.")


def system_analysis(gear_ratio: float) -> str:
    if gear_ratio > 1:
        return "This setup favors Torque (more strength, less speed)."
    if gear_ratio < 1:
        return "This setup favors Speed (more speed, less torque)."
    return "This is a 1:1 Direct Drive."
def main() -> None:
    print("=== Gear Ratio & Speed Estimator ===")

    driving_teeth = get_positive_int("Enter teeth on driving gear (motor gear): ")
    driven_teeth = get_positive_int("Enter teeth on driven gear (output gear): ")

    gear_ratio = driven_teeth / driving_teeth
    simplified_ratio = Fraction(driven_teeth, driving_teeth)

    input_rpm = get_non_negative_float("Enter motor/input RPM: ")
    output_rpm = input_rpm / gear_ratio

    print("\n--- Results ---")
    print(f"Gear Ratio (decimal): {gear_ratio:.4f}")
    print(
        "Gear Ratio (simplified): "
        f"{simplified_ratio.numerator}:{simplified_ratio.denominator}"
    )
    print(f"Output RPM: {output_rpm:.2f}")
    print(f"System Analysis: {system_analysis(gear_ratio)}")
if __name__ == "__main__":
    main()
