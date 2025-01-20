
from logger import logger
from tkinter import ttk, filedialog


# Methoden pro Button/Dateiupload,
# um die einzelnen Funktionen modularer
# implementieren zu können

# TODO Implementieren, dass wenn eine Konversation hinzugefügt wird,
#  sich eine Datei in dem Konversationsspeicher anlegt mit niedrigster noch unvergebener
#  Konversations-ID im Namen. Dort werden dann die Konversationsnachrichten abgelegt.
#  Dies ist nötig, damit die Konversationen nach Beenden des Programms nicht verloren gehen
def chat_add_conversation():
    logger.info("Konversation hinzugefügt")


def chat_del_conversation():
    logger.info("Konversation gelöscht")

# TODO Implementieren, dass die Nachricht in die Konversationsdatei geschrieben wird
#  Später: Implementieren, dass auch die Quelle der angehangegen PDF (falls anwendbar)
#  mit gespeichert wird (z. B. mit [PDF angehangen] nach dem Text)
def chat_send_prompt():
    logger.info("Prompt gesendet")


def chat_attach_ehr():
    file = filedialog.askopenfilename(filetypes=[("PDF files", "*.pdf")])
    if file:
        logger.info("Arztbrief an Chatnachricht angehängt")

def chat_get_selected_conversation(conv_list):
    selected_index = conv_list.curselection()
    if selected_index:
        selected_item = conv_list.get(selected_index)
        print(f"Ausgewähltes Element: {selected_item}")
    else:
        print("Kein Element ausgewählt")




# TODO Implementieren, dass der hochgeladene Arztbrief sich in den Ordner der Application kopiert,
#  damit diese für das Anzeigen der Liste abgerufen werden können, damit man später diese löschen kann
def user_settings_upload_ehr():
    file = filedialog.askopenfilename(filetypes=[("PDF files", "*.pdf")])
    if file:
        logger.info("Arztbrief hochgeladen über Benutzereinstellungen")


def user_settings_delete_ehr():
    logger.info("Arztbrief gelöscht")

