# Bachelorprojekt WS 2024/25

## Beschreibung

WIP

Es werden folgende Komponenten geplant:

* PDF-Loader
* Embedding
* Vector Stores
* Retrieval
* Einbindung des LLM an die Pipeline

## Installation

Zuerst ist erforderlich, folgende Software zu installieren:

* Git (https://git-scm.com/), für den Klonvorgang
* Ollama (https://ollama.com/)

Für die API-Keys sind folgende Accounts anzulegen:

* Langchain (https://smith.langchain.com/), Data Region `EU` auswählen
* Tavily (https://tavily.com/)

Um die Projektdateien aus diesem Repository zu klonen, führen Sie folgenden Befehl aus:

```bash
git clone https://git.uni-due.de/spmichek/bachelorprojekt_ws24_test_agent
```

Dann, um zu diesem Branch wechseln, führen Sie folgenden Befehl aus:

```bash
git checkout test-agent
```

Erstellen Sie anschließend im obersten Ordner des Projekts eine Datei mit dem Namen `.env` mit den folgenden
Umgebungsvariablen:

```
LANGCHAIN_TRACING_V2=true
LANGCHAIN_ENDPOINT=https://eu.api.smith.langchain.com
LANGCHAIN_API_KEY=<Langchain-API-Key>
LANGCHAIN_PROJECT=<Projektname>
TAVILY_API_KEY=<Tavily-API-Key>
ANONYMIZED_TELEMETRY=False
PYTHONUTF8=1
```

Erklärung:

* `ANONYMIZED_TELEMETRY=False` Steigert die Leistung der Anwendung durch Reduktion der Hintergrundoperationen (
  s. https://docs.trychroma.com/docs/overview/telemetry).
* `PYTHONUTF8=1` Sorgt dafür, dass alle Dateioperationen im UTF-8-Encoding geschehen

## Benutzung

**Wichtig:** Veröffentlichen Sie **niemals** die benutzten API-Keys in Repositories oder Webseiten, auch nicht in "
privaten" Repositories.
Private Repositories können von Hackerangriffen oder Leaks betroffen sein, was dazu führen kann, dass Ihre API-Keys in
falsche Hände geraten.
Speichern Sie API-Keys nur in vertrauenswürdigen, geschützten Umgebungen.

## Weitere geplante Implementierung

* Retrieval
* Einbindung des LLM in die erlernten Komponenten

## Mitwirkende

Autor: Michail Cheklin
Betreuer: Dr. Henrik Detjen
Prüfer: Prof. Dr. Stefan Schneegaß      
