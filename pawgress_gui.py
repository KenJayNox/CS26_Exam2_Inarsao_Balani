import re
import tkinter as tk
from tkinter import ttk, messagebox

pets, sessions = [], []

def age_text(pet):
    unit = pet["age_unit"].lower()
    return f"{pet['age']:g} {unit[:-1] if pet['age'] == 1 else unit}"

def pet_sessions(pet):
    return [s for s in sessions if s["pet_id"] == pet["id"]]

def check_pet(data):
    if not data["name"] or not data["goal"]:
        raise ValueError("Pet name and therapy goal cannot be empty.")
    limit = 360 if data["age_unit"] == "Months" else 30
    if not re.fullmatch(r"\d+(\.\d+)?", data["age"]) or float(data["age"]) > limit:
        raise ValueError(f"Age must be a number from 0 to {limit}.")
    return {**data, "age": float(data["age"])}

def check_session(data):
    for key, high in (("minutes", 240), ("score", 10)):
        if not data[key].isdecimal() or not 1 <= int(data[key]) <= high:
            raise ValueError(f"{key.title()} must be a whole number from 1 to {high}.")
    return {key: int(value) for key, value in data.items()}

PET_FIELDS = [("name", "Pet name", None), ("species", "Species", ["Dog", "Cat"]),
              ("age", "Age", None), ("age_unit", "Age unit", ["Years", "Months"]),
              ("goal", "Therapy goal", None)]
SESSION_FIELDS = [("minutes", "Minutes (1-240)", None), ("score", "Score (1-10)", None)]

def form(title, fields, check, old={}):
    """Show a pop-up form. Return the checked values, or None if cancelled."""
    window, inputs, result = tk.Toplevel(padx=15, pady=15), {}, []
    window.title(title)
    for row, (key, label, options) in enumerate(fields):
        ttk.Label(window, text=label).grid(row=row, column=0, sticky="w", pady=3)
        value = old.get(key, options[0] if options else "")
        inputs[key] = tk.StringVar(value=f"{value:g}" if key == "age" and old else value)
        widget = (ttk.Combobox(window, textvariable=inputs[key], values=options, state="readonly")
                  if options else ttk.Entry(window, textvariable=inputs[key]))
        widget.grid(row=row, column=1, sticky="ew", padx=(10, 0))

    def save():
        try:
            result.append(check({k: v.get().strip() for k, v in inputs.items()}))
            window.destroy()
        except ValueError as error:
            messagebox.showerror("Invalid input", str(error), parent=window)

    ttk.Button(window, text="Save", command=save).grid(row=len(fields), column=1, pady=(10, 0))
    window.wait_visibility()
    window.grab_set()
    window.wait_window()
    return result[0] if result else None

def make_panel(title, columns, actions, side):
    """Create a titled table with its buttons."""
    panel = ttk.LabelFrame(root, text=title, padding=8)
    panel.pack(side=side, fill="both", expand=True, padx=8, pady=8)
    bar = ttk.Frame(panel)
    bar.pack(side="bottom", pady=(8, 0))
    for text, command in actions:
        ttk.Button(bar, text=text, command=command).pack(side="left", padx=3)
    table = ttk.Treeview(panel, columns=columns, show="headings", selectmode="browse")
    for column in columns:
        table.heading(column, text=column)
        table.column(column, width=90)
    table.pack(fill="both", expand=True)
    return table

def selected_pet(warn=True):
    chosen = pet_table.selection()
    if not chosen and warn:
        messagebox.showinfo("PAWgress", "Please select a pet first.")
    return next((p for p in pets if chosen and p["id"] == int(chosen[0])), None)

def selected_session():
    if not selected_pet():
        return None
    chosen = session_table.selection()
    if not chosen:
        messagebox.showinfo("PAWgress", "Please select a session first.")
        return None
    return pet_sessions(selected_pet())[int(chosen[0])]

def show_details(event=None):
    session_table.delete(*session_table.get_children())
    pet = selected_pet(warn=False)
    if not pet:
        report.config(text="Select a pet to see its progress.")
        return
    history = pet_sessions(pet)
    text = (f"Pet: {pet['name']}\nSpecies: {pet['species']}\n"
            f"Age: {age_text(pet)} old\nTherapy Goal: {pet['goal']}\n")
    if history:
        change = history[-1]["score"] - history[0]["score"]
        trend = "Improving" if change > 0 else "Declining" if change < 0 else "Unchanged"
        text += (f"Sessions: {len(history)}\n"
                 f"Total Minutes: {sum(s['minutes'] for s in history)}\n"
                 f"Average Score: {sum(s['score'] for s in history) / len(history):.2f}\n"
                 f"Trend: {trend}")
    report.config(text=text if history else text + "No sessions recorded yet.")
    for i, s in enumerate(history):
        session_table.insert("", "end", iid=i, values=(i + 1, s["minutes"], f"{s['score']}/10"))

def refresh(select=None):
    pet_table.delete(*pet_table.get_children())
    for p in pets:
        pet_table.insert("", "end", iid=p["id"],
                         values=(p["name"], p["species"], age_text(p), p["goal"]))
    if select:
        pet_table.selection_set(select)
    show_details()

def register_pet():
    data = form("Register Pet", PET_FIELDS, check_pet)
    if data:
        pets.append({"id": max((p["id"] for p in pets), default=0) + 1, **data})
        refresh(pets[-1]["id"])

def update_pet():
    pet = selected_pet()
    data = pet and form("Update Pet", PET_FIELDS, check_pet, pet)
    if data:
        pet.update(data)
        refresh(pet["id"])

def delete_pet():
    pet = selected_pet()
    if pet and messagebox.askyesno("Delete Pet", f"Delete {pet['name']} and all sessions?"):
        pets.remove(pet)
        sessions[:] = [s for s in sessions if s["pet_id"] != pet["id"]]
        refresh()

def record_session():
    pet = selected_pet()
    data = pet and form("Record Session", SESSION_FIELDS, check_session)
    if data:
        sessions.append({"pet_id": pet["id"], **data})
        show_details()

def update_session():
    session = selected_session()
    data = session and form("Update Session", SESSION_FIELDS, check_session, session)
    if data:
        session.update(data)
        show_details()

def delete_session():
    session = selected_session()
    if session and messagebox.askyesno("Delete Session", "Delete this session?"):
        sessions.remove(session)
        show_details()

root = tk.Tk()
root.title("PAWgress - Therapy System for Pets")
root.geometry("1000x650")
ttk.Label(root, text="PAWgress", font=("Segoe UI", 20, "bold")).pack(pady=(10, 0))
ttk.Button(root, text="Exit", command=root.destroy).pack(side="bottom", pady=(0, 10))
report = ttk.Label(root, padding=8, wraplength=980)
report.pack(side="bottom", fill="x")
pet_table = make_panel("Registered Pets", ["Name", "Species", "Age", "Therapy Goal"],
    [("Register Pet", register_pet), ("Update Pet", update_pet), ("Delete Pet", delete_pet)], "left")
session_table = make_panel("Therapy Sessions", ["Session", "Minutes", "Score"],
    [("Record", record_session), ("Update", update_session), ("Delete", delete_session)], "left")
pet_table.bind("<<TreeviewSelect>>", show_details)
refresh()
root.mainloop()