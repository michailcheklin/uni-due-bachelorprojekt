# Beispiel aus https://python.langchain.com/v0.1/docs/integrations/vectorstores/chroma/
import asyncio
import time
from langchain_community.document_loaders import PyPDFLoader
from langchain_ollama import OllamaEmbeddings
from langchain_community.vectorstores import Chroma


embeddings_model = OllamaEmbeddings(model="llama3.2")
vector_store_directory = "./vector_store"
vector_store = Chroma(persist_directory=vector_store_directory, embedding_function=embeddings_model)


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
        print(f"Seite {page_number+1} geladen")
        print(f"{pages[page_number-1].metadata}")
        print(f"{pages[page_number-1].page_content}")
        print("")
        page_number += 1

    return pages


def embed_pages_to_vector_store(extracted_pdf, pages_to_embed):
    # Hier werden die Seiten in den Vector Store embedded
    for page in pages_to_embed:
        vector_store.add_texts([extracted_pdf[page-1].page_content])

    # Die Vektoren werden auf die Festplatte geschrieben.
    vector_store.persist()


def query_vector_store(query_text, k=3):
    results = vector_store.similarity_search_with_score(query_text, k=k)
    return results


if __name__ == "__main__":
    start_time = time.time()
    extracted_pdf = asyncio.run( load_pdf("Synthetische Arztbriefe.pdf"))
    end_time = time.time()
    print(f"Dauer des Ladens der PDF-Datei: {end_time - start_time} Sekunden")

    # Seiten aus der PDF für das Embedding in den Vector Store
    start_time = time.time()
    pages_to_embed = [18,26]
    embed_pages_to_vector_store(extracted_pdf, pages_to_embed)
    end_time = time.time()
    print(f"Dauer des Embeddings: {end_time - start_time} Sekunden")

    # Suchanfrage nach Similarity Score
    start_time = time.time()
    query = "Droht unmittelbare Gefahr?"
    results = query_vector_store(query, k=1)
    end_time = time.time()
    print(f"Dauer der Suche: {end_time - start_time} Sekunden")

    # Ergebnisse ausgeben
    print("Suchergebnisse (nach Similarity Search):")

    for result, score in results:
        print(f"Similarity Score={score:3f}")
        print(f"{result.page_content}")
        print(f"Metadata: [{result.metadata}]")
        print(f"-"*50)


# TODO: Dokument nicht nur seitenweise, sondern
#  absatz- (nach \n) und satzweise (nach .)
#  feiner unterteilen
