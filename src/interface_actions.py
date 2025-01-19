
from logger import logger
from tkinter import ttk, filedialog

# Methoden pro Button/Dateiupload,
# um die einzelnen Funktionen modularer
# implementieren zu können
def chat_add_conversation():
    logger.info("Konversation hinzugefügt")


def chat_send_prompt():
    logger.info("Prompt gesendet")


def chat_attach_ehr():
    file = filedialog.askopenfilename(filetypes=[("PDF files", "*.pdf")])
    if file:
        logger.info("Arztbrief an Chatnachricht angehängt")


def user_settings_upload_ehr():
    file = filedialog.askopenfilename(filetypes=[("PDF files", "*.pdf")])
    if file:
        logger.info("Arztbrief hochgeladen über Benutzereinstellungen")


def user_settings_delete_ehr():
    logger.info("Arztbrief gelöscht")

