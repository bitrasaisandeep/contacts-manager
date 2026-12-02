"""
Contact Management System
-------------------------
A command-line app to add, view, search, edit and delete contacts.
Contacts are saved in contacts.json, so they are still there
the next time you run the program.

Run it with:  python contacts.py
"""

import json
import os
import re

# The data file lives next to this script, wherever you run it from.
DATA_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "contacts.json")


# ---------- Saving and loading ----------

def load_contacts():
    """Read contacts from the JSON file. Return an empty list if none exist yet."""
    if not os.path.exists(DATA_FILE):
        return []
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, OSError):
        print("Warning: could not read the contacts file. Starting with an empty list.")
        return []


def save_contacts(contacts):
    """Write all contacts to the JSON file."""
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(contacts, f, indent=4, ensure_ascii=False)


# ---------- Validation ----------

def is_valid_phone(phone):
    """Accept 10 to 15 digits, optionally with +, spaces or dashes."""
    digits = re.sub(r"[\s\-+]", "", phone)
    return digits.isdigit() and 10 <= len(digits) <= 15


def is_valid_email(email):
    """Very simple email check. An empty email is allowed."""
    if email == "":
        return True
    return re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email) is not None


def ask_phone(current=None):
    """Keep asking until the user types a valid phone number."""
    while True:
        prompt = "Phone"
        if current:
            prompt += f" [{current}]"
        phone = input(prompt + ": ").strip()
        if phone == "" and current:
            return current
        if is_valid_phone(phone):
            return phone
        print("  Invalid phone. Use 10-15 digits (you may include +, spaces or dashes).")


def ask_email(current=None):
    """Keep asking until the user types a valid email (or leaves it blank)."""
    while True:
        prompt = "Email (optional)"
        if current:
            prompt += f" [{current}]"
        email = input(prompt + ": ").strip()
        if email == "" and current is not None:
            return current
        if is_valid_email(email):
            return email
        print("  Invalid email. Example: name@example.com")


# ---------- Helpers ----------

def find_by_name(contacts, name):
    """Return the contact whose name matches exactly (ignoring case), or None."""
    for contact in contacts:
        if contact["name"].lower() == name.lower():
            return contact
    return None


def print_contact(contact, number=None):
    prefix = f"{number}. " if number is not None else ""
    print(f"{prefix}{contact['name']}")
    print(f"     Phone: {contact['phone']}")
    if contact.get("email"):
        print(f"     Email: {contact['email']}")
    if contact.get("address"):
        print(f"     Address: {contact['address']}")


def choose_contact(contacts, matches):
    """If several contacts match, let the user pick one. Return the contact or None."""
    if not matches:
        print("No matching contacts found.")
        return None
    if len(matches) == 1:
        return matches[0]
    print(f"\n{len(matches)} contacts found:")
    for i, contact in enumerate(matches, start=1):
        print_contact(contact, i)
    choice = input("Enter the number of the contact (or press Enter to cancel): ").strip()
    if choice.isdigit() and 1 <= int(choice) <= len(matches):
        return matches[int(choice) - 1]
    print("Cancelled.")
    return None


def search(contacts, text):
    """Return contacts whose name, phone or email contains the text."""
    text = text.lower()
    return [
        c for c in contacts
        if text in c["name"].lower()
        or text in c["phone"].lower()
        or text in c.get("email", "").lower()
    ]


# ---------- Menu actions ----------

def add_contact(contacts):
    print("\n--- Add Contact ---")
    name = input("Name: ").strip()
    if name == "":
        print("Name cannot be empty.")
        return
    if find_by_name(contacts, name):
        print("A contact with that name already exists. Use Edit instead.")
        return
    phone = ask_phone()
    email = ask_email()
    address = input("Address (optional): ").strip()
    contacts.append({"name": name, "phone": phone, "email": email, "address": address})
    save_contacts(contacts)
    print(f"Saved '{name}'.")


def view_contacts(contacts):
    print("\n--- All Contacts ---")
    if not contacts:
        print("No contacts yet. Add one from the menu.")
        return
    for i, contact in enumerate(sorted(contacts, key=lambda c: c["name"].lower()), start=1):
        print_contact(contact, i)
    print(f"\nTotal: {len(contacts)}")


def search_contacts(contacts):
    print("\n--- Search ---")
    text = input("Search by name, phone or email: ").strip()
    if text == "":
        print("Nothing to search for.")
        return
    results = search(contacts, text)
    if not results:
        print("No matching contacts found.")
        return
    for i, contact in enumerate(results, start=1):
        print_contact(contact, i)


def edit_contact(contacts):
    print("\n--- Edit Contact ---")
    text = input("Search for the contact to edit: ").strip()
    contact = choose_contact(contacts, search(contacts, text))
    if contact is None:
        return
    print("Press Enter to keep the current value.")
    new_name = input(f"Name [{contact['name']}]: ").strip()
    if new_name:
        other = find_by_name(contacts, new_name)
        if other and other is not contact:
            print("Another contact already has that name. Name not changed.")
        else:
            contact["name"] = new_name
    contact["phone"] = ask_phone(contact["phone"])
    contact["email"] = ask_email(contact.get("email", ""))
    new_address = input(f"Address [{contact.get('address', '')}]: ").strip()
    if new_address:
        contact["address"] = new_address
    save_contacts(contacts)
    print("Contact updated.")


def delete_contact(contacts):
    print("\n--- Delete Contact ---")
    text = input("Search for the contact to delete: ").strip()
    contact = choose_contact(contacts, search(contacts, text))
    if contact is None:
        return
    print_contact(contact)
    confirm = input("Delete this contact? (y/n): ").strip().lower()
    if confirm == "y":
        contacts.remove(contact)
        save_contacts(contacts)
        print("Contact deleted.")
    else:
        print("Cancelled.")


# ---------- Main program ----------

def show_menu():
    print("\n==============================")
    print("   CONTACT MANAGEMENT SYSTEM")
    print("==============================")
    print("1. Add contact")
    print("2. View all contacts")
    print("3. Search contacts")
    print("4. Edit contact")
    print("5. Delete contact")
    print("6. Exit")


def main():
    contacts = load_contacts()
    actions = {
        "1": add_contact,
        "2": view_contacts,
        "3": search_contacts,
        "4": edit_contact,
        "5": delete_contact,
    }
    while True:
        show_menu()
        choice = input("Choose an option (1-6): ").strip()
        if choice == "6":
            print("Goodbye!")
            break
        action = actions.get(choice)
        if action:
            action(contacts)
        else:
            print("Please enter a number from 1 to 6.")


if __name__ == "__main__":
    main()
