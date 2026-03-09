from datetime import date


def prompt_positive_int(prompt: str) -> int:
    while True:
        raw = input(prompt).strip()
        try:
            value = int(raw)
            if value < 0:
                print("Please enter a non-negative whole number.")
                continue
            return value
        except ValueError:
            print("Please enter a valid whole number.")


def prompt_mode() -> str:
    while True:
        mode = input("Choose mode (`novel` for pages, `manga` for chapters/volumes): ").strip().lower()
        if mode in {"novel", "manga"}:
            return mode
        print("Invalid mode. Enter `novel` or `manga`.")


def prompt_deadline() -> date:
    while True:
        raw = input("Enter your target date (YYYY-MM-DD): ").strip()
        try:
            return date.fromisoformat(raw)
        except ValueError:
            print("Invalid date format. Please use YYYY-MM-DD.")


def main() -> None:
    title = input("What are you reading? ").strip() or "your reading goal"
    mode = prompt_mode()

    unit = "pages" if mode == "novel" else "chapters/volumes"
    total = prompt_positive_int(f"Total {unit}: ")
    current = prompt_positive_int(f"Current progress ({unit} completed): ")

    if current > total:
        print(f"Current progress cannot be greater than total {unit}.")
        return

    today = date.today()
    deadline = prompt_deadline()
    days_left = (deadline - today).days

    remaining = total - current

    if remaining == 0:
        print(f"You already finished {title}. Nice work.")
        return

    if days_left < 0:
        print(f"The deadline ({deadline.isoformat()}) has already passed.")
        return

    if days_left == 0:
        print(
            f"Deadline is today ({today.isoformat()}). "
            f"You need to finish {remaining} {unit} today."
        )
        return

    per_day = remaining / days_left
    day_label = "page" if mode == "novel" else "chapter/volume"

    print()
    print(f"Today: {today.isoformat()}")
    print(f"Deadline: {deadline.isoformat()} ({deadline.strftime('%A')})")
    print(f"Days remaining: {days_left}")
    print(f"Remaining {unit}: {remaining}")
    print(
        f"To finish '{title}' by {deadline.strftime('%A')}, "
        f"you need to read {per_day:.2f} {day_label}s per day."
    )
if __name__ == "__main__":
    main()
