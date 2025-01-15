# Beispiel aus https://python.langchain.com/v0.1/docs/integrations/vectorstores/chroma/
import asyncio
from langchain_community.document_loaders import PyPDFLoader
from langchain_ollama import OllamaEmbeddings
from langchain_chroma import Chroma
from langchain_core.runnables import chain
from config import print_intermediate_steps
from langchain_ollama.chat_models import ChatOllama
from langchain_community.tools.tavily_search import TavilySearchResults
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_core.tools import tool
from langgraph.checkpoint.memory import MemorySaver
from langgraph.prebuilt import create_react_agent
from dotenv import load_dotenv
from custom_exceptions import APIKeyError
import os
import time

embeddings_model = OllamaEmbeddings(model="llama3.2")
vector_store_directory = "./vector_store"
vector_store = Chroma(persist_directory=vector_store_directory, embedding_function=embeddings_model)
retriever = vector_store.as_retriever()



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


# In dieser Methode wird der Retriever mit der Rückgabe der
# Similarity Scores aufgerufen.
#
# Der @chain-Decorator wandelt die Methode in ein Runnable um,
# da das Langchain-Retrieval-Interface erfordert, dass die Methode Runnable ist.
# Ein Runnable in LangChain ist eine abstrakte Basisklasse,
# die für alle direkt ausführbaren Operationen verwendet wird.
# Dies ermöglicht eine einheitliche Schnittstelle und erleichtert das Verketten
# von Funktionen innerhalb eines LangChain-Workflows.
#
# Gleichzeitig besteht das Ziel, die Applikation für die Verständlichkeit
# des Codes angemessen zu strukturieren. Darunter fällt auch das Ziel,
# Komponentenaufrufe so einfach wie möglich zu machen.
# Dies wird dadurch erreicht, dass das Retrieval geschieht,
# indem in der Methode ein Runnable definiert wird, welches sofort aufgerufen wird.
# So kann das Retrieval dennoch von außen als regulärer Funktionsaufruf invoke_retriever(...)
# aufgerufen werden anstelle des Einsatzes von invoke_retriever.invoke(...).
# Durch diese Arbeitsweise wird zusätzlich das Debugging vereinfacht

@tool
def invoke_retriever(query_text):
    # Der Chain-Decorator wird hier verwendet,
    # da ich für Erprobungszwecke auch die Similarity-Scores mit ausgeben möchte.
    # Normalerweise gibt der Retriever nur die Dokumente aus, s.
    # https://python.langchain.com/docs/how_to/vectorstore_retriever/

    '''
    :param query_text: Anfragetext für das Retrieval
    :param k: Anzahl der maximal zu findenden Suchergebnisse.
    :return: Relevante Dokumente
    '''

    return vector_store.similarity_search(query=query_text, k=6)


# Initialisiere Suchtool Tavily
search = TavilySearchResults(max_results=2, tavily_api_key=tavily_api_key)
retrieve = invoke_retriever

# Stelle die Tools zusammen
tools = [search, retrieve]

# Erstelle Agenten mit Anfragenspeicher
memory = MemorySaver()
agent_executor = create_react_agent(model, tools, checkpointer=memory)


async def load_pdf(file_path):
    # Zuerst wird das PDF-Dokument geladen.
    loader = PyPDFLoader(file_path)

    # Dann werden die Metadaten und der Inhalt jeder Seite
    # extrahiert und auf der Konsole ausgegeben zur Demonstration,
    # dass wir die Strings aus dem PDF erfolgreich extrahiert haben.
    pages = []
    page_number = 1
    async for page in loader.alazy_load():
        pages.append(page)
        if print_intermediate_steps:
            print(f"Seite {page_number + 1} geladen")
            print(f"{pages[page_number - 1].metadata}")
            print(f"{pages[page_number - 1].page_content}")
            print("")
        page_number += 1

    return pages


# Diese Methode nimmt einen langen String an gibt einen String-Array bestehend aus
# den Sätzen des Strings zurück.
# Beispiel (Quelle: https://en.wikipedia.org/wiki/Vector_space)
# Anmerkung: Echte Absatzgrenzen markiert mit \n\n, weil
# Zeilenumbrüche in den Kommentaren für bessere Übersichtlichkeit
# eingefügt wurden):
# "
#   In mathematics and physics, a vector space (also called a linear space)
#   is a set whose elements, often called vectors, can be added together and
#   multiplied ("scaled") by numbers called scalars. The operations of vector
#   addition and scalar multiplication must satisfy certain requirements, called
#   vector axioms. Real vector spaces and complex vector spaces are kinds of vector
#   spaces based on different kinds of scalars: real numbers and complex numbers.
#   Scalars can also be, more generally, elements of any field.
#   \n\n
#   Vector spaces generalize Euclidean vectors, which allow modeling of
#   physical quantities (such as forces and velocity) that have not only a
#   magnitude, but also a direction. The concept of vector spaces is fundamental
#   for linear algebra, together with the concept of matrices, which allows
#   computing in vector spaces. This provides a concise and synthetic way for
#   manipulating and studying systems of linear equations.
# "
# wird zu
# [
#   'In mathematics and physics, a vector space (also called a linear space) is a set whose elements, often called vectors, can be added together and multiplied ("scaled") by numbers called scalars',
#   'The operations of vector addition and scalar multiplication must satisfy certain requirements, called vector axioms',
#   'Real vector spaces and complex vector spaces are kinds of vector spaces based on different kinds of scalars: real numbers and complex numbers',
#   'Scalars can also be, more generally, elements of any field',
#   'Vector spaces generalize Euclidean vectors, which allow modeling of physical quantities (such as forces and velocity) that have not only a magnitude, but also a direction',
#   'The concept of vector spaces is fundamental for linear algebra, together with the concept of matrices, which allows computing in vector spaces',
#   'This provides a concise and synthetic way for manipulating and studying systems of linear equations'
# ]
def tokenize_page(page):
    # Unter der besprochenen Annahme, dass die im Bachelorprojekt
    # verwendeten PDFs aus Word exportiert sind, gelten 2 Zeilenumbrüche
    # als Absatzgrenze, da in solchen PDFs das Zeilenende, aber nicht Absatzende
    # bereits 1 Zeilenumbruch ist.
    paragraphs = page.split("\n" * 2)

    # Innerhalb der Absätze werden die Sätze nach Satzpunkten (.) getrennt.
    # Die einzelnen Sätze werden von Whitespaces an den Rändern bereinigt und
    # so leer gewordene Strings (wenn versehentlich 2 Punkte nacheinander stehen)
    # verworfen
    sentences = [sentence.strip() for paragraph in paragraphs for sentence in paragraph.split('.') if sentence]
    if print_intermediate_steps:
        print(sentences)
    return sentences


def embed_pages_to_vector_store(extracted_pdf, pages_to_embed, file_source):
    # TODO/Überlegung: Spätestens beim Verbinden des GUI implementieren,
    #  dass das Embedding nicht ausgeführt wird, wenn bereits Vektoren aus
    #  einer gleichnamigen Datei (anhand der Metadaten file_source) existieren,
    #  damit keine Datei doppelt embedded wird.
    #  Annahme 1: Innerhalb der Application werden die Dateien nie umbenannt
    #  Annahme 2: Wird eine Datei aus der Benutzerseite gelöscht,
    #  werden auch die zugehörigen Vektoren gelöscht, was Konflikte
    #  beim Löschen und Wiederhochladen ausschließt
    #  Annahme 3: Die Dokumente werden beim Hochladen in die Application kopiert,
    #  damit alle Dateien über relative Ordnerpfade wie . oder .\application_data
    #  adressiert werden können (Annahme 3 kann noch variieren)

    # Hier werden die Seiten in den Vector Store embedded
    for page in pages_to_embed:
        page_content = extracted_pdf[page - 1].page_content
        sentences_of_page = tokenize_page(page_content)

        metadata = [
            {
                "file_source": file_source,
                "page_number": page,
                "sentence": i + 1
            } for i in range(len(sentences_of_page))
        ]

        vector_store.add_texts(texts=sentences_of_page, metadatas=metadata)

    # Die Vektoren werden auf die Festplatte geschrieben.
    # vector_store.persist()


def delete_from_vector_store(file_source):
    vector_store.delete(where={"file_source": file_source})
    vector_store.persist()
    print(f"Alle Vektoren, die aus der Datei aus {file_source} embedded wurden, wurden aus dem Vector Store gelöscht.")


def print_all_vectors():
    # Dies ist eine Debug-Methode zum Überprüfen,
    # ob Datenbankoperationen korrekt ausgeführt wurden.
    # WICHTIG: Dieser Code greift auf eine geschützte Variable
    # (gekennzeichnet mit einem Unterstrich davor) zu, deswegen wird dieser
    # Code nur zum Debugging benutzt.
    all_docs = vector_store._collection.get(include=["metadatas", "documents", "embeddings"])

    # Prüfe, ob der Vector Store leer ist
    if all_docs["documents"]:
        # Wenn der Vector Store nicht leer ist,
        # werden alle Vektoren mit ihren Metadaten ausgegeben.
        for i, doc in enumerate(all_docs["documents"]):
            print(f"Dokument {i + 1}: {doc}")
            print(f"  Metadata: {all_docs['metadatas'][i]}")
            print("-" * 40)
    else:
        # Ist der Vector Store leer, so wird eine entsprechende
        # Meldung ausgegeben
        print("Der Vector Store ist leer.")


def call_llm(query):
    config = {"configurable": {"thread_id": str(1)}}

    system_prompt = """Du bist ein Assistent zur Unterstützung des Verständnisses 
    medizinischer Dokumente. Versuche zuerst aus den gegebenen Dokumenten die Antwort
    zu formulieren. Sind nicht genug Informationen im Dokument vorhanden, benutze Tavily,
    um weitere Informationen zu suchen. Formuliere die Antwort kurz und prägnant.

    Die Dokumente sind: {context}"""

    documents = invoke_retriever(query)

    system_prompt_formatted = system_prompt.format(context=documents)

    chunks = []

    for chunk in agent_executor.stream(
            {"messages": [SystemMessage(content=system_prompt_formatted), HumanMessage(content=query)]}, config):
        chunks.append(chunk)
        print(chunk)
        print("----")


    last_chunk = chunks[-1]
    messages = last_chunk.get('agent', {}).get('messages', [])
    ai_message = messages[-1]
    content = ai_message.content
    return content




if __name__ == "__main__":
    file_path_of_test_file = ".\\Synthetische Arztbriefe.pdf"

    start_time = time.time()
    extracted_pdf = asyncio.run(load_pdf(file_path_of_test_file))
    end_time = time.time()
    print(f"Dauer des Ladens der PDF-Datei: {end_time - start_time} Sekunden")

    # Seiten aus der PDF für das Embedding in den Vector Store
    start_time = time.time()
    pages_to_embed = [18]
    embed_pages_to_vector_store(extracted_pdf, pages_to_embed, file_path_of_test_file)
    end_time = time.time()
    print(f"Dauer des Embeddings: {end_time - start_time} Sekunden")

    # Suchanfrage nach Similarity Score
    start_time = time.time()
    query = "Droht unmittelbare Gefahr?"
    answer = call_llm(query)
    end_time = time.time()
    print(f"Dauer der Verarbeitung durch LLM: {end_time - start_time} Sekunden")
    print(f"Benutzeranfrage: {query}")
    print(f"LLM-Antwort: {answer}")

