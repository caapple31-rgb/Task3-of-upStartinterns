
"""Menu-driven contact book that saves its contacts to a JSON file."""

import json
import os

DATA_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "contacts.json")


# ---------- storage ----------

def load_contacts():
    """Return the saved contacts, or an empty list if the file is missing or broken."""
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, ValueError):  # missing, unreadable, or invalid JSON
        return []

    if not isinstance(data, list):
        return []

    # Keep only well-formed entries so one bad record can't break the program.
    contacts = []
    for item in data:
        if isinstance(item, dict) and str(item.get("name", "")).strip():
            contacts.append({
                "name": str(item.get("name", "")).strip(),
                "phone": str(item.get("phone", "")).strip(),
                "email": str(item.get("email", "")).strip(),
            })
    return contacts


def save_contacts(contacts):
    """Write contacts to disk via a temp file so a crash can't corrupt the data."""
    tmp_path = DATA_FILE + ".tmp"
    with open(tmp_path, "w", encoding="utf-8") as f:
        json.dump(contacts, f, indent=2, ensure_ascii=False)
    os.replace(tmp_path, DATA_FILE)


# ---------- helpers ----------

def show(contact, number=None):
    prefix = f"{number}. " if number is not None else ""
    print(f"{prefix}{contact['name']}")
    print(f"     Phone: {contact['phone'] or '-'}")
    print(f"     Email: {contact['email'] or '-'}")


def find_matches(contacts, term):
    """Return (index, contact) pairs whose name contains the term (case-insensitive)."""
    term = term.strip().lower()
    return [(i, c) for i, c in enumerate(contacts) if term in c["name"].lower()]


def choose_match(contacts, action):
    """Search by name and let the user pick one result. Returns an index or None."""
    term = input(f"Name (or part of a name) to {action}: ").strip()
    if not term:
        print("Nothing entered.")
        return None

    matches = find_matches(contacts, term)
    if not matches:
        print("No contacts found.")
        return None

    if len(matches) == 1:
        return matches[0][0]

    print(f"{len(matches)} matches:")
    for n, (_, c) in enumerate(matches, 1):
        show(c, n)
    choice = input(f"Number to {action} (blank to cancel): ").strip()
    if choice.isdigit() and 1 <= int(choice) <= len(matches):
        return matches[int(choice) - 1][0]
    print("Cancelled.")
    return None


# ---------- actions ----------

def add_contact(contacts):
    name = input("Name: ").strip()
    if not name:
        print("A contact needs a name.")
        return
    phone = input("Phone: ").strip()
    email = input("Email: ").strip()
    contacts.append({"name": name, "phone": phone, "email": email})
    save_contacts(contacts)
    print(f"Added {name}.")


def list_contacts(contacts):
    if not contacts:
        print("No contacts yet.")
        return
    for n, c in enumerate(sorted(contacts, key=lambda c: c["name"].lower()), 1):
        show(c, n)


def search_contacts(contacts):
    term = input("Search for: ").strip()
    if not term:
        print("Nothing entered.")
        return
    matches = find_matches(contacts, term)
    if not matches:
        print("No contacts found.")
        return
    for n, (_, c) in enumerate(matches, 1):
        show(c, n)


def edit_contact(contacts):
    index = choose_match(contacts, "edit")
    if index is None:
        return
    contact = contacts[index]
    print("Leave a field blank to keep its current value.")
    name = input(f"Name [{contact['name']}]: ").strip()
    phone = input(f"Phone [{contact['phone']}]: ").strip()
    email = input(f"Email [{contact['email']}]: ").strip()
    if name:
        contact["name"] = name
    if phone:
        contact["phone"] = phone
    if email:
        contact["email"] = email
    save_contacts(contacts)
    print("Contact updated.")


def delete_contact(contacts):
    index = choose_match(contacts, "delete")
    if index is None:
        return
    contact = contacts[index]
    if input(f"Delete {contact['name']}? (y/n): ").strip().lower() == "y":
        contacts.pop(index)
        save_contacts(contacts)
        print("Contact deleted.")
    else:
        print("Cancelled.")


# ---------- main loop ----------

MENU = """
=== Contact Book ===
1. Add contact
2. List contacts
3. Search contacts
4. Edit contact
5. Delete contact
6. Quit
"""


def main():
    contacts = load_contacts()
    actions = {
        "1": add_contact,
        "2": list_contacts,
        "3": search_contacts,
        "4": edit_contact,
        "5": delete_contact,
    }

    while True:
        print(MENU)
        try:
            choice = input("Choose an option (1-6): ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye!")
            break

        if choice == "6":
            print("Goodbye!")
            break
        action = actions.get(choice)
        if action is None:
            print("Please enter a number from 1 to 6.")
            continue
        try:
            action(contacts)
        except (EOFError, KeyboardInterrupt):
            print("\nCancelled.")
        except OSError as err:
            print(f"Could not save contacts: {err}")


if __name__ == "__main__":
    main()
