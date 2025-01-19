# In dieser Datei werden eigene benannte Exceptions-Klassen definiert,
# beispielsweise, wenn das Laden des API-Keys fehlschlug.
# Dieser Ansatz sorgt dafür, dass die Fehlersuche vereinfacht wird
# und charakterisiert den Fehlertyp eindeutig, sodass beispielsweise
# "APIKeyError: ..." steht statt "Exception: ..."
class APIKeyError(Exception):
    pass
