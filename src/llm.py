# Vorgegangen nach Beispiel aus https://python.langchain.com/docs/tutorials/agents/
import os

from dotenv import load_dotenv
from langchain_chroma import Chroma
from langchain_community.tools.tavily_search import TavilySearchResults
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_ollama import OllamaEmbeddings
from langchain_ollama.chat_models import ChatOllama
from langgraph.checkpoint.memory import MemorySaver
from langgraph.prebuilt import create_react_agent

from custom_exceptions import APIKeyError
from src.retriever import invoke_retriever
from src.logger import logger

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
    logger.info("TAVILY_API_KEY: Laden erfolgreich")

# Initialisiere das LLM von Ollama
model = ChatOllama(model="llama3.2")

# Initialisiere Suchtool Tavily
search = TavilySearchResults(max_results=2, tavily_api_key=tavily_api_key)
retrieve = invoke_retriever

# Stelle die Tools zusammen
tools = [search, retrieve]

# Erstelle Agenten mit Anfragenspeicher
memory = MemorySaver()
agent_executor = create_react_agent(model, tools, checkpointer=memory)


# In dieser Methode werden Anfragen an den Agenten getätigt.
# Zuerst werden basierend auf die Anfrage mit dem Retriever
# die relevantesten Dokumente für die Anfrage extrahiert.
#
# Danach wird zusammen mit der Rolle des Systems und den extrahierten
# Dokumenten eine Anfrage an das LLM formuliert. Bei Bedarf werden
# Informationen aus dem Internet über Tavily bezogen.
#
# Die finale Antwort wird von dieser Methode zurückgegeben.

def call_llm(query):
    logger.info(f"Das LLM wurde aufgerufen mit der Anfrage {query}")

    config = {"configurable": {"thread_id": str(1)}}

    # Rolle des Systems: Vereinfachung medizinischer Dokumente
    system_prompt = """Du bist ein Assistent zur Unterstützung des Verständnisses 
    medizinischer Dokumente. Versuche zuerst aus den gegebenen Dokumenten die Antwort
    zu formulieren. Sind nicht genug Informationen im Dokument vorhanden, benutze Tavily,
    um weitere Informationen zu suchen. Formuliere die Antwort kurz und prägnant.

    Die Dokumente sind: {context}"""

    # Dokumente, die extrahiert wurden
    documents = invoke_retriever(query)

    # Einsetzen des Kontextes in den System-Prompt
    system_prompt_formatted = system_prompt.format(context=documents)

    # Der Message-Stream wird gesammelt, um die finale Antwort extrahieren zu können
    chunks = []
    for chunk in agent_executor.stream(
            {"messages": [SystemMessage(content=system_prompt_formatted), HumanMessage(content=query)]}, config):
        chunks.append(chunk)
        logger.info(chunk)

    # Extraktion und Rückgabe der Antwort
    last_chunk = chunks[-1]
    messages = last_chunk.get('agent', {}).get('messages', [])
    ai_message = messages[-1]
    content = ai_message.content

    logger.info(f"Die Antwort des LLM lautet: {content}")
    return content
