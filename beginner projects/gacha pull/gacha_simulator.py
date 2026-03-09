import random
import statistics
import time


def simulate_until_ssr(ssr_rate: float, pity_limit: int | None = None) -> int:
    pulls = 0
    while True:
        pulls += 1
        if pity_limit is not None and pulls >= pity_limit:
            return pulls
        if random.random() < ssr_rate:
            return pulls


def run_single_simulation(
    ssr_rate: float,
    cost_per_pull: float,
    pity_limit: int | None = None,
    dramatic_pause: bool = False,
) -> None:
    pulls = simulate_until_ssr(ssr_rate=ssr_rate, pity_limit=pity_limit)
    total_cost = pulls * cost_per_pull

    print("\nRolling banner...")
    if dramatic_pause:
        time.sleep(1.0)

    pity_text = f" (pity at {pity_limit})" if pity_limit is not None else ""
    print(f"SSR rate: {ssr_rate:.2%}{pity_text}")
    print(f"It took {pulls} pulls and ${total_cost:.2f} to get the SSR.")
def run_many_trials(
    trials: int,
    ssr_rate: float,
    cost_per_pull: float,
    pity_limit: int | None = None,
) -> None:
    results = [simulate_until_ssr(ssr_rate=ssr_rate, pity_limit=pity_limit) for _ in range(trials)]
    avg_pulls = statistics.mean(results)
    avg_cost = avg_pulls * cost_per_pull

    theoretical = 1 / ssr_rate
    if pity_limit is not None:
        theory_text = (
            f"Uncapped expectation is {theoretical:.2f}, "
            f"but pity at {pity_limit} lowers the practical average."
        )
    else:
        theory_text = f"Theoretical expectation: {theoretical:.2f} pulls."
    print(f"\nTrials run: {trials}")
    print(f"Average pulls: {avg_pulls:.2f}")
    print(f"Median pulls: {statistics.median(results):.2f}")
    print(f"Minimum pulls: {min(results)}")
    print(f"Maximum pulls: {max(results)}")
    print(f"Average cost: ${avg_cost:.2f}")
    print(theory_text)
def ask_float(prompt: str, default: float) -> float:
    raw = input(f"{prompt} [default {default}]: ").strip()
    if not raw:
        return default
    value = float(raw)
    if value <= 0 or value >= 1:
        raise ValueError("Rate must be between 0 and 1 (exclusive).")
    return value


def ask_int(prompt: str, default: int) -> int:
    raw = input(f"{prompt} [default {default}]: ").strip()
    if not raw:
        return default
    value = int(raw)
    if value <= 0:
        raise ValueError("Value must be positive.")
    return value


def ask_optional_int(prompt: str) -> int | None:
    raw = input(f"{prompt} (press Enter for none): ").strip()
    if not raw:
        return None
    value = int(raw)
    if value <= 0:
        raise ValueError("Pity must be positive.")
    return value


def main() -> None:
    print("=== Gacha Pull Simulator ===")
    print("1) Single run until SSR")
    print("2) Many trials (probability check)")
    mode = input("Choose mode [1/2, default 1]: ").strip() or "1"

    ssr_rate = ask_float("Enter SSR rate (e.g. 0.01 for 1%)", 0.01)
    cost_per_pull = float(input("Cost per pull [default 2.5]: ").strip() or "2.5")
    pity_limit = ask_optional_int("Pity limit")

    if mode == "2":
        trials = ask_int("Number of trials", 1000)
        run_many_trials(
            trials=trials,
            ssr_rate=ssr_rate,
            cost_per_pull=cost_per_pull,
            pity_limit=pity_limit,
        )
    else:
        dramatic = (input("Use dramatic pause? [y/N]: ").strip().lower() == "y")
        run_single_simulation(
            ssr_rate=ssr_rate,
            cost_per_pull=cost_per_pull,
            pity_limit=pity_limit,
            dramatic_pause=dramatic,
        )


if __name__ == "__main__":
    try:
        main()
    except ValueError as exc:
        print(f"Input error: {exc}")
