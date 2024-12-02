import tkinter as tk
from tkinter import ttk, filedialog
from datetime import datetime

# Funktion für Button-Klicks
def on_button_click(button_label):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")[:-3]
    print(f"{timestamp}: {button_label} gedrückt")

def upload_file():
    file = filedialog.askopenfilename(filetypes=[("PDF files", "*.pdf")])
    if file:
        print(f"PDF Datei hochgeladen: {file}")

# Hauptfenster
root = tk.Tk()
root.title("Multi-Agent System Interface")
root.geometry("800x600")
root.option_add("*Font", "Arial 12")

# Notebook für Seiten
notebook = ttk.Notebook(root)
notebook.pack(fill="both", expand=True)

# Seite 1
page1 = ttk.Frame(notebook)
notebook.add(page1, text="Chat Interface")

# Seite 2
page2 = ttk.Frame(notebook)
notebook.add(page2, text="Benutzerinfo")

# --- Layout Seite 1 ---
# Oben: Konversationen und Nachrichten
upper_frame = ttk.Frame(page1)
upper_frame.pack(fill="both", expand=True)

# Linker Bereich: Konversationen
conversation_frame = ttk.Frame(upper_frame)
conversation_frame.pack(side="left", fill="y", padx=10, pady=10)

ttk.Label(conversation_frame, text="Konversationen").grid(row=0, column=0, sticky="w")
ttk.Button(conversation_frame, text="+", command=lambda: on_button_click("+")).grid(row=0, column=1, sticky="e")

conv_list_frame = tk.Frame(conversation_frame, borderwidth=1, relief="solid")
conv_list_frame.grid(row=1, column=0, columnspan=2, sticky="nsew")

conv_scroll = tk.Scrollbar(conv_list_frame, orient="vertical")
conv_scroll.pack(side="right", fill="y")

conv_list = tk.Listbox(conv_list_frame, yscrollcommand=conv_scroll.set)
conv_list.pack(side="left", fill="both", expand=True)
conv_scroll.config(command=conv_list.yview)

for i in range(1, 21):
    conv_list.insert("end", f"Konversation {i}")

# Rechter Bereich: Nachrichten
msg_frame = ttk.Frame(upper_frame)
msg_frame.pack(side="right", fill="both", expand=True, padx=10, pady=10)

msg_canvas = tk.Canvas(msg_frame)
msg_scrollbar = ttk.Scrollbar(msg_frame, orient="vertical", command=msg_canvas.yview)
msg_content = ttk.Frame(msg_canvas)

msg_content.bind("<Configure>", lambda e: msg_canvas.configure(scrollregion=msg_canvas.bbox("all")))
msg_canvas.create_window((0, 0), window=msg_content, anchor="nw")
msg_canvas.configure(yscrollcommand=msg_scrollbar.set)

msg_scrollbar.pack(side="right", fill="y")
msg_canvas.pack(side="left", fill="both", expand=True)

chat_upper_vpadding = 15
chat_lower_vpadding = 15
chat_wraplength = 300
# Dummy-Daten für den Chat
for i in range(1, 21):
    # Agentennachricht (linksbündig, großer Leerraum rechts)
    tk.Label(msg_content, text=f"Agent: Nachricht {i}", anchor="w", relief="solid", wraplength=chat_wraplength).grid(
        row=i * 2 - 1, column=0, columnspan=3, sticky="w", pady=(chat_upper_vpadding, chat_lower_vpadding))  # Großes Padding oben

    # Leerraum für die User-Seite
    tk.Label(msg_content, text="", anchor="e").grid(
        row=i * 2 - 1, column=4, columnspan=3, pady=(chat_upper_vpadding, chat_lower_vpadding))  # Gleicher Platzbedarf

    # Usernachricht (rechtsbündig, großer Leerraum links)
    tk.Label(msg_content, text=f"User: Nachricht {i}", anchor="e", relief="solid", wraplength=chat_wraplength).grid(
        row=i * 2, column=4, columnspan=3, sticky="e", pady=(chat_upper_vpadding, chat_lower_vpadding))  # Großes Padding unten

    # Leerraum für die Agentenseite
    tk.Label(msg_content, text="", anchor="w").grid(
        row=i * 2, column=0, columnspan=3, pady=(chat_upper_vpadding, chat_lower_vpadding))  # Gleicher Platzbedarf
# Unten: Steuerung
lower_frame = ttk.Frame(page1)
lower_frame.pack(fill="x", pady=10)

ttk.Button(lower_frame, text="Benutzerinfo bearbeiten", command=lambda: notebook.select(page2)).grid(row=0, column=0, padx=5)
ttk.Button(lower_frame, text="Arztbrief hochladen", command=upload_file).grid(row=0, column=1, padx=5)

question_entry = ttk.Entry(lower_frame)
question_entry.grid(row=0, column=2, columnspan=3, padx=5)
question_entry.insert(0, "Frage senden")
question_entry.bind("<FocusIn>", lambda e: question_entry.delete(0, tk.END) if question_entry.get() == "Frage senden" else None)

ttk.Button(lower_frame, text="Senden", command=lambda: on_button_click("Senden")).grid(row=0, column=5, padx=5)

# --- Layout Seite 2 ---
# Kopfbereich
header_frame = ttk.Frame(page2)
header_frame.pack(fill="x", pady=10)

ttk.Button(header_frame, text="Zurück zum Chat", command=lambda: notebook.select(page1)).grid(row=0, column=0, padx=5)
ttk.Label(header_frame, text="Benutzerinformationen bearbeiten", font=("Arial", 24)).grid(row=0, column=1, padx=5)

# Hauptbereich
user_info_frame = ttk.Frame(page2)
user_info_frame.pack(fill="both", expand=True)

# Linker Bereich
left_frame = ttk.Frame(user_info_frame)
left_frame.pack(side="left", fill="y", padx=10)

for idx, label in enumerate(["Vorname", "Nachname", "Geburtsdatum"], start=1):
    ttk.Label(left_frame, text=label).grid(row=idx, column=0, sticky="w")
    entry = ttk.Entry(left_frame)
    entry.grid(row=idx, column=1)
    if label == "Geburtsdatum":
        entry.insert(0, "TT.MM.JJJJ")
        entry.bind("<FocusIn>", lambda entry: entry.delete(0, tk.END) if entry.get() == "TT.MM.JJJJ" else None)

# Rechter Bereich
right_frame = ttk.Frame(user_info_frame)
right_frame.pack(side="right", fill="both", expand=True, padx=10)

# Erstelle den Container-Frame
upload_frame = ttk.Frame(right_frame)
upload_frame.grid(row=0, column=0, sticky="w")  # Position des Containers im übergeordneten Widget

# Füge die Elemente in den Container ein
ttk.Label(upload_frame, text="Anamnese").grid(row=0, column=0, sticky="w")
ttk.Button(upload_frame, text="Arztbrief hochladen", command=upload_file).grid(row=0, column=1, padx=5)

doc_canvas = tk.Canvas(right_frame)
doc_scrollbar = ttk.Scrollbar(right_frame, orient="vertical", command=doc_canvas.yview)
doc_content = ttk.Frame(doc_canvas)

doc_content.bind("<Configure>", lambda e: doc_canvas.configure(scrollregion=doc_canvas.bbox("all")))
doc_canvas.create_window((0, 0), window=doc_content, anchor="nw")
doc_canvas.configure(yscrollcommand=doc_scrollbar.set)

doc_scrollbar.grid(row=1, column=1, sticky="ns")
doc_canvas.grid(row=1, column=0, sticky="nsew")

# Dummy-Daten für die Liste der angezeigten Arztbriefe
for i in range(1, 11):
    ttk.Label(doc_content, text=f"Dokument {i}", relief="solid").grid(row=i, column=0, sticky="w", pady=2)
    ttk.Button(doc_content, text="🗑", command=lambda: on_button_click("Löschen")).grid(row=i, column=1, sticky="e")

# Start
root.mainloop()
