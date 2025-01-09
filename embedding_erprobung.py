# Beispiel stammt aus https://python.langchain.com/docs/how_to/document_loader_pdf/

import asyncio
import time
from langchain_community.document_loaders import PyPDFLoader
from langchain_ollama import OllamaEmbeddings
from config import print_intermediate_steps

embeddings_model = OllamaEmbeddings(model="llama3.2")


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
            print(f"Seite {page_number+1} geladen")
            print(f"{pages[page_number-1].metadata}")
            print(f"{pages[page_number-1].page_content}")
            print("")
        page_number += 1

    return pages


async def embed_pages(extracted_pdf, pages_to_embed):
    embeddings = embeddings_model.embed_documents([extracted_pdf[x - 1].page_content for x in pages_to_embed])
    print(f"Anzahl der embeddeten Seiten: {len(embeddings)}")
    print(f"Anzahl der Embeddings pro Seiten: {[len(embeddings[i]) for i in range(len(embeddings))]}")
    return embeddings

async def embed_query(query):
    return embeddings_model.embed_query(query)

if __name__ == "__main__":
    # Test mit einem Beispiel-PDF: Den synthetisch generierten Arztbriefen
    # mit dem Zweck, den Fall, dass der Zugriff auf MIMIC-IV länger dauern sollte,
    # abdecken zu können
    test_file_path = "./Synthetische Arztbriefe.pdf"
    start_time = time.time()
    extracted_pdf = asyncio.run(load_pdf(test_file_path))
    end_time = time.time()
    print(f"Zeit zum Laden des PDF-Dokuments: {end_time - start_time} Sekunden")

    # Hier werden 2 Seiten testweise embeddet.
    # Ein Embedding ist ein Vektor aus Zahlen,
    # der die Ähnlichkeit zweier Textabschnitte beschreibt.
    # Die Vektordaten können mit einer Ähnlichkeitsmetrik
    # zur weiteren Interpretation verarbeitet werden
    pages_to_embed = [12, 85]
    start_time = time.time()
    embeddings = asyncio.run(embed_pages(extracted_pdf, pages_to_embed))
    end_time = time.time()
    print(f"Zeit zum Embedding der Seiten {pages_to_embed} des PDF-Dokuments: {end_time - start_time} Sekunden")

    # Die Anfrage wird ebenfalls in einen
    # numerischen Vektor embedded.
    # So liegt die Anfrage in numerischer
    # Form vor und so kann anhand eines Ähnlichkeitsmaßes
    # die Ähnlichkeit zu Informationen aus dem Dokument
    # bestimmt werden.
    query = "Welche beiden Patienten wurden in den vorliegenden Dokumentenseiten behandelt?"
    slice_length_of_embedded_query = 5
    start_time = time.time()
    embedded_query = asyncio.run(embed_query(query))
    print(f"Die letzten {slice_length_of_embedded_query} Einträge des Vektors der Anfrage lauten {embedded_query[:5]}")
    end_time = time.time()
    print(f"Zeit zum Senden einer Embedding-Anfrage: {end_time - start_time} Sekunden")
