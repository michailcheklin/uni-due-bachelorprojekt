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

# Benutze den Agenten, wobei Zwischennachrichten auch ausgegeben werden
# Die thread_id identifiziert eindeutig eine Konversation.
# Wird die thread_id geändert, wird in einem neuen Chat geprompted.
# Ein HumanMessage-Objekt ist das Prompt.
# Zur Zeit ist die Anfrage noch die aus dem Beispiel
"""
config = {"configurable": {"thread_id": str(1)}}
prompts = ["hi im bob! and i live in sf. whats the weather where I live?"]

print("Prompt-Kette gestartet")
start_time = time.time()

for i, prompt in enumerate(prompts):
    print(f"Prompt {i + 1}/{len(prompts)}")
    for chunk in agent_executor.stream(
            {"messages": [HumanMessage(content=prompt)]}, config
    ):
        print(chunk)
        print("----")

end_time = time.time()
elapsed_time = end_time - start_time
print(f"Zeit für Ausführung der Prompts: {elapsed_time:.3f} Sekunden")
"""