# Beispiel aus https://python.langchain.com/v0.1/docs/integrations/vectorstores/chroma/

from langchain_core.tools import tool
from langchain_ollama import OllamaEmbeddings
from langchain_community.vectorstores import Chroma

from src.logger import logger

embeddings_model = OllamaEmbeddings(model="llama3.2")
vector_store_directory = "./vector_store"
vector_store = Chroma(persist_directory=vector_store_directory, embedding_function=embeddings_model)
retriever = vector_store.as_retriever()


# In dieser Methode wird der Retriever mit der Rückgabe der
# relevantesten Dokumente aus dem Vector Store
# bzgl. der Suchanfrage aufgerufen.
@tool
def invoke_retriever(query_text):
    logger.info("Der Retriever wurde aufgerufen")
    return vector_store.similarity_search(query=query_text, k=6)
