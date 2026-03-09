import json
from pathlib import Path


DATA_FILE = Path("watchlist.json")
VALID_STATUSES = ["Plan to Watch", "Watching", "Completed"]


def load_watchlist():
    if not DATA_FILE.exists():
        return []

    try:
        with DATA_FILE.open("r", encoding="utf-8") as file:
            data = json.load(file)
            if isinstance(data, list):
                return data
    except (json.JSONDecodeError, OSError):
        pass

    print("Warning: Could not load watchlist.json. Starting with an empty list.")
    return []


def save_watchlist(watchlist):
    try:
        with DATA_FILE.open("w", encoding="utf-8") as file:
            json.dump(watchlist, file, indent=2)
        print(f"Watchlist saved to {DATA_FILE}.")
    except OSError as error:
        print(f"Error saving file: {error}")


def normalize_title(title):
    return title.strip().lower()


def find_show(watchlist, title):
    target = normalize_title(title)
    for show in watchlist:
        if normalize_title(show.get("title", "")) == target:
            return show
    return None


def input_non_empty(prompt):
    while True:
        value = input(prompt).strip()
        if value:
            return value
        print("Input cannot be empty.")


def input_non_negative_int(prompt):
    while True:
        raw = input(prompt).strip()
        try:
            value = int(raw)
            if value < 0:
                print("Please enter 0 or a positive number.")
                continue
            return value
        except ValueError:
            print("Please enter a valid whole number.")


def input_status(prompt):
    while True:
        print(prompt)
        for idx, status in enumerate(VALID_STATUSES, start=1):
            print(f"{idx}. {status}")

        choice = input("Choose status number: ").strip()
        try:
            choice_num = int(choice)
            if 1 <= choice_num <= len(VALID_STATUSES):
                return VALID_STATUSES[choice_num - 1]
        except ValueError:
            pass

        print("Invalid selection. Try again.")


def add_show(watchlist):
    title = input_non_empty("Title: ")
    if find_show(watchlist, title):
        print("That title is already in your watchlist.")
        return

    progress = input_non_negative_int("Current episode/chapter count: ")
    status = input_status("Select current status:")
    watchlist.append(
        {"title": title, "episode": progress, "status": status}
    )
    print(f"Added: {title}")


def update_show(watchlist):
    title = input_non_empty("Enter title to update: ")
    show = find_show(watchlist, title)
    if not show:
        print("Title not found.")
        return

    print(f"Current: {show['title']} | Progress: {show['episode']} | Status: {show['status']}")

    progress = input_non_negative_int("New episode/chapter count: ")
    status = input_status("Select new status:")

    show["episode"] = progress
    show["status"] = status
    print("Entry updated.")


def delete_show(watchlist):
    title = input_non_empty("Enter title to delete: ")
    show = find_show(watchlist, title)
    if not show:
        print("Title not found.")
        return

    watchlist.remove(show)
    print(f"Deleted: {show['title']}")


def view_watchlist(watchlist):
    if not watchlist:
        print("Your watchlist is empty.")
        return

    headers = ("Title", "Progress", "Status")
    title_width = max(len(headers[0]), *(len(item.get("title", "")) for item in watchlist))
    progress_width = max(len(headers[1]), *(len(str(item.get("episode", 0))) for item in watchlist))
    status_width = max(len(headers[2]), *(len(item.get("status", "")) for item in watchlist))

    separator = f"+-{'-' * title_width}-+-{'-' * progress_width}-+-{'-' * status_width}-+"
    print(separator)
    print(
        f"| {headers[0]:<{title_width}} | {headers[1]:<{progress_width}} | {headers[2]:<{status_width}} |"
    )
    print(separator)

    for show in watchlist:
        print(
            f"| {show.get('title', ''):<{title_width}} | "
            f"{show.get('episode', 0):<{progress_width}} | "
            f"{show.get('status', ''):<{status_width}} |"
        )
    print(separator)


def print_menu():
    print("\nAnime & Manga Watchlist Tracker")
    print("1. Add Show")
    print("2. Update Progress/Status")
    print("3. View List")
    print("4. Delete Show")
    print("5. Save & Quit")


def main():
    watchlist = load_watchlist()

    while True:
        print_menu()
        choice = input("Select an option (1-5): ").strip()

        if choice == "1":
            add_show(watchlist)
        elif choice == "2":
            update_show(watchlist)
        elif choice == "3":
            view_watchlist(watchlist)
        elif choice == "4":
            delete_show(watchlist)
        elif choice == "5":
            save_watchlist(watchlist)
            print("Goodbye.")
            break
        else:
            print("Invalid option. Please choose 1-5.")


if __name__ == "__main__":
    main()
