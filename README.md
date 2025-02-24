# Bachelorprojekt WS 2024/25

## Beschreibung

In diesem Projekt wird ein Agenten-Interface zur Vereinfachung medizinischer Dokumente implementiert. Das Ziel dieses
Bachelorprojekts ist die praktische Erarbeitung der Funktionsweise von RAG (Retrieval-Augmented-Generation). Der Agent
erweitert das im LLM-Training eingesetzte Wissen bei der Anfrage um Daten aus Dokumenten und aus dem Internet, um
kontextbezogen antworten zu können.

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

* `LANGCHAIN_TRACING_V2=true` Ermöglicht erweiterte Konsolenausgaben der Zwischenschritte bei der Ausführung der
  RAG-Pipeline
* `ANONYMIZED_TELEMETRY=False` Steigert die Leistung der Anwendung durch Reduktion der Hintergrundoperationen, indem die
  Übermittlung von Telemetriedaten des Vector Stores an Chroma abgeschaltet wird (
  s. https://docs.trychroma.com/docs/overview/telemetry).
* `PYTHONUTF8=1` Sorgt dafür, dass alle Dateioperationen im UTF-8-Encoding geschehen

Anschließend führen Sie den folgenden Befehl aus, um Ollama lokal zu starten.

```bash
ollama run mistral:instruct
```

Ist die Ollama-Version `mistral:instruct` nicht auf dem Computer vorhanden, wird diese Version automatisch
heruntergeladen, bevor diese ausgeführt wird.

## Sicherheitshinweis

**Wichtig:** Veröffentlichen Sie **niemals** die benutzten API-Keys in Repositories oder Webseiten, auch nicht in "
privaten" Repositories.
Private Repositories können von Hackerangriffen oder Leaks betroffen sein, was dazu führen kann, dass Ihre API-Keys in
falsche Hände geraten.
Speichern Sie API-Keys nur in vertrauenswürdigen, geschützten Umgebungen.

## Komponenten

### Benutzerseite

WIP

#### Benutzerdaten

WIP

#### Anamnesedaten

WIP

### Chatseite

#### Konversationen

WIP

#### Anhänge

WIP

## Mitwirkende

* Autor: Michail Cheklin
* Betreuer: Dr. Henrik Detjen
* Prüfer: Prof. Dr. Stefan Schneegaß      
