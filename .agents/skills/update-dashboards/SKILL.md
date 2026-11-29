---
name: update-dashboards
description: Lade die aktuellen Dashboards von der Grafana-Instanz herunter und aktualisiere die Dashboards im geclonten GitHub Repository. Verwenden, wenn der Nutzer die EVCC-Dashboards exportieren, herunterladen oder im lokalen Repository aktualisieren möchte.
---

# Update dashboards

Pfadangaben sind relativ zum Root des aktuellen `evcc-grafana-dashboards`-Git-Repositorys. Repository-Befehle von dort ausführen; den Root bei Bedarf mit `git rev-parse --show-toplevel` ermitteln. Interne Arbeitsdateien unter `internal/codex/` ablegen.

1. Im aktuellen lokalen `evcc-grafana-dashboards`-Repository die geltenden `AGENTS.md`-Anweisungen, den aktuellen Branch und den Arbeitsstand prüfen. Die relevante Dokumentation über `internal/codex/DOKUMENTATIONSUEBERSICHT.md` (falls lokal vorhanden; sonst die aktuellen Originalquellen verwenden) sowie die Exporter-Dokumentation und das Exportskript lesen. Keinen Branch ungeprüft wechseln.
2. Vor dem Export den Inhalt aller JSON-Dateien unter `dashboards/en` rekursiv in einem temporären Verzeichnis unter `internal/codex/` sichern. Relative Pfade und bereits vorhandene Git-Änderungen erfassen. Dadurch Exportänderungen von vorherigen lokalen Änderungen unterscheiden.
3. Aus dem Repository heraus das vorhandene lokale Skript ohne zusätzliche Parameter ausführen. Der Export greift auf die Grafana-Instanz unter `https://grafana.crstn.eu/` zu. In der Netzwerk-Sandbox scheiterte dieser Zugriff mit `curl: (6) Could not resolve host`; mit erweitertem Netzwerkzugriff war derselbe Export erfolgreich. Deshalb bei eingeschränktem Netzwerk den Export direkt über `exec_command` mit `sandbox_permissions: "require_escalated"` ausführen, statt zuerst einen absehbar erfolglosen Sandbox-Lauf zu starten. Als `justification` den benötigten Zugriff auf die Grafana-Instanz für den angeforderten Dashboard-Export angeben. Die geltende Freigabeprüfung bleibt wirksam; bei Ablehnung die Ursache melden und nicht umgehen. Lokale Vorprüfungen benötigen diese Erweiterung nicht.

   ```bash
   bash internal/grafana-exporter/export-dashboards.sh
   ```

   Die gemeinsame Konfiguration `internal/.env` mit `DEV_GRAFANA_URL`, `DEV_GRAFANA_USER`, `DEV_GRAFANA_PASSWORD` und `DEV_GRAFANA_NAMESPACE` verwenden; `TEST_GRAFANA_*` ist ausschließlich für die lokale Testinstanz bestimmt. Keine Zugangsdaten ausgeben. Falls das Repository, das Skript oder benötigte Verbindungen fehlen, die konkrete Ursache melden. Nicht auf eine andere Grafana-Instanz oder einen anderen Clone ausweichen.
4. Nach der Ausführung einen Text-Diff der JSON-Dateien zwischen der Sicherung unmittelbar vor dem Lauf und dem Zielverzeichnis danach erstellen, beispielsweise mit `diff -ru` oder `git diff --no-index` zwischen den beiden Verzeichnissen. Ein zusätzlicher byteweiser Vergleich ist nicht erforderlich. Neu erstellte, veränderte und entfernte Dateien unterscheiden. Der Vergleich erfolgt ausschließlich zwischen Vorher- und Nachher-Zustand, nicht gegen HEAD: Bereits vorhandene Änderungen sind keine durch diesen Lauf verursachten Änderungen. Exit-Code 1 bedeutet bei diesen Diff-Befehlen, dass Unterschiede gefunden wurden, und ist kein Ausführungsfehler.
5. Die neuen und veränderten Dateien auf gültiges JSON prüfen. Dashboard-Titel bei Grafana-V2-Ressourcen aus `spec.title` lesen; bei klassischen Exporten aus `title` beziehungsweise `dashboard.title`; bei entfernten Dateien die Sicherung verwenden. Fehlende Titel durch den Dateinamen ersetzen und dies kenntlich machen.
6. Auf Deutsch den Ausführungsstatus und die Anzahl der durch den Lauf geänderten Dashboards berichten. Für jedes betroffene Dashboard Titel, relativen Dateipfad und Status (geändert, neu oder entfernt) auflisten. Falls unverändert, ausdrücklich melden, dass keine Dashboard-JSON-Dateien durch diesen Lauf geändert wurden. Bei einem Skriptfehler auch mögliche Teiländerungen und JSON-Fehler berichten, keinen vollständigen Erfolg behaupten.
7. Keine Dashboard-Inhalte zusätzlich bearbeiten und keine Änderungen committen oder pushen, sofern der Nutzer dies nicht separat verlangt. Temporäre Sicherung nach der Auswertung entfernen.
