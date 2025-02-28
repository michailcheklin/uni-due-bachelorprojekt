import json

from src.config import *
from src.interface import setup_gui
from src.llm import setup_llm

# Erstelle die Struktur des Anwendungsspeichers,
# wenn dieser noch nicht erstellt ist
for folder in [conversations_directory, application_data_directory, vector_store_directory,
               roaming_attachments_directory, uploaded_patient_history_directory]:
    os.makedirs(folder, exist_ok=True)

# Erstelle eine leere JSON-Datei mit den Benutzerdaten-Keys
# falls noch keine JSON-Datei existiert
if not os.path.exists(user_info_file):
    with open(user_info_file, "a") as file:
        file.write(json.dumps({
            "vorname": "",
            "nachname": "",
            "geburtsdatum": ""
        }))

# Starte das LLM
setup_llm()

# Starte das GUI
setup_gui()
