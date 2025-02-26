from langchain_core.tools import tool

from src.config import *
from src.logger import logger
from src.vectorstore import query_vector_store_with_filters


@tool
def invoke_retriever(query, conv_id):
    """
    :param query: Die Suchanfrage, die an den Vector Store gesendet wird
    :param conv_id: Die Konversation, aus der die Anfrage stammt
    :return: Die Liste der relevantesten Dokumente
    """
    logger.info(f"Der Retriever wurde mit der Anfrage '{query}' aus der Konversation '{conv_id}' aufgerufen")

    # Zuerst werden die Vektoren mit der höchsten Relevanz bzgl. der Anfrage extrahiert
    # und für die Weiterleitung an das LLM strukturiert.
    conversation_specific_documents = query_vector_store_with_filters(file_source="", conv_id=conv_id,
                                                                      is_from_patient_history=False,
                                                                      query=query, k=conversation_retrieval_batch_size)
    structured_conversation_specific_documents = structure_documents(conversation_specific_documents)

    # Danach wird so auch mit Vektoren aus den Anamnesedaten verfahren
    patient_history_documents = query_vector_store_with_filters(file_source="", conv_id="",
                                                                is_from_patient_history=True,
                                                                query=query, k=patient_history_retrieval_batch_size)
    structured_patient_history_documents = structure_documents(patient_history_documents)

    # Die Antworten beider Vektor Store-Anfragen werden zusammengefasst
    structured_result = f"Relevante Dokumente aus der Konversation:\n{structured_conversation_specific_documents}\nRelevante Dokumente aus der Anamnese:\n{structured_patient_history_documents}"
    logger.info(
        f"Der Retriever lieferte {len(conversation_specific_documents)} Dokumente aus der Konversation '{conv_id}'"
        f"und {len(patient_history_documents)} Dokumente aus der Anamnese.")
    logger.debug(structured_result)
    return structured_result


def structure_documents(documents):
    """
    In dieser Methode werden die Inhalte der Dokumente, die aus dem Vector Store stammen,
    extrahiert und in die Form "1. (Inhalt 1)\n2. (Inhalt 2)\n3. (Inhalt 3)\n..." gebracht.
    Dies optimiert das Interface, da nur die nötigsten Daten mitgesendet werden.
    :param documents: Die Liste der Dokumente, die für die Anfrage an das LLM strukturiert werden müssen
    :return: Eine strukturierte String-Repräsentation der Dokumente
    """
    document_contents_only = [document[0].page_content for document in documents]
    return "".join([f"{i + 1}. {document_contents_only[i]}\n" for i in range(len(documents))])
