# Schultools

Startseite mit Entry- und Exit-Ticket. Weitere Werkzeuge sind als Ideen markiert, nicht implementiert.

## GitHub Pages (Demo)
Die Dateien `index.html` und `ticket.html` in das Stammverzeichnis eines neuen Repositorys `schultools` hochladen. Unter Settings → Pages → Deploy from a branch → main → / (root) speichern. Die Ticket-Demo simuliert Antworten lokal. GitHub Pages führt kein Python aus.

## Live-Test mit Render
Alle Projektdateien ins Repository hochladen. In Render einen Python Web Service mit diesem Repository verbinden; Build Command: `pip install -r requirements.txt`, Start Command: `python server.py`. Environment Variable `TEACHER_PASSWORD` mit einem langen, zufälligen Passwort setzen (nicht in GitHub speichern). Render stellt PORT und RENDER_EXTERNAL_URL bereit. Auf der Render-Adresse die Startseite öffnen und eine Runde starten. Schülerinnen und Schüler treten über QR-Code oder Code bei. Nur fiktive Antworten verwenden.

## Lokal
Python 3 installieren; `pip install -r requirements.txt`. Vor dem Start TEACHER_PASSWORD als Umgebungsvariable setzen, beispielsweise in macOS/Linux `export TEACHER_PASSWORD='ein-langes-testpasswort'` oder in PowerShell `$env:TEACHER_PASSWORD='ein-langes-testpasswort'`. `python server.py` starten. Browser: http://localhost:8765. Bei Bedarf `--base-url` für die korrekte erreichbare Adresse verwenden.

## Grenzen
Testprototyp, keine schulische Freigabe. Antworten liegen nur im RAM und werden spätestens ca. 2 Stunden nach Rundenerstellung entfernt (oder beim Neustart sofort); keine Namen vorgesehen. Freitext und IP-Adressen können dennoch personenbezogen sein. Keine belastbare Missbrauchsabwehr, keine Benutzerverwaltung, keine dauerhafte Speicherung. Render-Free kann bei Inaktivität schlafen. Vor echtem Schülerbetrieb Datenschutz, Auftragsverarbeitung, Zugriffsschutz, Missbrauchsschutz, Protokollierung und schulische Freigabe klären. Keine personenbezogenen Daten in GitHub veröffentlichen.
