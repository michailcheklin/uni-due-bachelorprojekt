# Beispiel aus https://python.langchain.com/v0.1/docs/integrations/vectorstores/chroma/

from langchain_core.tools import tool

from src.logger import logger
from src.config import *


# In dieser Methode wird der Retriever mit der Rückgabe der
# relevantesten Dokumente aus dem Vector Store
# bzgl. der Suchanfrage aufgerufen.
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

    return vector_store.similarity_search(query=query, k=15)
