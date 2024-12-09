import tkinter as tk
from tkinter import ttk, filedialog
from datetime import datetime

# Logger-Funktion
# Zur Erweiterbarkeit wird diese für das Logging benutzt
# anstelle des normalen print()
# Aktuell wird zusätzlich die Zeit
# auf die Millisekunde genau mit geloggt.
def log_action(action):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")[:-3]
    print(f"{timestamp}: {action}")

# Methoden pro Button/Dateiupload,
# um die einzelnen Funktionen modularer
# implementieren zu können
def chat_add_conversation():
    log_action("Konversation hinzugefügt")

def chat_send_prompt():
    log_action("Prompt gesendet")

def chat_attach_ehr():
    file = filedialog.askopenfilename(filetypes=[("PDF files", "*.pdf")])
    if file:
        log_action("Arztbrief an Chatnachricht angehängt")

def user_settings_upload_ehr():
    file = filedialog.askopenfilename(filetypes=[("PDF files", "*.pdf")])
    if file:
        log_action("Arztbrief hochgeladen über Benutzereinstellungen")

def user_settings_delete_ehr():
    log_action("Arztbrief gelöscht")


# Hauptfenster, Definition relevanter Parameter
# wie der Standardschriftart und -Größe
# und der Fenstergröße
root = tk.Tk()
root.title("Multi-Agent System Interface")
root.geometry("800x600")
root.option_add("*Font", "Arial 12")

# Notebook für Seiten
# Ein Notebook ist in der ttk-Bibliothek
# eine Struktur, in der mehrere Tabs oben angezeigt werden.
notebook = ttk.Notebook(root)
notebook.pack(fill="both", expand=True)

# Seite 1: Chat
page1 = ttk.Frame(notebook)
notebook.add(page1, text="Chat Interface")

# Seite 2: Benutzerdaten
page2 = ttk.Frame(notebook)
notebook.add(page2, text="Benutzerinfo")

# --- Layout Seite 1: Chat ---
# Oben: Konversationen und Nachrichten
upper_frame = ttk.Frame(page1)
upper_frame.pack(fill="both", expand=True)

# Linker Bereich: Konversationen
# Umfassendes Frame der Elemente der Konversationsauswahl
conversation_frame = ttk.Frame(upper_frame)
conversation_frame.pack(side="left", fill="y", padx=10, pady=10)

# Hier wird der gelabelte Button zum Erstellen von Konversationen implementiert
ttk.Label(conversation_frame, text="Konversationen").grid(row=0, column=0, sticky="w")
ttk.Button(conversation_frame, text="+", command=lambda: chat_add_conversation()).grid(row=0, column=1, sticky="e")

# Hier kommen die erstellten Konversationen hin.
conv_list_frame = tk.Frame(conversation_frame, borderwidth=1, relief="solid")
conv_list_frame.grid(row=1, column=0, columnspan=2, sticky="nsew")

# Wenn es viele Konversationen gibt,
# wird eine Scrollbar an der Liste der Konversationen angezeigt
conv_scroll = tk.Scrollbar(conv_list_frame, orient="vertical")
conv_scroll.pack(side="right", fill="y")

# Die Liste der Konversationen und die Scrollbar werden
# zu einem Element zusammengesetzt.
conv_list = tk.Listbox(conv_list_frame, yscrollcommand=conv_scroll.set)
conv_list.pack(side="left", fill="both", expand=True)
conv_scroll.config(command=conv_list.yview)

# Dummy-Daten
for i in range(1, 21):
    conv_list.insert("end", f"Konversation {i}")

# Rechter Bereich: Nachrichten
# Container für den Bereich, wo die Nachrichten angezeigt werden
msg_frame = ttk.Frame(upper_frame)
msg_frame.pack(side="right", fill="both", expand=True, padx=10, pady=10)

# Instanziierung des Canvas, Scrollbar und dem Ort, wo die Nachrichteninhalte angezeigt werden
msg_canvas = tk.Canvas(msg_frame)
msg_scrollbar = ttk.Scrollbar(msg_frame, orient="vertical", command=msg_canvas.yview)
msg_content = ttk.Frame(msg_canvas)

# Verbindung des Canvas, der Scrollbar und den Nachrichteninhalten
msg_content.bind("<Configure>", lambda e: msg_canvas.configure(scrollregion=msg_canvas.bbox("all")))
msg_canvas.create_window((0, 0), window=msg_content, anchor="nw")
msg_canvas.configure(yscrollcommand=msg_scrollbar.set)

# Zusammenfügung und Anordnung des Canvas, der Scrollbar und den Nachrichteninhalten in den Container
msg_scrollbar.pack(side="right", fill="y")
msg_canvas.pack(side="left", fill="both", expand=True)

# Style-Konstanten für die Chatnachrichten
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

# Unten: Steuerung des Chats
lower_frame = ttk.Frame(page1)
lower_frame.pack(fill="x", pady=10)

# Button "Benutzerinfo bearbeiten" - Führt zu Seite 2: Benutzerinformationen
ttk.Button(lower_frame, text="Benutzerinfo bearbeiten", command=lambda: notebook.select(page2)).grid(row=0, column=0, padx=5)

# Button "Arztbrief hochladen" - Erlaubt ein Dokument an die Anfrage zu hängen
ttk.Button(lower_frame, text="Arztbrief hochladen", command=chat_attach_ehr).grid(row=0, column=1, padx=5)

# Eingabefeld für die textuelle Frage,
# wobei der Platzhaltertext auf die Funktion des Eingabebereichs hinweist
question_entry = ttk.Entry(lower_frame)
question_entry.grid(row=0, column=2, columnspan=3, padx=5)
question_entry_placeholder="Frage senden"
question_entry.insert(0, question_entry_placeholder)
question_entry.bind("<FocusIn>", lambda e: question_entry.delete(0, tk.END) if question_entry.get() == question_entry_placeholder else None)
question_entry.bind("<FocusOut>", lambda e: question_entry.insert(0, question_entry_placeholder) if question_entry.get() == "" else question_entry.get())

# Senden-Button
ttk.Button(lower_frame, text="Senden", command=lambda: chat_send_prompt()).grid(row=0, column=5, padx=5)

# --- Layout Seite 2 ---
# Kopfbereich
header_frame = ttk.Frame(page2)
header_frame.pack(fill="x", pady=10)

# Zurück-Button, der zum Chat weiterleitet;
# Alternative zu dem Seitenwechsel über die Notebook-Tabs
ttk.Button(header_frame, text="Zurück zum Chat", command=lambda: notebook.select(page1)).grid(row=0, column=0, padx=5)

# Überschrift
ttk.Label(header_frame, text="Benutzerinformationen bearbeiten", font=("Arial", 24)).grid(row=0, column=1, padx=5)

# Hauptbereich
# Erstellung des Containers für die Eingabeelemente der Benutzerdaten
user_info_frame = ttk.Frame(page2)
user_info_frame.pack(fill="both", expand=True)

# Linker Bereich
# Erstellung des Untercontainers für die textuell einzugebenden Benutzerdaten
# Vorname, Nachname (zur persönlicheren Ansprache),
# Geburtsdatum (Das Alter kann ein relevantes Kontextobjekt
# beim besseren Verstehen mancher Diagnosen sein)
left_frame = ttk.Frame(user_info_frame)
left_frame.pack(side="left", fill="y", padx=10)

# Label und Eingabefelder erstellen
labels = ["Vorname", "Nachname", "Geburtsdatum"]
for idx, label in enumerate(labels, start=1):
    ttk.Label(left_frame, text=label).grid(row=idx, column=0, sticky="w")
    frame_entry = ttk.Entry(left_frame)
    frame_entry.grid(row=idx, column=1)
    if label == labels[2]:
        frame_entry_label = "TT.MM.JJJJ"
        frame_entry.insert(0, frame_entry_label)
        frame_entry.bind("<FocusIn>", lambda event: frame_entry.delete(0, tk.END) if frame_entry.get() == frame_entry_label else None)
        frame_entry.bind("<FocusOut>", lambda  event: frame_entry.insert(0, frame_entry_label) if frame_entry.get() == "" else frame_entry.get())

# Rechter Bereich
# Erstellung des Untercontainers für den Dokumentenupload
right_frame = ttk.Frame(user_info_frame)
right_frame.pack(side="right", fill="both", expand=True, padx=10)

# Erstelle den Container-Frame
upload_frame = ttk.Frame(right_frame)
upload_frame.grid(row=0, column=0, sticky="w")

# Füge die Elemente in den Container ein:
# Label "Anamnese" als Überschrift und
# gelabelter Button zum Dateiupload
# zur Kennzeichnung der Funktionsweise der
# Angabe der Anamnesedaten
ttk.Label(upload_frame, text="Anamnese").grid(row=0, column=0, sticky="w")
ttk.Button(upload_frame, text="Arztbrief hochladen", command=user_settings_upload_ehr).grid(row=0, column=1, padx=5)

# Canvas für die Anzeige aller hochgeladenen Dokumente
# mit dazugehöriger Scrollbar
doc_canvas = tk.Canvas(right_frame)
doc_scrollbar = ttk.Scrollbar(right_frame, orient="vertical", command=doc_canvas.yview)
doc_content = ttk.Frame(doc_canvas)

# Verbinden der Dokumentenliste und der Scrollbars
doc_content.bind("<Configure>", lambda e: doc_canvas.configure(scrollregion=doc_canvas.bbox("all")))
doc_canvas.create_window((0, 0), window=doc_content, anchor="nw")
doc_canvas.configure(yscrollcommand=doc_scrollbar.set)

# Einordnung der Elemente der Dokumentenliste in das Raster
doc_scrollbar.grid(row=1, column=1, sticky="ns")
doc_canvas.grid(row=1, column=0, sticky="nsew")

# Dummy-Daten für die Liste der angezeigten Arztbriefe
for i in range(1, 11):
    ttk.Label(doc_content, text=f"Dokument {i}", relief="solid").grid(row=i, column=0, sticky="w", pady=2)
    ttk.Button(doc_content, text="🗑", command=lambda: user_settings_delete_ehr()).grid(row=i, column=1, sticky="e")

# Start des Interfaces
root.mainloop()
