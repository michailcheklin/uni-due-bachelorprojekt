# Beispiel stammt aus https://python.langchain.com/docs/how_to/document_loader_pdf/

import asyncio
import time
from langchain_community.document_loaders import PyPDFLoader
from config import print_intermediate_steps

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


# Diese Methode nimmt einen langen String an und gibt einen String-Array bestehend aus
# den Sätzen des Strings zurück.
# Beispiel (Quelle: https://en.wikipedia.org/wiki/Vector_space;
# Anmerkung: Echte Absatzgrenzen markiert mit \n\n, weil
# Zeilenumbrüche in den Kommentaren für bessere Übersichtlichkeit
# eingefügt wurden):
# "
#   In mathematics and physics, a vector space (also called a linear space)
#   is a set whose elements, often called vectors, can be added together and
#   multiplied ("scaled") by numbers called scalars. The operations of vector
#   addition and scalar multiplication must satisfy certain requirements, called
#   vector axioms. Real vector spaces and complex vector spaces are kinds of vector
#   spaces based on different kinds of scalars: real numbers and complex numbers.
#   Scalars can also be, more generally, elements of any field.
#   \n\n
#   Vector spaces generalize Euclidean vectors, which allow modeling of
#   physical quantities (such as forces and velocity) that have not only a
#   magnitude, but also a direction. The concept of vector spaces is fundamental
#   for linear algebra, together with the concept of matrices, which allows
#   computing in vector spaces. This provides a concise and synthetic way for
#   manipulating and studying systems of linear equations.
# "
# wird zu
# [
#   'In mathematics and physics, a vector space (also called a linear space) is a set whose elements, often called vectors, can be added together and multiplied ("scaled") by numbers called scalars',
#   'The operations of vector addition and scalar multiplication must satisfy certain requirements, called vector axioms',
#   'Real vector spaces and complex vector spaces are kinds of vector spaces based on different kinds of scalars: real numbers and complex numbers',
#   'Scalars can also be, more generally, elements of any field',
#   'Vector spaces generalize Euclidean vectors, which allow modeling of physical quantities (such as forces and velocity) that have not only a magnitude, but also a direction',
#   'The concept of vector spaces is fundamental for linear algebra, together with the concept of matrices, which allows computing in vector spaces',
#   'This provides a concise and synthetic way for manipulating and studying systems of linear equations'
# ]
def tokenize_page(page):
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
    if print_intermediate_steps:
        print(sentences)
    return sentences
