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

