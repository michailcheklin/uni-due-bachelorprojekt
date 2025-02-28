# Bachelorprojekt WS 2024/25

## Beschreibung

In diesem Projekt wird ein Agenten-Interface zur Vereinfachung medizinischer Dokumente implementiert. Das Ziel dieses
Bachelorprojekts ist die praktische Erarbeitung der Funktionsweise von RAG (Retrieval-Augmented-Generation). Der Agent
erweitert das im LLM-Training eingesetzte Wissen bei der Anfrage um Daten aus Dokumenten und aus dem Internet, um
kontextbezogen antworten zu können.

## Installation

### Vorbereitungen

Zuerst ist erforderlich, folgende Software zu installieren:

* Python (https://www.python.org/downloads/)
* Git (https://git-scm.com/), für den Klonvorgang
* Ollama (https://ollama.com/)

Für die API-Keys sind folgende Accounts anzulegen:

* Langchain (https://smith.langchain.com/), Data Region `EU` auswählen
* Tavily (https://tavily.com/)

### API-Keys erstellen

#### Langchain

In Langchain ist es nach der Erstellung des Accounts notwendig, ein Projekt und einen API-Key zu erstellen, um die
Langchain-Funktionen nutzen zu
können. Öffnen Sie hierzu die Einstellungen. Dann klicken Sie in der Sidebar auf "API Keys". Anschließend klicken Sie
auf "Create API Key" oben rechts.

**Wichtig**: Der API-Key wird nur im Bestätigungsfenster zum Kopieren angezeigt,
danach kann dieser nicht mehr im Dashboard abgerufen werden. Deswegen sollte der Key sofort nach dem Erstellen sicher
gespeichert werden. Wenn Sie den API-Key verlieren, ist es notwendig, den alten Key zu löschen und einen neuen zu
erstellen.

(Langchain-Docs-Eintrag zur Erstellung des
API-Keys: https://docs.smith.langchain.com/administration/how_to_guides/organization_management/create_account_api_key)

#### Tavily

In Tavily ist es nach der Erstellung des Accounts notwendig, einen API-Key zu erstellen, damit das Search-Tool des
RAG-Agenten verwendet werden kann. Hierzu rufen Sie die Option "Overview" auf und klicken dann neben der Überschrift "
API Keys" auf den "+"-Button. Nach Eingabe des Namens erscheint der API-Key im Dashboard.

(Tavily-Docs-Eintrag zur Erstellung des API-Keys: https://blog.tavily.com/getting-started-with-the-tavily-search-api/)

#### Ollama

Da die Ollama-LLMs lokal ausgeführt werden, benötigt Ollama keinen API-Key.
Um Ollama lokal zu starten, führen Sie diese Befehle aus:

1. Für das LLM, welches die Antworten generiert:
    ```bash
    ollama run mistral:instruct
    ```

2. Für das Embedding-Model, welches den Vector Store verwaltet:
   ```bash
   ollama run llama3.2:1b
   ```

Ist das jeweilige Modell aus der Ollama-Bibliothek nicht auf dem Computer vorhanden, wird dieses automatisch
heruntergeladen, bevor diese ausgeführt wird.

### Installation des Quellcodes

Um die Projektdateien aus diesem Repository zu klonen, führen Sie folgenden Befehl aus:

```bash
git clone https://git.uni-due.de/spmichek/bachelorprojekt_ws24
```

Danach wechseln Sie in den Root-Ordner des Repository, wenn noch nicht geschehen.

```bash
cd ./bachelorprojekt_ws24
```

### Installation der Dependencies

Um die Dependencies zu installieren, führen Sie im Root-Ordner diese Befehle aus:

1. Erstellen einer virtuellen Umgebung

    ```bash
    python -m venv venv
    ```

2. Aktivierung der virtuellen Umgebung

    * Windows:

      ```bash
      venv\Scripts\activate
      ```

    * Mac OS / Linux:

       ```bash
       source venv/bin/activate
       ```

3. Installieren der Dependencies anhand der `requirements.txt`-Datei:

    ```bash
    pip install -r requirements.txt
    ```

### Umgebungsvariablen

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
* `LANGCHAIN_ENDPOINT=https://eu.api.smith.langchain.com` Kennzeichnet, dass der EU-Server von Langchain benutzt wird
* `LANGCHAIN_API_KEY=<Langchain-API-Key>` Hier wird der Langchain-API-Key eingetragen.
* `LANGCHAIN_PROJECT=<Projektname>` Hier wird der Name des Langchain-Projekts eingetragen, in dem der Langchain-API-Key
  verwendet wird
* `TAVILY_API_KEY=<Tavily-API-Key>` Hier wird der Tavily-API-Key eingetragen
* `ANONYMIZED_TELEMETRY=False` Steigert die Leistung der Anwendung durch Reduktion der Hintergrundoperationen, indem die
  Übermittlung von Telemetriedaten des Vector Stores an Chroma abgeschaltet wird (
  s. https://docs.trychroma.com/docs/overview/telemetry).
* `PYTHONUTF8=1` Sorgt dafür, dass alle Dateioperationen im UTF-8-Encoding geschehen

**Wichtig:** Veröffentlichen Sie **niemals** die benutzten API-Keys in Repositories oder Webseiten, auch nicht in "
privaten" Repositories.
Auch private Repositories können von Hackerangriffen oder Leaks betroffen sein, was dazu führen kann, dass Ihre API-Keys
in
falsche Hände geraten.
Speichern Sie API-Keys nur in vertrauenswürdigen, geschützten Umgebungen. Sollten Sie den Verdacht haben, dass ein
API-Key kompromittiert wurde, muss der alte Key gelöscht werden und ein neuer angelegt werden, um Missbrauch zu
verhindern.

### Start des Interfaces

Um das Interface zu starten, geben Sie im Root-Ordner des Projekts den folgenden Befehl ein:

```bash
python -m src.init
```

## Komponenten

### Benutzerseite

![Benutzerdaten](./screenshots_readme/Benutzerinfo.png)
Die Benutzerseite ist durch die Auswahl des Tabs "Benutzerseite" am oberen Rand des Fensters erreichbar und bietet die
Möglichkeiten, allgemeine Konfigurationen an den Benutzerdaten vorzunehmen.

#### Benutzerdaten

Zur Personalisierung des Interfaces wird die Möglichkeit gegeben, den Vor- und Nachnamen und das Geburtsdatum des
Benutzers anzugeben. In einigen Fällen ist das Geburtsdatum relevant für die Bestimmung des Risikos von Diagnosen.

#### Anamnesedaten

Mittels Dateiuploads von PDF-Dateien können Arztbriefe im Interface gespeichert werden. Der Agent berücksichtigt die
Dokumente aus der Anamnese in jedem Chat.

### Chatseite

![Chat](./screenshots_readme/Chat.png)
In der Chatseite, die durch den Tab Chat erreichbar ist, besteht für den Benutzer die Möglichkeit, Fragen an das LLM zu
stellen.

#### Konversationen

Am linken Rand der Chatseite besteht die Möglichkeit, separate Konversationen zu erstellen und zu löschen. Durch die
Unterteilung in Konversationen wird die strukturierte Arbeitsweise des Agenten unterstützt.

#### Anhänge

Durch das Hinzufügen von Anhängen über den Button "Arztbrief hochladen" kann weiterer relevanter Kontext, der nicht
alleine durch den
Fragetext übermittelt
werden kann, dem LLM mitgegeben werden. Diese Applikation unterstützt Anhänge im Format PDF.

## Mitwirkende

* Autor: Michail Cheklin
* Betreuer: Dr. Henrik Detjen
* Prüfer: Prof. Dr. Stefan Schneegaß      
