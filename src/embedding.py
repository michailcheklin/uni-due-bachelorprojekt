# Beispiel stammt aus https://python.langchain.com/docs/how_to/document_loader_pdf/

import asyncio
import time
from langchain_community.document_loaders import PyPDFLoader
from langchain_ollama import OllamaEmbeddings
from config import print_intermediate_steps

embeddings_model = OllamaEmbeddings(model="llama3.2")

async def embed_pages(extracted_pdf, pages_to_embed):
    embeddings = embeddings_model.embed_documents([extracted_pdf[x - 1].page_content for x in pages_to_embed])
    print(f"Anzahl der embeddeten Seiten: {len(embeddings)}")
    print(f"Anzahl der Embeddings pro Seiten: {[len(embeddings[i]) for i in range(len(embeddings))]}")
    return embeddings

async def embed_query(query):
    return embeddings_model.embed_query(query)

