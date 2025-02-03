# Beispiel aus https://python.langchain.com/v0.1/docs/integrations/vectorstores/chroma/

from src.config import *
from src.pdf_loader import tokenize_page
from src.logger import logger



async def embed_pages_to_vector_store(extracted_pdf, file_source, conv_id, is_from_patient_history):
    # TODO/Überlegung: Spätestens beim Verbinden des GUI implementieren,
    #  dass das Embedding nicht ausgeführt wird, wenn bereits Vektoren aus
    #  einer gleichnamigen Datei (anhand der Metadaten file_source) existieren,
    #  damit keine Datei doppelt embedded wird.
    #  Annahme 1: Innerhalb der Application werden die Dateien nie umbenannt
    #  Annahme 2: Wird eine Datei aus der Benutzerseite gelöscht,
    #  werden auch die zugehörigen Vektoren gelöscht, was Konflikte
    #  beim Löschen und Wiederhochladen ausschließt
    #  Annahme 3: Die Dokumente werden beim Hochladen in die Application kopiert,
    #  damit alle Dateien über relative Ordnerpfade wie . oder .\application_data
    #  adressiert werden können (Annahme 3 kann noch variieren)


    # Wenn im Vector Store bereits Dokumente aus der Datei angegeben in file_source
    # existieren, wird nicht embedded.
    if len(query_vector_store_by_file_source(file_source=file_source)) > 0:
        logger.warning(f"Embedding nicht durchgeführt, da bereits Vektoren aus der Datei {file_source} im Vector Store existieren.")
        return



    # Für das Logging
    amount_of_embedded_sentences = 0

    # Hier werden die Seiten in den Vector Store embedded
    for page_number, page in enumerate(extracted_pdf):
        logger.info(f"Verarbeitung der Seite {page_number+1}/{len(extracted_pdf)}")
        sentences_of_page = tokenize_page(page.page_content)
        metadata = [
            {
                "conversation_id": conv_id,
                "file_source": file_source,
                "page_number": page_number+1,
                "sentence": i + 1,
                "from_patient_history": is_from_patient_history,
            } for i in range(len(sentences_of_page))
        ]
        amount_of_embedded_sentences += len(sentences_of_page)
        logger.info(f"Seite {page_number+1} embedded")
        vector_store.add_texts(texts=sentences_of_page, metadatas=metadata)

    # Die Vektoren werden automatisch auf die Festplatte geschrieben.
    # In neueren Chroma-Versionen wird die API hierfür nicht mehr explizit aufgerufen.
    logger.info(f"{amount_of_embedded_sentences} Vektoren aus Datei {file_source} im Vector Store embedded.")



async def embed_query_to_vector_store(query, conv_id):
    """
    In dieser Methode wird eine Benutzeranfrage in den Vector Store embedded.
    Hierbei ist zu beachten, dass eine Benutzeranfrage nicht aus Dateien stammt,
    und somit keine file_source hat; aber eine Benutzeranfrage ist aus einer Konversation,
    deswegen wird eine conv_id mitgegeben.
    :param query: Text der Anfrage des Benutzers
    :param conv_id: Konversations-ID, woher die Anfrage stammt
    """
    vector_store.add_texts(texts=query, metadatas=[{
        "conversation_id": conv_id,
        "file_source": "",
        "page_number": "",
        "sentence": "",
        "from_patient_history": False,
    }])
    pass

def query_vector_store(query_text, k=3):
    results = vector_store.similarity_search_with_score(query_text, k=k)
    return results

# Ausgabe aller (bis zu 999) Vektoren, die aus einer angegebenen Datei stammen.
# Die Begrenzung auf 999 erfolgt zur Zeitersparnis unter Annahme, dass ein einzelner Arztbrief
# nicht länger als 20-30 DIN-A4-Seiten ist
def query_vector_store_by_file_source(file_source):
    results = vector_store.similarity_search_with_score(file_source, k=999, filter={
        "file_source": file_source
    })
    return results

def delete_from_vector_store(file_source):
    vector_store.delete(where={"file_source": file_source})
    vector_store.persist()
    logger.info(f"Alle Vektoren, die aus der Datei aus {file_source} embedded wurden, wurden aus dem Vector Store gelöscht.")


def print_all_vectors():
    # Dies ist eine Debug-Methode zum Überprüfen,
    # ob Datenbankoperationen korrekt ausgeführt wurden.
    # WICHTIG: Dieser Code greift auf eine geschützte Variable
    # (gekennzeichnet mit einem Unterstrich davor) zu, deswegen wird dieser
    # Code nur zum Debugging benutzt.
    all_docs = vector_store._collection.get(include=["metadatas", "documents", "embeddings"])

    out = "Ausgabe aller Dokumente des Vector Store:\n"

    # Prüfe, ob der Vector Store leer ist
    if all_docs["documents"]:
        # Wenn der Vector Store nicht leer ist,
        # werden alle Vektoren mit ihren Metadaten ausgegeben.
        for i, doc in enumerate(all_docs["documents"]):
            out += f"Ausgabe aller Vektoren des Vector Stores:\nDokument {i + 1}: {doc}\nMetadata: {all_docs['metadatas'][i]}\n{'-' * 40}"
    else:
        # Ist der Vector Store leer, so wird eine entsprechende
        # Meldung ausgegeben
        out += "Der Vector Store ist leer."

    logger.debug(out)
