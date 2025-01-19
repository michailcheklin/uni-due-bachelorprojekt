# Beispiel aus https://python.langchain.com/v0.1/docs/integrations/vectorstores/chroma/
import asyncio
import time
from langchain_community.document_loaders import PyPDFLoader
from langchain_ollama import OllamaEmbeddings
from langchain_community.vectorstores import Chroma
from langchain_core.runnables import chain
from config import print_intermediate_steps

embeddings_model = OllamaEmbeddings(model="llama3.2")
vector_store_directory = "./vector_store"
vector_store = Chroma(persist_directory=vector_store_directory, embedding_function=embeddings_model)
retriever = vector_store.as_retriever()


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
def invoke_retriever(query_text, k=3):
    # Der Chain-Decorator wird hier verwendet,
    # da ich für Erprobungszwecke auch die Similarity-Scores mit ausgeben möchte.
    # Normalerweise gibt der Retriever nur die Dokumente aus, s.
    # https://python.langchain.com/docs/how_to/vectorstore_retriever/
    @chain
    def retrieve(query_text, k=3):
        docs, scores = zip(*vector_store.similarity_search_with_score(query_text, k=k))
        for doc, score in zip(docs, scores):
            doc.metadata["score"] = score

        return docs

    return retrieve.invoke(query_text, k=k)
