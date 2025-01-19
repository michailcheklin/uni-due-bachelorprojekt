# Beispiel aus https://python.langchain.com/v0.1/docs/integrations/vectorstores/chroma/
import asyncio
import time
from langchain_community.document_loaders import PyPDFLoader
from langchain_core.tools import tool
from langchain_ollama import OllamaEmbeddings
from langchain_community.vectorstores import Chroma
from langchain_core.runnables import chain
from config import print_intermediate_steps

embeddings_model = OllamaEmbeddings(model="llama3.2")
vector_store_directory = "./vector_store"
vector_store = Chroma(persist_directory=vector_store_directory, embedding_function=embeddings_model)
retriever = vector_store.as_retriever()


# In dieser Methode wird der Retriever mit der Rückgabe der
# relevantesten Dokumente aus dem Vector Store
# bzgl. der Suchanfrage aufgerufen.
@tool
def invoke_retriever(query_text):
    return vector_store.similarity_search(query=query_text, k=6)
