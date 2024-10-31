# Vorgegangen nach Beispiel aus https://python.langchain.com/docs/tutorials/agents/
from langchain_openai import ChatOpenAI
from langchain_community.tools.tavily_search import TavilySearchResults
from langchain_core.messages import HumanMessage
from langgraph.checkpoint.memory import MemorySaver
from langgraph.prebuilt import create_react_agent
from dotenv import load_dotenv
import os

# Lade die Umgebungsvariablen aus der .env-Datei
# Der Name der .env-Datei muss exakt .env mit durchgehender Kleinschreibung und dem Punkt am Anfang sein.
# Die .env-Datei muss sich im obersten Ordner des Projekts befinden.
# In der .env-Datei müssen die Keys für die zum Einsatz kommenden LLMs und Tools enthalten sein.
load_dotenv()

# Lade die API-Keys
tavily_api_key = os.getenv('TAVILY_API_KEY')
openai_api_key = os.getenv('OPENAI_API_KEY')

# Prüfe, ob die API-Keys korrekt geladen wurden
print("TAVILY_API_KEY:", "Fehler beim Laden" if tavily_api_key is None else "Laden erfolgreich")
print("OPENAI_API_KEY:", "Fehler beim Laden" if openai_api_key is None else "Laden erfolgreich")

# Initialisiere das LLM von ChatOpenAI
model = ChatOpenAI(model_name="gpt-3.5-turbo", openai_api_key=openai_api_key)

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
config = {"configurable": {"thread_id": "00000001"}}
for chunk in agent_executor.stream(
    {"messages": [HumanMessage(content="hi im bob! and i live in sf")]}, config
):
    print(chunk)
    print("----")

for chunk in agent_executor.stream(
    {"messages": [HumanMessage(content="whats the weather where I live?")]}, config
):
    print(chunk)
    print("----")
