# Beispiel stammt aus https://python.langchain.com/docs/how_to/document_loader_pdf/

import asyncio
import time
from langchain_community.document_loaders import PyPDFLoader




async def load_pdf(file_path):
    loader = PyPDFLoader(file_path)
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

if __name__ == "__main__":
    test_file_path = "./Synthetische Arztbriefe.pdf"
    start_time = time.time()
    asyncio.run(load_pdf(test_file_path))
    end_time = time.time()
    print(f"Zeit zum Laden des PDF-Dokuments: {end_time - start_time} Sekunden")
