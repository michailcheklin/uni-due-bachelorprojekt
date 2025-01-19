# Beispiel aus https://python.langchain.com/v0.1/docs/integrations/vectorstores/chroma/
import asyncio
import os
import time

from dotenv import load_dotenv
from langchain_chroma import Chroma
from langchain_community.document_loaders import PyPDFLoader
from langchain_community.tools.tavily_search import TavilySearchResults
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_core.tools import tool
from langchain_ollama import OllamaEmbeddings
from langchain_ollama.chat_models import ChatOllama
from langgraph.checkpoint.memory import MemorySaver
from langgraph.prebuilt import create_react_agent

from config import print_intermediate_steps
from custom_exceptions import APIKeyError

embeddings_model = OllamaEmbeddings(model="llama3.2")
vector_store_directory = "./vector_store"
vector_store = Chroma(persist_directory=vector_store_directory, embedding_function=embeddings_model)
retriever = vector_store.as_retriever()

# Lade die Umgebungsvariablen aus der .env-Datei.
# Der Name der .env-Datei muss exakt .env mit durchgehender Kleinschreibung und dem Punkt am Anfang sein.
# Die .env-Datei muss sich im obersten Ordner des Projekts befinden.
# In der .env-Datei müssen die Keys für die zum Einsatz kommenden LLMs und Tools enthalten sein.
load_dotenv()

# Lade die API-Keys
tavily_api_key = os.getenv('TAVILY_API_KEY')

# Prüfe, ob die API-Keys korrekt geladen wurden.
# Falls nicht, wird eine Fehlermeldung ausgegeben und das Programm terminiert
if tavily_api_key is None:
    raise APIKeyError('TAVILY_API_KEY: Fehler beim Laden')
else:
    print("TAVILY_API_KEY: Laden erfolgreich")

# Initialisiere das LLM von Ollama
model = ChatOllama(model="llama3.2")


# In dieser Methode wird der Retriever mit der Rückgabe der
# relevantesten Dokumente aus dem Vector Store
# bzgl. der Suchanfrage aufgerufen.
@tool
def invoke_retriever(query_text):
    return vector_store.similarity_search(query=query_text, k=6)


# Initialisiere Suchtool Tavily
search = TavilySearchResults(max_results=2, tavily_api_key=tavily_api_key)
retrieve = invoke_retriever

# Stelle die Tools zusammen
tools = [search, retrieve]

# Erstelle Agenten mit Anfragenspeicher
memory = MemorySaver()
agent_executor = create_react_agent(model, tools, checkpointer=memory)







if __name__ == "__main__":
    file_path_of_test_file = "../Synthetische Arztbriefe.pdf"

    start_time = time.time()
    extracted_pdf = asyncio.run(load_pdf(file_path_of_test_file))
    end_time = time.time()
    print(f"Dauer des Ladens der PDF-Datei: {end_time - start_time} Sekunden")

    # Seiten aus der PDF-Datei für das Embedding in den Vector Store
    start_time = time.time()
    pages_to_embed = [18]
    embed_pages_to_vector_store(extracted_pdf, pages_to_embed, file_path_of_test_file)
    end_time = time.time()
    print(f"Dauer des Embeddings: {end_time - start_time} Sekunden")

    # Anfrage an den Agenten
    start_time = time.time()
    query = "Droht unmittelbare Gefahr?"
    answer = call_llm(query)
    end_time = time.time()
    print(f"Dauer der Verarbeitung durch LLM: {end_time - start_time} Sekunden")
    print(f"Benutzeranfrage: {query}")
    print(f"LLM-Antwort: {answer}")
