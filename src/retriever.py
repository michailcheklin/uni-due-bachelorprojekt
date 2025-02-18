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
    logger.info(f"Der Retriever wurde mit der Anfrage {query} aus der Konversation {conv_id} aufgerufen")

    # TODO: Implementieren, dass der Retriever die relevantesten 10 Dokumente aus der Konversation
    #  und die relevantesten 20 Dokumente aus der Anamnese findet, damit nicht ausschließlich in
    #  den Anhängen oder ausschließlich in der Anamnese gesucht wird und somit eine Quelle
    #  unabsichtlich ignoriert wird

    conversation_specific_documents = query_vector_store_with_filters(file_source="", conv_id=conv_id,
                                                                      is_from_patient_history=False,
                                                                      query=query, k=conversation_retrieval_batch_size)
    patient_history_documents = query_vector_store_with_filters(file_source="", conv_id=conv_id,
                                                                is_from_patient_history=True,
                                                                query=query, k=patient_history_retrieval_batch_size)

    retrieved_documents = conversation_specific_documents + patient_history_documents

    logger.info(f"Der Retriever lieferte {len(retrieved_documents)} Dokumente.")
    return retrieved_documents
