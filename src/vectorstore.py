# Beispiel aus https://python.langchain.com/v0.1/docs/integrations/vectorstores/chroma/
import asyncio
import time
from langchain_community.document_loaders import PyPDFLoader
from langchain_ollama import OllamaEmbeddings
from langchain_community.vectorstores import Chroma
from config import print_intermediate_steps

from src.pdf_loader import tokenize_page

embeddings_model = OllamaEmbeddings(model="llama3.2")
vector_store_directory = "./vector_store"
vector_store = Chroma(persist_directory=vector_store_directory, embedding_function=embeddings_model)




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
    vector_store.persist()


def query_vector_store(query_text, k=3):
    results = vector_store.similarity_search_with_score(query_text, k=k)
    return results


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
