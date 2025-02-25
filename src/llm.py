# Vorgegangen nach Beispiel aus https://python.langchain.com/docs/tutorials/agents/
from dotenv import load_dotenv
from langchain_community.tools.tavily_search import TavilySearchResults
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_ollama.chat_models import ChatOllama
from langgraph.checkpoint.memory import MemorySaver
from langgraph.prebuilt import create_react_agent

from src.config import *
from src.custom_exceptions import APIKeyError
from src.logger import logger
from src.retriever import invoke_retriever, structure_documents

agent_executor = None


def setup_llm():
    # Lade die Umgebungsvariablen aus der .env-Datei.
    # Der Name der .env-Datei muss exakt .env mit durchgehender Kleinschreibung und dem Punkt am Anfang sein.
    # Die .env-Datei muss sich im obersten Ordner des Projekts befinden.
    # In der .env-Datei müssen die Keys für die zum Einsatz kommenden LLMs und Tools enthalten sein.
    load_dotenv()

    # Lade die API-Keys
    keys_to_load = ['TAVILY_API_KEY']

    for key in keys_to_load:
        loaded_key = os.getenv(key)

        # Prüfe, ob die API-Keys korrekt geladen wurden.
        # Falls nicht, wird eine Fehlermeldung ausgegeben und das Programm terminiert
        if loaded_key is None:
            raise APIKeyError(f"{key}: Fehler beim Laden")
        else:
            logger.info(f"{key}: Laden erfolgreich")

    # Initialisiere das LLM von Ollama
    model = ChatOllama(model=ollama_model_version)

    # Initialisiere Suchtool Tavily
    search = TavilySearchResults(max_results=maximum_amount_of_tavily_search_results,
                                 tavily_api_key=os.getenv('TAVILY_API_KEY'))
    retrieve = invoke_retriever

    # Stelle die Tools zusammen
    tools = [search, retrieve]
    model.bind_tools(tools, tool_choice="any")

    # Erstelle Agenten mit Anfragenspeicher
    memory = MemorySaver()

    # "Veröffentliche" den Agent Executor für die call_llm-Funktion.
    # Da diese Methode schon beim Initialisieren in init.py aufgerufen wird,
    # ist der Agent Executor immer definiert
    global agent_executor
    agent_executor = create_react_agent(model, tools, checkpointer=memory)


async def call_llm(query, conv_id):
    """
    In dieser Methode werden Anfragen an den Agenten getätigt.
    Zuerst werden basierend auf die Anfrage mit dem Retriever
    die relevantesten Dokumente für die Anfrage extrahiert.
    Danach wird zusammen mit der Rolle des Systems und den extrahierten
    Dokumenten eine Anfrage an das LLM formuliert. Bei Bedarf werden
    Informationen aus dem Internet über Tavily bezogen.
    :param query: Die Anfrage, die an das LLM gesendet wird.
    :param conv_id: Die Konversations-ID, aus der das LLM aufgerufen wird.
    :return: Die Antwort des LLM.
    """

    logger.info(f"Das LLM wurde aufgerufen mit der Anfrage '{query}'")

    config = {"configurable": {"thread_id": conv_id}}

    # Rolle des Systems: Vereinfachung medizinischer Dokumente
    system_prompt = """Du bist ein Assistent zur Unterstützung des Verständnisses 
    medizinischer Dokumente. Formuliere die Antwort kurz und prägnant.

    Die Dokumente aus der Konversation sind: {context}
    
    Die relevanten Anamnesedaten sind {patient_history}"""

    # Dokumente, die extrahiert wurden, werden für das Einsetzen in den System-Prompt strukturiert.
    documents = invoke_retriever.invoke({"query": query, "conv_id": conv_id})

    relevant_patient_history_documents = [document for document in documents if
                                          document[0].metadata.get("from_patient_history")]
    structured_relevant_patient_history_documents = structure_documents(relevant_patient_history_documents)

    relevant_conversation_documents = [document for document in documents if
                                       document not in relevant_patient_history_documents]
    structured_relevant_conversation_documents = structure_documents(relevant_conversation_documents)

    # Einsetzen des Kontextes in den System-Prompt
    system_prompt_formatted = system_prompt.format(context=structured_relevant_conversation_documents,
                                                   patient_history=structured_relevant_patient_history_documents)

    # Der Message-Stream wird gesammelt, um die finale Antwort extrahieren zu können
    chunks = []
    for chunk in agent_executor.stream(
            {"messages": [SystemMessage(content=system_prompt_formatted), HumanMessage(content=query)]}, config):
        chunks.append(chunk)
        logger.info(chunk)

    # Extraktion und Rückgabe der Antwort. Die Antwort ist die letzte Agentennachricht des Message-Streams.
    last_chunk = chunks[-1]
    messages = last_chunk.get('agent', {}).get('messages', [])
    ai_message = messages[-1]
    content = ai_message.content

    logger.info(f"Die Antwort des LLM lautet: '{content}'")

    return content
