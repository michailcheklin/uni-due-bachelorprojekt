# Beispiel aus https://python.langchain.com/v0.1/docs/integrations/vectorstores/chroma/

from src.config import *
from src.logger import logger
from src.pdf_loader import tokenize_page


async def embed_pages_to_vector_store(extracted_pdf, file_source, conv_id, is_from_patient_history):
    """
    In dieser Methode wird ein PDF, deren Text zuvor mit dem PDF-Loader extrahiert wurde, tokenisiert und in den Vector Store embedded.
    :param extracted_pdf: Der Text aus der mit dem PDF-Loader extrahierten PDF-Datei
    :param file_source: Angabe der Dateiquelle zum Filtern der Vektoren nach Datei und um zu prüfen, dass keine Datei doppelt embedded wird.
    :param conv_id: Die Konversations-ID wird mitgegeben, um bei der Generierung der Antwort nur in der Konversation verwendete Dokumente zu durchsuchen
    :param is_from_patient_history: Flag, ob das PDF-Dokument aus der Anamnese stammt. True, falls das Dokument aus der Anamnese ist; False, falls es aus dem Chat stammt.
    """

    # Wenn im Vector Store bereits Dokumente aus der Datei angegeben in file_source
    # existieren, wird nicht embedded.
    vector_context_to_print_into_log = 'der Anamnese' if is_from_patient_history else f'Konversation "{conv_id}"'

    logger.info(
        f"Prüfung, ob Vektoren aus der Datei '{file_source}' und {vector_context_to_print_into_log} bereits im Vector Store existieren")
    if len(query_vector_store_with_filters(file_source=file_source, conv_id=conv_id,
                                           is_from_patient_history=is_from_patient_history)) > 0:
        logger.warning(
            f"Embedding nicht durchgeführt, da bereits Vektoren aus der Datei '{file_source}' und {vector_context_to_print_into_log} im Vector Store existieren.")
        return

    # Für das Logging
    amount_of_embedded_sentences = 0

    # Hier werden die Seiten in den Vector Store embedded
    for page_number, page in enumerate(extracted_pdf):
        logger.info(f"Verarbeitung der Seite {page_number + 1}/{len(extracted_pdf)}")
        sentences_of_page = tokenize_page(page.page_content)
        metadata = [
            {
                "conversation_id": conv_id,
                "file_source": file_source,
                "page_number": page_number + 1,
                "sentence": i + 1,
                "from_patient_history": is_from_patient_history,
            } for i in range(len(sentences_of_page))
        ]
        amount_of_embedded_sentences += len(sentences_of_page)
        logger.info(f"Seite {page_number + 1} embedded")
        vector_store.add_texts(texts=sentences_of_page, metadatas=metadata)

    # Die Vektoren werden automatisch auf die Festplatte geschrieben.
    # In neueren Chroma-Versionen wird die API hierfür nicht mehr explizit aufgerufen.
    logger.info(f"{amount_of_embedded_sentences} Vektoren aus Datei '{file_source}' im Vector Store embedded.")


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
    logger.info(f"Die Anfrage '{query}' aus Konversation {conv_id} wurde in den Vector Store embedded.")


def query_vector_store_with_filters(file_source, conv_id, is_from_patient_history,
                                    query="", k=999):
    """
    Findet mit Similarity Search die k Vektoren, die die höchste Relevanz zur Anfrage haben.
    :param is_from_patient_history: Falls True, werden Vektoren aus der Anamnese gesucht.
    :param conv_id: Konversation aus der die Vektoren gesucht werden sollen.
    :param file_source: Dateiname, dessen Vektoren gesucht werden sollen.
    :param query: Text der Anfrage des Benutzers. Wenn nicht angegeben, wird nur anhand der Metadaten gesucht.
    :param k: Maximale Anzahl der zu findenden Vektoren. Wird k nicht angegeben, wird die Suche nicht beschränkt. Die Begrenzung auf 999 erfolgt aus zeitpraktischen Gründen
    :return: Liste aller Vektoren aus der Datei mit dem Dateinamen.
    """

    # Hier wird der Filter erstellt, um ihn auch in der Konsole ausgeben zu können.
    # Leere Angaben bedeuten, dass nicht nach dem entsprechenden Key gefiltert werden muss
    filtering_conditions = []
    if file_source not in ["", None]:
        filtering_conditions.append({"file_source": {"$eq": file_source}})
    if conv_id not in ["", None]:
        filtering_conditions.append({"conversation_id": {"$eq": conv_id}})
    if is_from_patient_history is not None:
        filtering_conditions.append({"from_patient_history": {"$eq": is_from_patient_history}})

    # Dieser Code vermeidet, dass das Retrieval-Tool bei der LLM einen Fehler ausgibt,
    # und die LLM dann in der finalen Antwort mit dem Fehler "It seems like there is
    # a problem with your MongoDB query ..." antwortet. Dies hängt damit zusammen, dass
    # die API für die Abfrage des Vector Store nur AND-Verknüpfungen mit 2 oder mehr
    # Operanden unterstützt. Wird nur eine Filterbedingung gegeben, z. B.
    # from_patient_history: {"$eq": True}, so wird diese nicht mit einem AND-Operator umschlossen.
    if len(filtering_conditions) > 1:
        used_filter = {"$and": filtering_conditions}
    else:
        used_filter = filtering_conditions[0]

    results = vector_store.similarity_search_with_score(query=query, k=k, filter=used_filter)

    if query == "" and k == 999:
        logger.info(f"Es erfolgte eine Filterung nach Metadaten (ohne Beachtung der Relevanz)")
    else:
        logger.info(f"Es erfolgte eine Relevanzsuche nach den {k} Vektoren mit höchster Relevanz zur Anfrage '{query}'")

    logger.info(f"Benutzter Filter beim Suchen nach Vektoren: {used_filter}")
    logger.info(f"Es wurden {len(results)} Vektoren gefunden, die dem Filter entsprachen")
    return results


async def delete_from_vector_store(file_source, conv_id, is_from_patient_history):
    # Hier wird der Filter erstellt, um ihn auch in der Konsole ausgeben zu können
    # Der Fall, dass der Löschfilter nur eine Bedingung erhält tritt nicht ein,
    # da nur diese Fälle möglich sind:
    # 1. Löschen einer Konversation - filtert iterativ nach die Vektoren jeden Anhangs,
    # der in der Konversation mit der entsprechenden Konversations-ID gesendet wurde.
    # Filterbedingungen sind der Anhang und die Konversations-ID
    # 2. Löschen eines Anamnesedokuments - filtert nach Dateinamen und nach {"from_patient_history": {"$eq": True}}
    used_filter = {
        "$and": [
            {"file_source": {"$eq": file_source}},
            {"conversation_id": {"$eq": conv_id}},
            {"from_patient_history": {"$eq": is_from_patient_history}}
        ]
    }
    logger.info(f"Benutzter Filter beim Löschen der Vektoren: {used_filter}")
    vector_store.delete(where=used_filter)
    logger.info(f"Alle Vektoren, die dem Filter entsprachen, wurden aus dem Vector Store gelöscht.")
