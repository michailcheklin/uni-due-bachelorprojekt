from src.interface_actions import *


def setup_gui():
    # Hilfsmethode, die es ermöglicht, in einem leeren Textfeld einen Platzhaltertext anzuzeigen,
    # solange das Textfeld nicht angewählt ist.
    def bind_placeholder_to_textfield(textfield, placeholder):
        textfield.insert(0, placeholder)
        textfield.bind("<FocusIn>", lambda e: textfield.delete(0, tk.END) if textfield.get() == placeholder else None)
        textfield.bind("<FocusOut>",
                       lambda e: textfield.insert(0, placeholder) if textfield.get() == "" else textfield.get())

    # Hauptfenster, Definition relevanter Parameter
    # wie der Standardschriftart und -Größe
    # und der Fenstergröße
    root = tk.Tk()
    root.title("Multi-Agent System Interface")
    root.geometry("1250x600")
    root.option_add("*Font", "Arial 12")
    root.protocol("WM_DELETE_WINDOW", lambda: cleanup_on_close(root))

    # Notebook für Seiten:
    # Ein Notebook ist in der ttk-Bibliothek
    # eine Struktur, in der mehrere Tabs oben angezeigt werden.
    notebook = ttk.Notebook(root)
    notebook.pack(fill="both", expand=True)

    # Seite 1: Chat
    page1 = ttk.Frame(notebook)
    notebook.add(page1, text="Chat")

    # Seite 2: Benutzerdaten
    page2 = ttk.Frame(notebook)
    notebook.add(page2, text="Benutzerinfo")

    # --- Layout Seite 1: Chat ---
    # Oben: Konversationen und Nachrichten
    upper_frame = ttk.Frame(page1)
    upper_frame.pack(fill="both", expand=True)

    # Liste der erstellten Konversationen

    # Umfassendes Frame der Elemente der Konversationsauswahl
    conversation_frame = ttk.Frame(upper_frame)
    conversation_frame.pack(side="left", fill="y", padx=10, pady=10)

    # Hier wird der gelabelte Button zum Erstellen von Konversationen implementiert
    ttk.Label(conversation_frame, text="Konversationen").grid(row=0, column=0, sticky="w")
    ttk.Button(conversation_frame, text="+", command=lambda: chat_add_conversation(conv_list)).grid(row=0, column=1,
                                                                                                    sticky="e")

    # Hier kommen die erstellten Konversationen hin.
    conv_list_frame = tk.Frame(conversation_frame, borderwidth=1, relief="solid")
    conv_list_frame.grid(row=1, column=0, columnspan=2, sticky="nsew")

    # Wenn es viele Konversationen gibt,
    # wird eine Scrollbar an der Liste der Konversationen angezeigt
    conv_scroll = tk.Scrollbar(conv_list_frame, orient="vertical")
    conv_scroll.pack(side="right", fill="y")

    # Die Liste der Konversationen und die Scrollbar werden
    # zu einem Element zusammengesetzt.
    conv_list = tk.Listbox(conv_list_frame, yscrollcommand=conv_scroll.set,
                           width=conversation_selection_minimal_width)
    conv_list.pack(side="left", fill="both", expand=True)
    conv_scroll.config(command=conv_list.yview)

    for filename in os.listdir(conversations_directory):
        # Nur Dateien und nicht Ordner werden berücksichtigt beim Laden der
        # Dokumentenliste aus dem Ordner, wo die Anamnesedaten gespeichert sind
        file_path = os.path.join(conversations_directory, filename)
        if os.path.isdir(file_path):
            conv_list.insert("end", filename)

    # Löschen-Button etwas abgesetzt unter der Konversationsliste,
    # damit dieser weniger wahrscheinlich versehentlich geklickt wird,
    # wenn man eigentlich zu einer Konversation gehen wollte
    # oder eine neue Konversation hinzufügen wollte.
    ttk.Label(conversation_frame, text=" ").grid(row=2, column=0, columnspan=2, sticky="w")
    ttk.Button(conversation_frame, text="Aktuell ausgewählte Konversation löschen",
               command=lambda: run_chat_delete_conversation(conv_list)).grid(row=3, column=0, columnspan=2, sticky="w")

    # Attachment-Bereich
    attachments_frame = ttk.Frame(upper_frame, borderwidth=1, relief="solid")
    attachments_frame.pack(side="right", fill="y", padx=10, pady=10)

    ttk.Label(attachments_frame, text="Anhänge").pack(anchor="w", padx=5, pady=5)

    attachments_list_frame = tk.Frame(attachments_frame)
    attachments_list_frame.pack(fill="both", expand=True)

    attachments_scroll = tk.Scrollbar(attachments_list_frame, orient="vertical")
    attachments_scroll.pack(side="right", fill="y")

    attachments_canvas = tk.Canvas(attachments_list_frame, yscrollcommand=attachments_scroll.set,
                                   width=attachment_window_minimal_width)
    attachments_scroll.config(command=attachments_canvas.yview)

    attachments_inner_frame = ttk.Frame(attachments_canvas)
    attachments_inner_frame.bind("<Configure>",
                                 lambda e: attachments_canvas.configure(scrollregion=attachments_canvas.bbox("all")))

    attachments_canvas.create_window((0, 0), window=attachments_inner_frame, anchor="nw")
    attachments_canvas.pack(side="left", fill="both", expand=True)

    # Nachrichtenbereich
    # Container für den Bereich, wo die Nachrichten angezeigt werden
    msg_frame = ttk.Frame(upper_frame)
    msg_frame.pack(side="right", fill="both", expand=True, padx=10, pady=10)

    # Instanziierung des Canvas, Scrollbar und dem Ort, wo die Nachrichteninhalte angezeigt werden
    msg_canvas = tk.Canvas(msg_frame)
    msg_scrollbar = ttk.Scrollbar(msg_frame, orient="vertical", command=msg_canvas.yview)
    msg_content = ttk.Frame(msg_canvas)

    # Verbindung des Canvas, der Scrollbar und den Nachrichteninhalten
    msg_content.bind("<Configure>", lambda e: msg_canvas.configure(scrollregion=msg_canvas.bbox("all")))
    msg_canvas.create_window((0, 0), window=msg_content, anchor="nw", width=chat_minimal_width)
    msg_canvas.configure(yscrollcommand=msg_scrollbar.set)

    # Zusammenfügung und Anordnung des Canvas, der Scrollbar und den Nachrichteninhalten in den Container
    msg_scrollbar.pack(side="right", fill="y")
    msg_canvas.pack(side="left", fill="both", expand=True)

    # Wird eine andere Konversation ausgewählt, so laden sich die Nachrichten aus der Konversationsdatei.
    # Das Event wird ignoriert, weil immer die gleiche Listbox zur Berechnung der ausgewählten Konversation
    # und immer das gleiche Chatfenster zum Anzeigen der Nachrichten verwendet wird.
    conv_list.bind("<<ListboxSelect>>",
                   lambda event: chat_load_conv_history(msg_content=msg_content, conv_list=conv_list))

    # Unten: Steuerung des Chats
    lower_frame = ttk.Frame(page1)
    column_weights = [1, 1, 6, 1, 9]
    for i, x in enumerate(column_weights):
        lower_frame.columnconfigure(i, weight=x)
    lower_frame.pack(fill="x", pady=10)

    # Button "Benutzerinfo bearbeiten" - Führt zu Seite 2: Benutzerinformationen
    ttk.Button(lower_frame, text="Benutzerinfo bearbeiten", command=lambda: notebook.select(page2)).grid(row=0,
                                                                                                         column=0,
                                                                                                         padx=5,
                                                                                                         sticky="ew")

    # Button "Arztbrief hochladen": Erlaubt ein Dokument an die Anfrage zu hängen
    ttk.Button(lower_frame, text="Arztbrief hochladen",
               command=lambda: chat_add_attachment(attachments_inner_frame)).grid(
        row=0, column=1, padx=5, sticky="ew")

    # Eingabefeld für die textuelle Frage,
    # wobei der Platzhaltertext auf die Funktion des Eingabebereichs hinweist
    question_var = tk.StringVar()
    question_entry = ttk.Entry(lower_frame, textvariable=question_var)
    question_entry.grid(row=0, column=2, columnspan=1, padx=5, sticky="ew")
    question_entry_placeholder = "Frage senden"
    bind_placeholder_to_textfield(question_entry, question_entry_placeholder)

    # Senden-Button
    ttk.Button(lower_frame, text="Senden", command=lambda: run_chat_send_prompt(
        conv_list, prompt_var=question_var,
        msg_content=msg_content, attachments_inner_frame=attachments_inner_frame)).grid(row=0, column=3, padx=5,
                                                                                        sticky="ew")

    # Leerraum rechts unten
    ttk.Label(lower_frame, text=" ").grid(row=0, column=4, columnspan=2, sticky="ew")

    # --- Layout Seite 2 ---
    # Kopfbereich
    header_frame = ttk.Frame(page2)
    header_frame.pack(fill="x", pady=10)

    # Zurück-Button, der zum Chat weiterleitet;
    # Alternative zu dem Seitenwechsel über die Notebook-Tabs
    ttk.Button(header_frame, text="Zurück zum Chat", command=lambda: notebook.select(page1)).grid(row=0, column=0,
                                                                                                  padx=5)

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

    # Anbindung der Daten zu den Textfeldern
    vorname_var = tk.StringVar()
    nachname_var = tk.StringVar()
    geburtsdatum_var = tk.StringVar()

    with open(user_info_file, "r") as json_file:
        data = json.load(json_file)

    vorname_var.set(data.get("vorname", ""))
    nachname_var.set(data.get("nachname", ""))
    geburtsdatum_var.set(data.get("geburtsdatum", ""))

    for idx, label in enumerate(labels, start=1):
        ttk.Label(left_frame, text=label).grid(row=idx, column=0, sticky="w")
        frame_entry = ttk.Entry(left_frame, textvariable=[vorname_var, nachname_var, geburtsdatum_var][idx - 1])
        frame_entry.grid(row=idx, column=1)
        if label == labels[2]:

            frame_entry_label = "TT.MM.JJJJ"
            bind_placeholder_to_textfield(frame_entry, frame_entry_label)
            if data["geburtsdatum"]:
                frame_entry.delete(0, tk.END)
                frame_entry.insert(0, data["geburtsdatum"])

    notebook.bind("<<NotebookTabChanged>>", lambda event: interface_notebook_changed(notebook=notebook,
                                                                                     string_var_data=[vorname_var,
                                                                                                      nachname_var,
                                                                                                      geburtsdatum_var]))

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
    upload_button = ttk.Button(upload_frame, text="Arztbrief hochladen")
    upload_button.grid(row=0, column=1, padx=5)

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

    ehr_widgets_dict = {}

    upload_button.config(
        command=lambda: run_user_settings_upload_ehr(docs_list=doc_content, widgets_dict=ehr_widgets_dict))

    for filename in os.listdir(uploaded_patient_history_directory):
        # Nur Dateien und nicht Ordner werden berücksichtigt beim Laden der
        # Dokumentenliste aus dem Ordner, wo die Anamnesedaten gespeichert sind
        file_path = os.path.join(uploaded_patient_history_directory, filename)
        if os.path.isfile(file_path):
            interface_append_to_ehr_list(docs_list=doc_content, widgets_dict=ehr_widgets_dict, document_to_add=filename)

    # Start des Interfaces
    root.mainloop()
