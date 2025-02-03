# Beispiel stammt aus https://python.langchain.com/docs/how_to/document_loader_pdf/

from langchain_community.document_loaders import PyPDFLoader

from src.logger import logger

async def load_pdf(file_path):
    # Zuerst wird das PDF-Dokument geladen.
    loader = PyPDFLoader(file_path)

    # Dann werden die Metadaten und der Inhalt jeder Seite
    # extrahiert und auf der Konsole ausgegeben zur Demonstration,
    # dass wir die Strings aus dem PDF erfolgreich extrahiert haben.
    pages = loader.load()

    logger.info(f"PDF-Datei {file_path}: {len(pages)} Seiten geladen")

    return pages



def tokenize_page(page):
    r"""
    Zerlegt einen gegebenen Text in einzelne Sätze und gibt diese als Liste zurück.

    Der Text wird zunächst anhand von doppelten Zeilenumbrüchen (`\\n\\n`) in Absätze
    unterteilt. Anschließend werden die Absätze anhand von Punktzeichen (.) in Sätze
    zerlegt. Leere Strings und führende/trailende Whitespaces werden entfernt.

    Beispiel:
    Eingabe:
        "In mathematics and physics, a vector space (also called a linear space)
        is a set whose elements, often called vectors, can be added together and
        multiplied (\"scaled\") by numbers called scalars. The operations of vector
        addition and scalar multiplication must satisfy certain requirements, called
        vector axioms. \n\n
        Vector spaces generalize Euclidean vectors, which allow modeling of
        physical quantities (such as forces and velocity) that have not only a
        magnitude, but also a direction."

    Ausgabe:
    ["In mathematics and physics, a vector space (also called a linear space) is a set whose elements, often called vectors, can be added together and multiplied (\"scaled\") by numbers called scalars",
    "The operations of vector addition and scalar multiplication must satisfy certain requirements, called vector axioms",
    "Vector spaces generalize Euclidean vectors, which allow modeling of physical quantities (such as forces and velocity) that have not only a magnitude, but also a direction"]

    :param page: Eine Seite der PDF
    :return: Liste der Sätze in der extrahierten PDF-Seite
    """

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
    logger.info(f"Seite wurde erfolgreich tokenisiert.")

    return sentences
