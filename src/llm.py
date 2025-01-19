# Vorgegangen nach Beispiel aus https://python.langchain.com/docs/tutorials/agents/
from langchain_ollama.chat_models import ChatOllama
from langchain_community.tools.tavily_search import TavilySearchResults
from langchain_core.messages import HumanMessage
from langgraph.checkpoint.memory import MemorySaver
from langgraph.prebuilt import create_react_agent
from dotenv import load_dotenv
from custom_exceptions import APIKeyError
import os
import time

# Lade die Umgebungsvariablen aus der .env-Datei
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

# Initialisiere Suchtool Tavily
search = TavilySearchResults(max_results=2, tavily_api_key=tavily_api_key)

# Stelle die Tools zusammen
tools = [search]

# Erstelle Agenten mit Anfragenspeicher
memory = MemorySaver()
agent_executor = create_react_agent(model, tools, checkpointer=memory)
