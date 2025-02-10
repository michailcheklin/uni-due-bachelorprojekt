# Beispiel aus https://python.langchain.com/v0.1/docs/integrations/vectorstores/chroma/

from langchain_core.tools import tool

from src.logger import logger
from src.config import *



# In dieser Methode wird der Retriever mit der Rückgabe der
# relevantesten Dokumente aus dem Vector Store
# bzgl. der Suchanfrage aufgerufen.
@tool
def invoke_retriever(query_text):
    logger.info(f"Der Retriever wurde mit der Anfrage {query_text} aufgerufen")
    return vector_store.similarity_search(query=query_text, k=6)
