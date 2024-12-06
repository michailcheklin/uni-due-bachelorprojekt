# Beispiel stammt aus https://python.langchain.com/docs/how_to/document_loader_pdf/

import asyncio
from langchain_community.document_loaders import PyPDFLoader

async def load_pdf():
    file_path = "./Synthetische Arztbriefe.pdf"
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
    asyncio.run(load_pdf())
