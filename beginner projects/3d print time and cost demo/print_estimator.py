import math

PLA_DENSITY_G_PER_MM3 = 0.00124
FILAMENT_DIAMETER_MM = 1.75


def get_positive_float(prompt: str) -> float:
    while True:
        raw = input(prompt).strip()
        try:
            value = float(raw)
            if value <= 0:
                print("Please enter a value greater than 0.")
                continue
            return value
        except ValueError:
            print("Please enter a valid number.")


def estimate_mass_grams(length_mm: float, diameter_mm: float, density_g_per_mm3: float) -> float:
    radius_mm = diameter_mm / 2
    volume_mm3 = math.pi * (radius_mm**2) * length_mm
    return volume_mm3 * density_g_per_mm3


def estimate_cost_usd(mass_g: float, spool_price_usd: float, spool_weight_g: float = 1000.0) -> float:
    return (mass_g / spool_weight_g) * spool_price_usd


def format_hh_mm_ss(total_seconds: float) -> str:
    rounded_seconds = int(round(total_seconds))
    hours, remainder = divmod(rounded_seconds, 3600)
    minutes, seconds = divmod(remainder, 60)
    return f"{hours:02d}:{minutes:02d}:{seconds:02d}"


def main() -> None:
    print("3D Print Time and Cost Estimator")
    print("-" * 33)

    length_m = get_positive_float("Estimated filament length (meters): ")
    speed_mm_s = get_positive_float("Average print speed (mm/s): ")
    spool_price_usd = get_positive_float("Cost of 1 kg spool (USD): $")

    length_mm = length_m * 1000
    mass_g = estimate_mass_grams(length_mm, FILAMENT_DIAMETER_MM, PLA_DENSITY_G_PER_MM3)
    cost_usd = estimate_cost_usd(mass_g, spool_price_usd)
    print_time_seconds = length_mm / speed_mm_s

    print("\nResults")
    print("-" * 7)
    print(f"Length used:      {length_m:.2f} m ({length_mm:.0f} mm)")
    print(f"Estimated weight: {mass_g:.2f} g")
    print(f"Estimated cost:   ${cost_usd:.2f}")
    print(f"Estimated time:   {format_hh_mm_ss(print_time_seconds)} (HH:MM:SS)")


if __name__ == "__main__":
    main()
