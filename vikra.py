import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
from datetime import datetime
from pathlib import Path

APP_DIR = Path(__file__).resolve().parent
DB_FILE = APP_DIR / "vikra_records.db"

FIELDS = [
    ("name", "Patient Name"),
    ("age", "Age"),
    ("gender", "Gender"),
    ("contact", "Contact"),
    ("complaint", "Main Complaint"),
    ("duration", "Complaint Duration"),
    ("history", "Previous Medical History"),
    ("medicines", "Current Medicines"),
    ("allergies", "Allergies"),
    ("diet", "Diet / Lifestyle"),
    ("prakriti", "Prakriti"),
    ("agni", "Agni"),
    ("koshtha", "Koshtha"),
]

def init_db():
    con = sqlite3.connect(DB_FILE)
    cur = con.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS patients (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            created_at TEXT NOT NULL,
            name TEXT NOT NULL,
            age TEXT,
            gender TEXT,
            contact TEXT,
            complaint TEXT,
            duration TEXT,
            history TEXT,
            medicines TEXT,
            allergies TEXT,
            diet TEXT,
            prakriti TEXT,
            agni TEXT,
            koshtha TEXT
        )
    """)
    con.commit()
    con.close()

def get_values():
    data = {}
    for key, _ in FIELDS:
        if key in text_widgets:
            data[key] = text_widgets[key].get("1.0", "end-1c").strip()
        else:
            data[key] = entries[key].get().strip()
    return data

def clear_form():
    for e in entries.values():
        e.delete(0, tk.END)
    for w in text_widgets.values():
        w.delete("1.0", tk.END)
    selected_id.set("")
    status_var.set("Form cleared.")

def save_patient():
    data = get_values()
    if not data["name"]:
        messagebox.showwarning("Missing information", "Patient Name is required.")
        return

    con = sqlite3.connect(DB_FILE)
    cur = con.cursor()
    cur.execute("""
        INSERT INTO patients
        (created_at,name,age,gender,contact,complaint,duration,history,
         medicines,allergies,diet,prakriti,agni,koshtha)
        VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)
    """, (
        datetime.now().strftime("%Y-%m-%d %H:%M"),
        data["name"], data["age"], data["gender"], data["contact"],
        data["complaint"], data["duration"], data["history"],
        data["medicines"], data["allergies"], data["diet"],
        data["prakriti"], data["agni"], data["koshtha"]
    ))
    con.commit()
    new_id = cur.lastrowid
    con.close()

    selected_id.set(str(new_id))
    status_var.set(f"Record saved successfully. Patient ID: VIKRA-{new_id:04d}")
    refresh_records()
    messagebox.showinfo("Saved", f"Patient record saved.\nPatient ID: VIKRA-{new_id:04d}")

def search_records():
    query = search_var.get().strip()
    con = sqlite3.connect(DB_FILE)
    cur = con.cursor()
    if query:
        cur.execute("""
            SELECT id, name, age, gender, complaint, created_at
            FROM patients
            WHERE name LIKE ? OR CAST(id AS TEXT) LIKE ?
            ORDER BY id DESC
        """, (f"%{query}%", f"%{query}%"))
    else:
        cur.execute("""
            SELECT id, name, age, gender, complaint, created_at
            FROM patients ORDER BY id DESC
        """)
    rows = cur.fetchall()
    con.close()

    for item in tree.get_children():
        tree.delete(item)
    for row in rows:
        tree.insert("", tk.END, values=row)

def refresh_records():
    search_var.set("")
    search_records()

def load_selected(event=None):
    selected = tree.selection()
    if not selected:
        return
    item = tree.item(selected[0])
    pid = item["values"][0]

    con = sqlite3.connect(DB_FILE)
    cur = con.cursor()
    cur.execute("""
        SELECT id,name,age,gender,contact,complaint,duration,history,
               medicines,allergies,diet,prakriti,agni,koshtha
        FROM patients WHERE id=?
    """, (pid,))
    row = cur.fetchone()
    con.close()

    if not row:
        return

    selected_id.set(str(row[0]))
    values = dict(zip(
        ["id"] + [k for k, _ in FIELDS],
        row
    ))
    for key, _ in FIELDS:
        if key in text_widgets:
            text_widgets[key].delete("1.0", tk.END)
            text_widgets[key].insert("1.0", values[key] or "")
        else:
            entries[key].delete(0, tk.END)
            entries[key].insert(0, values[key] or "")
    status_var.set(f"Loaded Patient ID: VIKRA-{pid:04d}")

def generate_summary():
    data = get_values()
    if not data["name"]:
        messagebox.showwarning("No patient", "Enter or load a patient record first.")
        return

    summary = f"""VIKRA — PATIENT CASE SUMMARY
========================================
Patient ID: {('VIKRA-' + selected_id.get().zfill(4)) if selected_id.get() else 'Not saved'}
Name: {data['name']}
Age: {data['age']}
Gender: {data['gender']}
Contact: {data['contact']}

CASE INFORMATION
----------------------------------------
Main Complaint: {data['complaint']}
Duration: {data['duration']}
Previous Medical History: {data['history']}
Current Medicines: {data['medicines']}
Allergies: {data['allergies']}
Diet / Lifestyle: {data['diet']}

SELECTED AYURVEDA FIELDS
----------------------------------------
Prakriti: {data['prakriti']}
Agni: {data['agni']}
Koshtha: {data['koshtha']}

Generated: {datetime.now().strftime("%Y-%m-%d %H:%M")}

NOTE:
This prototype is for digital documentation only.
It does not diagnose conditions or prescribe treatment.
"""
    summary_box.delete("1.0", tk.END)
    summary_box.insert("1.0", summary)

def export_summary():
    text = summary_box.get("1.0", "end-1c").strip()
    if not text:
        messagebox.showwarning("No summary", "Generate a summary first.")
        return
    pid = selected_id.get() or "unsaved"
    filename = APP_DIR / f"VIKRA_summary_{pid}.txt"
    filename.write_text(text, encoding="utf-8")
    messagebox.showinfo("Exported", f"Summary saved as:\n{filename.name}")

def delete_selected():
    pid = selected_id.get()
    if not pid:
        messagebox.showwarning("No record selected", "Load a patient record first.")
        return
    if not messagebox.askyesno("Confirm deletion", "Delete this test record?"):
        return
    con = sqlite3.connect(DB_FILE)
    con.execute("DELETE FROM patients WHERE id=?", (pid,))
    con.commit()
    con.close()
    clear_form()
    refresh_records()
    status_var.set("Record deleted.")

init_db()

root = tk.Tk()
root.title("VIKRA — Ayurveda Digital Case-Taking")
root.geometry("1180x760")
root.minsize(1000, 650)

style = ttk.Style()
try:
    style.theme_use("clam")
except tk.TclError:
    pass

style.configure("Title.TLabel", font=("Segoe UI", 20, "bold"))
style.configure("Sub.TLabel", font=("Segoe UI", 10))
style.configure("Section.TLabel", font=("Segoe UI", 12, "bold"))
style.configure("Accent.TButton", font=("Segoe UI", 10, "bold"))

header = ttk.Frame(root, padding=(20, 15))
header.pack(fill="x")
ttk.Label(header, text="VIKRA", style="Title.TLabel").pack(anchor="w")
ttk.Label(
    header,
    text="Vaidya Integrated Knowledge & Record Application  •  Digital Patient Case-Taking & Documentation",
    style="Sub.TLabel"
).pack(anchor="w", pady=(2, 0))

notebook = ttk.Notebook(root)
notebook.pack(fill="both", expand=True, padx=15, pady=(0, 10))

# Entry tab
entry_tab = ttk.Frame(notebook, padding=15)
notebook.add(entry_tab, text="  Patient Case  ")

canvas = tk.Canvas(entry_tab, highlightthickness=0)
scroll = ttk.Scrollbar(entry_tab, orient="vertical", command=canvas.yview)
form = ttk.Frame(canvas)
form.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
canvas.create_window((0, 0), window=form, anchor="nw")
canvas.configure(yscrollcommand=scroll.set)
canvas.pack(side="left", fill="both", expand=True)
scroll.pack(side="right", fill="y")

entries = {}
text_widgets = {}
selected_id = tk.StringVar(value="")

row = 0
ttk.Label(form, text="Patient Profile", style="Section.TLabel").grid(row=row, column=0, columnspan=4, sticky="w", pady=(0, 10))
row += 1

simple = [("name","Patient Name"),("age","Age"),("gender","Gender"),("contact","Contact")]
for key, label in simple:
    ttk.Label(form, text=label).grid(row=row, column=0, sticky="w", padx=(0,8), pady=5)
    e = ttk.Entry(form, width=42)
    e.grid(row=row, column=1, sticky="ew", pady=5)
    entries[key] = e
    row += 1

ttk.Label(form, text="Case Information", style="Section.TLabel").grid(row=row, column=0, columnspan=4, sticky="w", pady=(18, 10))
row += 1

long_fields = [
    ("complaint","Main Complaint"),
    ("duration","Complaint Duration"),
    ("history","Previous Medical History"),
    ("medicines","Current Medicines"),
    ("allergies","Allergies"),
    ("diet","Diet / Lifestyle"),
]
for key, label in long_fields:
    ttk.Label(form, text=label).grid(row=row, column=0, sticky="nw", padx=(0,8), pady=5)
    t = tk.Text(form, width=70, height=2, wrap="word")
    t.grid(row=row, column=1, columnspan=2, sticky="ew", pady=5)
    text_widgets[key] = t
    row += 1

ttk.Label(form, text="Selected Ayurveda Fields", style="Section.TLabel").grid(row=row, column=0, columnspan=4, sticky="w", pady=(18, 10))
row += 1

ayur = [("prakriti","Prakriti"),("agni","Agni"),("koshtha","Koshtha")]
for key, label in ayur:
    ttk.Label(form, text=label).grid(row=row, column=0, sticky="w", padx=(0,8), pady=5)
    e = ttk.Entry(form, width=42)
    e.grid(row=row, column=1, sticky="ew", pady=5)
    entries[key] = e
    row += 1

buttons = ttk.Frame(form)
buttons.grid(row=row, column=0, columnspan=4, sticky="w", pady=18)
ttk.Button(buttons, text="Save Patient Record", style="Accent.TButton", command=save_patient).pack(side="left", padx=(0,8))
ttk.Button(buttons, text="Generate Summary", command=generate_summary).pack(side="left", padx=8)
ttk.Button(buttons, text="Clear Form", command=clear_form).pack(side="left", padx=8)
ttk.Button(buttons, text="Delete Selected", command=delete_selected).pack(side="left", padx=8)

# Records tab
records_tab = ttk.Frame(notebook, padding=15)
notebook.add(records_tab, text="  Records & Search  ")

search_bar = ttk.Frame(records_tab)
search_bar.pack(fill="x", pady=(0,10))
search_var = tk.StringVar()
ttk.Label(search_bar, text="Search name / ID:").pack(side="left")
ttk.Entry(search_bar, textvariable=search_var, width=35).pack(side="left", padx=8)
ttk.Button(search_bar, text="Search", command=search_records).pack(side="left", padx=4)
ttk.Button(search_bar, text="Show All", command=refresh_records).pack(side="left", padx=4)

columns = ("ID","Name","Age","Gender","Complaint","Created")
tree = ttk.Treeview(records_tab, columns=columns, show="headings", height=18)
for c in columns:
    tree.heading(c, text=c)
widths = {"ID":60,"Name":180,"Age":60,"Gender":90,"Complaint":280,"Created":150}
for c,w in widths.items():
    tree.column(c, width=w, anchor="w")
tree.pack(fill="both", expand=True)
tree.bind("<Double-1>", load_selected)
ttk.Label(records_tab, text="Double-click a record to load it into the Patient Case tab.", style="Sub.TLabel").pack(anchor="w", pady=8)

# Summary tab
summary_tab = ttk.Frame(notebook, padding=15)
notebook.add(summary_tab, text="  Case Summary  ")
ttk.Label(summary_tab, text="Generated Case Summary", style="Section.TLabel").pack(anchor="w", pady=(0,8))
summary_box = tk.Text(summary_tab, wrap="word", font=("Consolas", 10))
summary_box.pack(fill="both", expand=True)
ttk.Button(summary_tab, text="Export Summary as TXT", command=export_summary).pack(anchor="e", pady=10)

status_var = tk.StringVar(value="Ready. Use fictional/test patient data for demonstration.")
status = ttk.Label(root, textvariable=status_var, relief="sunken", anchor="w", padding=6)
status.pack(fill="x", side="bottom")

refresh_records()
root.mainloop()
