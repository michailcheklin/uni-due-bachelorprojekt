# Beispiel stammt aus https://python.langchain.com/docs/how_to/document_loader_pdf/
import re

from langchain_community.document_loaders import PyPDFLoader

from src.logger import logger


async def load_pdf(file_path):
    # Zuerst wird das PDF-Dokument geladen.
    loader = PyPDFLoader(file_path)

    # Dann werden die Metadaten und der Inhalt jeder Seite
    # extrahiert und auf der Konsole ausgegeben zur Demonstration,
    # dass wir die Strings aus dem PDF erfolgreich extrahiert haben.
    pages = loader.load()

    logger.info(f"PDF-Datei '{file_path}': {len(pages)} Seiten geladen")

    return pages


def tokenize_page(page):
    r"""
    Zerlegt einen gegebenen Text in einzelne Sätze und gibt diese als Liste zurück.

    Der Text wird zunächst anhand von doppelten Zeilenumbrüchen (`\\n\\n`) in Absätze
    unterteilt. Anschließend werden die Absätze anhand von Punktzeichen (.) in Sätze
    zerlegt. Leere Strings und Whitespaces an den Rändern werden entfernt.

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

    # Entferne einfache Zeilenumbrüche, die innerhalb eines Absatzes nur für das Zeilenende in der PDF stehen,
    # aber nicht für das Absatzende.
    sentences = [sentence.replace("\n", "") for sentence in sentences]

    # Behalte nur Tokens mit min. 2 Zeichen Länge,
    # um Aufzählungszeichen wie "1. 2. 3. 4." herauszufiltern
    # und nur Tokens, die nicht nur aus Satzzeichen bestehen
    # (gemeint sind diese Zeichen: !"#$%&'()*+,-./:;<=>?@[\]^_`{|}~)
    # um MIMIC-IV-Deidentifikationsauslassungen, die aus Unterstrichen bestehen, zu ignorieren.
    regex_of_text_entirely_of_punctuation = re.compile(r'^[\x20\x21-\x2F\x3A-\x40\x5B-\x60\x7B-\x7E]*$')
    sentences = [sentence for sentence in sentences if
                 len(sentence) > 1 and not regex_of_text_entirely_of_punctuation.match(sentence)]

    logger.info(f"Seite wurde erfolgreich tokenisiert.")

    return sentences
