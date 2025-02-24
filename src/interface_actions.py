import asyncio
import json
import re
import shutil
import threading
import tkinter as tk
from datetime import datetime
from tkinter import ttk, filedialog

from src.config import *
from src.llm import call_llm
from src.logger import logger
from src.pdf_loader import load_pdf
from src.vectorstore import embed_pages_to_vector_store, delete_from_vector_store


# Methoden pro Button/Dateiupload, um die einzelnen Funktionen modularer implementieren zu können.
# Die GUI-Elemente werden übergeben, auch wenn sie nur einmal existieren,
# da sonst der Fehler "zirkulärer Import" auftritt.


def chat_add_conversation(conv_list):
    """
    Fügt eine neue Konversation zu der Konversationsliste hinzu
    :param conv_list: Listbox, aus der man die aktuelle Konversation auswählt
    """
    # Hier wird beim Hinzufügen der Konversation
    # im Konversationsauswahlmenü ein neuer Menüeintrag angelegt
    conv_name = f"Konversation vom {datetime.now().strftime('%d.%m.%Y %H.%M.%S')}"
    conv_list.insert("end", conv_name)
    logger.info(f"Eintrag der Konversation '{conv_name}' im Interface hinzugefügt")

    # Hier wird die Konversationsdatei vorbereitet, um die Chatnachrichten
    # über Neustarts hinweg speichern zu können.
    current_conv_folder = conversations_directory + "/" + conv_name
    conv_file_path = current_conv_folder + "/chat.txt"
    os.makedirs(os.path.dirname(conv_file_path), exist_ok=True)
    with open(conv_file_path, "w") as conv_file:
        conv_file.write("")
        logger.info(f"Konversationsdatei '{conv_name}' in den Anwendungsdaten wurde angelegt")

    # Hier wird der Anhangsordner erstellt
    attachment_folder_path = current_conv_folder + "/attachments"
    os.makedirs(attachment_folder_path, exist_ok=True)


async def chat_delete_conversation(conv_list):
    """
    Entfernt eine Konversation aus dem Chat zusätzlich zu den mit der Konversation assoziierten Vektoren
    :param conv_list: Listbox, aus der man die aktuelle Konversation auswählt
    """
    selected_conversation = chat_get_selected_conversation(conv_list)

    for index in range(conv_list.size()):
        if conv_list.get(index) == selected_conversation:
            # Löscht das Element mit dem gefundenen Index aus dem
            # Konversationsauswahlmenü
            conv_list.delete(index)
            logger.info(f"Konversation '{selected_conversation}' aus dem Menü entfernt.")

            # Löscht alle Vektoren aus dem Vector Store, die aus der zu löschenden Konversation stammen.
            # Dies geschieht vor der Entfernung der Konversationsdateien, da die Dateinamen der
            # gespeicherten Anhänge benötigt werden, um die zu löschenden Vektoren identifizieren zu können.
            current_conversation_directory = conversations_directory + "/" + selected_conversation
            attachment_directory_path = current_conversation_directory + "/attachments"

            for attachment in os.listdir(attachment_directory_path):
                if attachment.endswith(".pdf"):
                    await delete_from_vector_store(file_source=attachment, conv_id=selected_conversation,
                                                   is_from_patient_history=False)

            logger.info(
                f"Alle Vektoren des Konversation '{selected_conversation}' wurden aus dem Vector Store gelöscht")

            # Löscht den Konversationsordner aus dem Anwendungsspeicher
            try:
                shutil.rmtree(current_conversation_directory)
                logger.info(
                    f"Konversationsordner '{current_conversation_directory}' aus dem Anwendungsspeicher entfernt.")
            except FileNotFoundError:
                logger.error(
                    f"Konversationsordner '{current_conversation_directory}' im Anwendungsspeicher nicht gefunden.")
        else:
            logger.error("Keine Konversation ausgewählt")


def run_chat_delete_conversation(conv_list):
    """
    Diese Methode ist eine Brücke zwischen der command-Konfiguration von TKInter-Elementen
    und der asynchronen Methode chat_delete_conversation.
    Der Ansatz ist nötig, weil TKInter kein await in der command-Konfigurationen unterstützt.
    """

    # Event-Loop definieren
    def run_async_loop():
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        loop.run_until_complete(chat_delete_conversation(conv_list))

    # Hintergrund-Thread starten, um den Event-Loop auszuführen
    threading.Thread(target=run_async_loop, daemon=True).start()


def chat_load_conv_history(msg_content, conv_list):
    """
    Lädt den Chatverlauf einer Konversation aus der internen
     Repräsentation der Konversationsdatei in den Chat
    :param msg_content: Bereich, in dem die Chatnachrichten erscheinen
    :param conv_list: Listbox, aus der man die aktuelle Konversation auswählt
    """
    # Berechne, welche Konversation ausgewählt wurde
    selected_indices = conv_list.curselection()

    # Entlade die vorher angezeigte Konversation aus dem Fenster
    for message in msg_content.winfo_children():
        message.destroy()

    if selected_indices:
        selected_text = conv_list.get(selected_indices[0])
        logger.debug(f"Konversation '{selected_text}' ausgewählt")

        # Lade den Konversationsverlauf aus der Konversationsdatei
        file_path = conversations_directory + "/" + selected_text + "/chat.txt"
        with open(file_path, "r") as conv_file:
            # Eine Chatnachricht, die in der Konversationsdatei gespeichert ist, kann mit dem
            # langen Benutzer- und Agentpräfix (mit Padding, damit es weniger wahrscheinlich ist, dass
            # die LLM-Antwort zufällig das Trennwort enthält).
            regex_separation_pattern = fr"({conversation_file_prefix_padding}(?:{user_prefix}|{agent_prefix}){conversation_file_prefix_padding}\n(?:.*?))(?=\n{conversation_file_prefix_padding}|$)"

            # Die Inhalte werden zusammengeführt und an den langen Präfixen aufgeteilt.
            # So bleiben Zeilenumbrüche erhalten und die LLM-Antworten werden beim Rendern
            # im Chat nach dem 1. Zeilenumbruch nicht abrupt stoppen
            file_contents = "".join(conv_file.readlines())
            found_messages = re.findall(regex_separation_pattern, file_contents, re.DOTALL)

            if len(found_messages) == 0:
                tk.Label(msg_content,
                         text="Es wurde noch keine Frage gestellt. Tippen Sie eine Nachricht ein und drücken Sie auf Senden, um eine Frage zu senden",
                         anchor="w", relief="solid",
                         wraplength=chat_wraplength).grid(
                    row=0, column=0, columnspan=3, sticky="w",
                    pady=(chat_upper_vpadding, chat_lower_vpadding))

            amount_of_valid_message_lines = 0
            for message in found_messages:
                # Agentennachricht erkannt
                if message.startswith(long_agent_prefix):
                    # Agentennachricht (linksbündig, großer Leerraum rechts)
                    tk.Label(msg_content, text=message.removeprefix(f"{long_agent_prefix}\n"), anchor="w",
                             relief="solid",
                             wraplength=chat_wraplength, width=chat_message_minimal_width).grid(
                        row=amount_of_valid_message_lines, column=0, columnspan=3, sticky="w",
                        pady=(chat_upper_vpadding, chat_lower_vpadding))  # Großes Padding oben

                    # Leerraum für die User-Seite
                    tk.Label(msg_content, text=" ", anchor="e", width=chat_message_minimal_width).grid(
                        row=amount_of_valid_message_lines, column=4, columnspan=3,
                        pady=(chat_upper_vpadding, chat_lower_vpadding))  # Gleicher Platzbedarf
                    amount_of_valid_message_lines += 1
                # Usernachricht erkannt
                elif message.startswith(long_user_prefix):
                    tk.Label(msg_content, text=message.removeprefix(f"{long_user_prefix}\n"), anchor="e",
                             relief="solid",
                             wraplength=chat_wraplength, width=chat_message_minimal_width).grid(
                        row=amount_of_valid_message_lines, column=4, columnspan=3, sticky="e",
                        pady=(chat_upper_vpadding, chat_lower_vpadding))  # Großes Padding unten

                    # Leerraum für die Agentenseite
                    tk.Label(msg_content, text=" ", anchor="w", width=chat_message_minimal_width).grid(
                        row=amount_of_valid_message_lines, column=0, columnspan=3,
                        pady=(chat_upper_vpadding, chat_lower_vpadding))  # Gleicher Platzbedarf
                    amount_of_valid_message_lines += 1
                else:
                    logger.warn(f"Ungültige Zeile in Konversationsdatei '{file_path}' erkannt")
            logger.info(f"{amount_of_valid_message_lines} gültige Chatnachrichten geladen")


async def chat_send_prompt(conv_list, prompt_var, msg_content, attachments_inner_frame):
    """

    :param attachments_inner_frame: Der Frame, der im Interface beim Absenden der Anhänge geleert wird
    :param conv_list: Listbox, aus der man die aktuelle Konversation auswählt
    :param prompt_var: Referenz zum Inhalt der eingegebenen Frage
    :param msg_content: Bereich, in dem die Chatnachrichten erscheinen
    """

    prompt = prompt_var.get()
    logger.info(f"Eingabe des Prompts durch den Benutzer: '{prompt}'")

    current_conversation = chat_get_selected_conversation(conv_list)
    conv_file_folder = conversations_directory + "/" + current_conversation
    conv_file_path = conv_file_folder + "/chat.txt"

    # Lade die Benutzereingabe in den Chatverlauf
    with open(conv_file_path, "a") as conv_file:
        conv_file.write(f"{long_user_prefix}\n{prompt}\n")
    chat_load_conv_history(msg_content=msg_content, conv_list=conv_list)
    logger.info(f"Prompt in Chat-Interface geladen")

    # Leere das Eingabefeld
    prompt_var.set("")
    logger.info("Prompt gesendet")

    # Leere das Anhangsfenster
    for widget in attachments_inner_frame.winfo_children():
        widget.destroy()
    logger.info(f"Anhangsfenster geleert")

    # Verschiebe die Anhänge aus dem Anhangsordner in den Ordner der Konversation
    for file in os.listdir(roaming_attachments_directory):
        new_folder_path = conv_file_folder + "/attachments"
        new_file_path = new_folder_path + "/" + file
        os.makedirs(new_folder_path, exist_ok=True)
        shutil.move(roaming_attachments_directory + "/" + file, new_file_path)
        logger.info(f"Anhang '{file}' wurde in Konversation '{current_conversation}' übernommen")

        extracted_pdf = await load_pdf(file_path=new_file_path)
        await embed_pages_to_vector_store(extracted_pdf=extracted_pdf, conv_id=current_conversation,
                                          file_source=file, is_from_patient_history=False)
        logger.info(f"Anhang '{file}' wurde in Konversation '{current_conversation}' in den Vector Store embedded")

    # Warten auf LLM-Antwort:
    llm_answer = await call_llm(query=prompt, conv_id=current_conversation)
    logger.info(f"Das LLM hat geantwortet: '{llm_answer}'")

    # Hat die LLM des Agenten geantwortet, lade diese ins Fenster
    with open(conv_file_path, "a") as conv_file:
        conv_file.write(f"{long_agent_prefix}\n{llm_answer}\n")
    chat_load_conv_history(msg_content=msg_content, conv_list=conv_list)
    logger.info(f"LLM-Antwort wurde in den Chat geladen")


def run_chat_send_prompt(conv_list, prompt_var, msg_content, attachments_inner_frame):
    """
    Diese Methode ist eine Brücke zwischen der command-Konfiguration von TKInter-Elementen
    und der asynchronen Methode chat_send_prompt.
    Der Ansatz ist nötig, weil TKInter kein await in der command-Konfigurationen unterstützt.
    """

    # Event-Loop definieren
    def run_async_loop():
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        loop.run_until_complete(chat_send_prompt(conv_list=conv_list, prompt_var=prompt_var, msg_content=msg_content,
                                                 attachments_inner_frame=attachments_inner_frame))

    # Hintergrund-Thread starten, um den Event-Loop auszuführen
    threading.Thread(target=run_async_loop, daemon=True).start()


def chat_add_attachment(attachments_inner_frame):
    """
    Wird ausgeführt, wenn ein Anhang hochgeladen wird
    :param attachments_inner_frame: Bereich, in dem die Anhänge angezeigt werden und gelöscht werden können
    """
    file = filedialog.askopenfilename(filetypes=[("PDF files", "*.pdf")])
    if file:
        os.makedirs(roaming_attachments_directory, exist_ok=True)
        shutil.copy(file, roaming_attachments_directory)

        # Extrahiere den Dateinamen
        file_name = os.path.basename(file)
        logger.info(f"Arztbrief '{file_name}' an Chatnachricht angehängt")

        # Erstelle einen neuen Anhang-Frame mit Name und Löschen-Button
        frame = ttk.Frame(attachments_inner_frame)
        frame.pack(fill="x", pady=2, padx=5)

        lbl = ttk.Label(frame, text=file_name)
        lbl.pack(side="left", fill="x", expand=True)

        btn = ttk.Button(frame, text="Löschen",
                         command=lambda f=frame: chat_remove_attachment(attachments_inner_frame, f, file_name))
        btn.pack(side="right", padx=5)

        logger.info(f"Anhang '{file_name}' wurde im UI hinzugefügt.")


def chat_remove_attachment(attachments_inner_frame, item_frame, attachment_to_delete):
    """
    Wird ausgeführt, wenn ein Anhang gelöscht wird
    :param attachments_inner_frame: Bereich, in dem die Anhänge angezeigt werden und gelöscht werden können
    :param item_frame: Bereich, in dem der zu entfernende Anhang im GUI angezeigt wurde
    :param attachment_to_delete: Name des zu löschenden Anhangs
    """

    # Löscht den Anhang aus dem Anwendungsspeicher
    os.remove(roaming_attachments_directory + "/" + attachment_to_delete)

    # Löscht den Anhang aus dem GUI und lädt das GUI neu,
    # damit keine Lücken in der Darstellung der Liste entstehen
    item_frame.destroy()
    attachments_inner_frame.update_idletasks()
    logger.info(f"Der Anhang '{attachment_to_delete}' wurde aus dem UI entfernt.")


def chat_get_selected_conversation(conv_list):
    """
    Diese Methode fragt ab, welche Konversation aktuell ausgewählt ist
    :param conv_list: Listbox, aus der man die aktuelle Konversation auswählt
    :return: der Name der gewählten Konversation
    """
    selected_index = conv_list.curselection()
    if selected_index:
        selected_item = conv_list.get(selected_index)
        logger.info(
            f"Abfrage der aktuell ausgewählten Konversation: Aktuell ausgewählte Konversation: '{selected_item}'")
        return selected_item
    else:
        logger.info("Kein Element ausgewählt")


def interface_append_to_ehr_list(docs_list, widgets_dict, document_to_add):
    """
    Wird aufgerufen, wenn ein Arztbrief über das Anamnesefenster hochgeladen wird. Dies ist die Methode
    für das Frontend. Die Trennung ist notwendig, um dem Löschbutton eine separate Funktion zuweisen zu können.
    :param docs_list: Liste der Arztbriefe
    :param widgets_dict: Speicher der Labels und Buttons
    :param document_to_add: Name des hochzuladenden Dokuments
    """
    amount_of_already_present_widgets = len(widgets_dict)

    # Erstellt einen Eintrag in der Liste der Arztbriefe im GUI
    label = ttk.Label(docs_list, text=document_to_add, relief="solid")
    label.grid(row=amount_of_already_present_widgets, column=0, sticky="w", pady=2)
    button = ttk.Button(docs_list, text="🗑", command=lambda: run_user_settings_delete_ehr(
        document_to_delete=document_to_add,
        widgets_dict=widgets_dict))
    button.grid(row=amount_of_already_present_widgets, column=1, sticky="e")

    widgets_dict[document_to_add] = {'label': label, 'button': button}
    logger.info(f"Arztbrief '{document_to_add}' wurde ins UI der Benutzerseite übernommen")


old_tab_index = None


def interface_notebook_changed(notebook, string_var_data):
    """
    Jeder Wechsel des Notebook-Tabs wird geloggt und wenn die Benutzerseite verlassen wurde,
    dann werden die Benutzerdaten gespeichert
    :param notebook: Informationen zu den Tabs des GUI
    :param string_var_data: Referenzvariablen zu den Benutzerdaten
    """
    # In dieser Methode wird jeder Wechsel des Notebook-Tabs abgefangen.
    # Um den früheren Tab-Index zu speichern, muss dieser global zugreifbar sein.
    # Die Notebook-Tabs sind so nummeriert:
    # 0: Chat
    # 1: Benutzerseite
    global old_tab_index
    current_tab = notebook.index("current")

    # Die Variable old_tab_index ist dann None, wenn das Interface gerade geladen wurde.
    if old_tab_index is not None:
        old_tab = old_tab_index
        logger.info(f"Notebook-Tab gewechselt: {old_tab} nach {current_tab}")

    # Wurde aus der Benutzerseite in den Chat gewechselt, werden die Benutzereinstellungen
    # in die JSON-Datei gespeichert
    if (old_tab_index, current_tab) == (1, 0):
        save_user_settings(string_var_data=string_var_data)

    old_tab_index = current_tab


def save_user_settings(string_var_data):
    """
    Speichert die Benutzerdaten in die JSON-Datei ab
    :param string_var_data: Referenzvariablen zu den Benutzerdaten
    """
    # Extrahiere die in der Benutzerseite eingegebenen Benutzerdaten in dieser Reihenfolge:
    # Vorname, Nachname, Geburtsdatum
    [vorname, nachname, geburtsdatum] = [x.get() for x in string_var_data]

    # Wird ein Feld leer gelassen, wird eine entsprechende Nachricht in die Konsole geschrieben.
    # Ist das Geburtsdatum der Standardtext TT.MM.JJJJ, dann wird daraus interpretiert,
    # dass kein Geburtsdatum eingegeben wurde. Für die JSON-Datei wird ein leerer String notiert
    if vorname == "":
        logger.info("Kein Vorname eingegeben")
    if nachname == "":
        logger.info("Kein Nachname eingegeben")
    if geburtsdatum == "TT.MM.JJJJ":
        logger.info("Kein Geburtsdatum eingegeben")
        geburtsdatum = ""
    else:
        # Wenn ein Geburtsdatum eingegeben wurde, wird es auf die Gültigkeit überprüft.
        # Ein ungültiges Geburtsdatum wird ignoriert beim Erstellen der JSON-Datei.
        try:
            datetime.strptime(geburtsdatum, "%d.%m.%Y")
        except ValueError:
            logger.error("Ungültiges Geburtsdatum eingegeben")
            geburtsdatum = ""

    logger.info("Benutzerseite wurde verlassen")

    # Hier wird die JSON-Datei nach Prüfung der Eingaben beschrieben.
    data_for_json = {
        "vorname": vorname,
        "nachname": nachname,
        "geburtsdatum": geburtsdatum
    }

    with open(user_info_file, "w") as json_file:
        json.dump(data_for_json, json_file, indent=4)

    logger.info(f"Folgende Benutzerdaten wurden gespeichert {data_for_json}")


async def user_settings_upload_ehr(docs_list, widgets_dict):
    """
    Hier wird
    :param docs_list: Liste der Arztbriefe
    :param widgets_dict: Speicher der Labels und Buttons
    """
    file_path = filedialog.askopenfilename(filetypes=[("PDF files", "*.pdf")])
    if file_path:

        # Hier wird das Hochladen der PDF-Datei in der Liste der
        # Arztbriefe vermerkt.
        file_name_after_last_slash = file_path.split("/")[-1]
        interface_append_to_ehr_list(docs_list=docs_list, widgets_dict=widgets_dict,
                                     document_to_add=file_name_after_last_slash)
        logger.info(f"Arztbrief '{file_path}' hochgeladen über Benutzereinstellungen")

        # Hier wird die hochgeladene PDF-Datei in den Speicher der Anwendung kopiert,
        # um nach dem Programmneustart alle jemals hochgeladenen Arztbriefe anzeigen
        # zu können
        os.makedirs(uploaded_patient_history_directory, exist_ok=True)
        file_name = os.path.basename(file_path)
        destination_path = os.path.join(uploaded_patient_history_directory, file_name)
        shutil.copy(file_path, destination_path)

        logger.info(f"Arztbrief '{file_path}' wurde in den Anwendungsspeicher kopiert")

        extracted_pdf = await load_pdf(file_path=file_path)
        await embed_pages_to_vector_store(extracted_pdf=extracted_pdf, conv_id="",
                                          file_source=file_name_after_last_slash, is_from_patient_history=True)
        logger.info("Embedding wurde abgeschlossen")
    else:
        logger.info(f"Hochladen des Arztbriefes abgebrochen")


def run_user_settings_upload_ehr(docs_list, widgets_dict):
    """
    Diese Methode ist eine Brücke zwischen der command-Konfiguration von TKInter-Elementen
    und der asynchronen Methode user_settings_upload_ehr.
    Der Ansatz ist nötig, weil TKInter kein await in der command-Konfigurationen unterstützt.
    """

    # Event-Loop definieren
    def run_async_loop():
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        loop.run_until_complete(user_settings_upload_ehr(docs_list=docs_list, widgets_dict=widgets_dict))

    # Hintergrund-Thread starten, um den Event-Loop auszuführen
    threading.Thread(target=run_async_loop, daemon=True).start()


async def user_settings_delete_ehr(document_to_delete, widgets_dict):
    """
    Dies ist die Methode, die ausgeführt wird, wenn in der Liste der hochgeladenen Arztbriefe der zum Dokument
    gehörende Lösch-Button angeklickt wird.
    :param widgets_dict: Speicher der Labels und Buttons.
    :param document_to_delete: Der Name des zu löschenden Dokuments.
    """
    if document_to_delete in widgets_dict:

        # Hier wird Eintrag des zu löschenden Arztbriefs aus dem Interface gelöscht
        widgets_dict[document_to_delete]['label'].destroy()
        widgets_dict[document_to_delete]['button'].destroy()
        del widgets_dict[document_to_delete]
        logger.info(f"Arztbrief '{document_to_delete}' wurde aus dem Interface entfernt.")

        # Hier wird der zu löschende Arztbrief aus dem Anwendungsspeicher gelöscht
        try:
            os.remove(path=uploaded_patient_history_directory + "/" + document_to_delete)
            logger.info(f"Arztbrief '{document_to_delete}' wurde aus dem Anwendungsspeicher entfernt")
        except FileNotFoundError:
            logger.error(f"Zu löschender Arztbrief in existiert nicht")

        await delete_from_vector_store(file_source=document_to_delete, conv_id="", is_from_patient_history=True)
        logger.info(f"Alle Vektoren des Arztbriefs '{document_to_delete}' wurden aus dem Vector Store entfernt.")
    else:
        logger.error(f"Arztbrief '{document_to_delete}' wurde nicht gefunden.")


def run_user_settings_delete_ehr(document_to_delete, widgets_dict):
    """
        Diese Methode ist eine Brücke zwischen der command-Konfiguration von TKInter-Elementen
        und der asynchronen Methode user_settings_delete_ehr.
        Der Ansatz ist nötig, weil TKInter kein await in der command-Konfigurationen unterstützt.
        """
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    loop.run_until_complete(user_settings_delete_ehr(document_to_delete=document_to_delete, widgets_dict=widgets_dict))


def cleanup_on_close(root):
    """
    Führt Clean-Up-Code aus, bevor das Fenster geschlossen wird
    :param root Referenz des Anwendungsfensters, um dieses am Ende der Clean-Up-Operationen zu schließen
    """

    # Löscht vergessene, nicht abgesendete Anhänge aus dem roaming_attachments_folder
    # in denen die Anhänge vor dem Absenden zwischengespeichert werden
    for filename in os.listdir(roaming_attachments_directory):
        file_path = os.path.join(roaming_attachments_directory, filename)
        os.remove(file_path)
    logger.info(f"Vergessene, nicht abgesendete Anhänge beim Beenden des Programms entfernt")

    root.destroy()
