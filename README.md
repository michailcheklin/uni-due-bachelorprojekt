# Bachelorprojekt WS 2024/25 Test-Agent

## Beschreibung
Dieses Python-Projekt enthält einen Test-Agenten, welcher zur Erprobung der für das finale Agenten-Interface eingesetzten Technologien implementiert wurde.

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

Erstellen Sie anschließend im obersten Ordner des Projekt eine Datei mit dem Namen `.env` mit den folgenden Umgebungsvariablen:
```
LANGCHAIN_TRACING_V2=true
LANGCHAIN_ENDPOINT=https://eu.api.smith.langchain.com
LANGCHAIN_API_KEY=<Langchain-API-Key>
LANGCHAIN_PROJECT=<Projektname>
TAVILY_API_KEY=<Tavily-API-Key>
```

## Benutzung
**Wichtig:** Veröffentlichen Sie **niemals** die benutzten API-Keys in Repositories oder Webseiten, auch nicht in "privaten" Repositories. 
Private Repositories können von Hackerangriffen oder Leaks betroffen sein, was dazu führen kann, dass Ihre API-Keys in falsche Hände geraten.
Speichern Sie API-Keys nur in vertrauenswürdigen, geschützten Umgebungen.

## Weitere geplante Implementierung
Nach der Gewinnung von ausreichendem Verständnis über die in Agenten eingesetzten Technologien wird begonnen, den Agenten entsprechend der Themenvorgabe zu implementieren.

## Mitwirkende
Autor: Michail Cheklin      
Betreuer: Dr. Henrik Detjen     
Prüfer: Prof. Dr. Stefan Schneegaß      
