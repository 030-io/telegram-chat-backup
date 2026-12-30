# Telegram Chat Backup

Ein schlankes Python-Backup-Tool auf Basis von [Telethon](https://github.com), das Telegram-Einzelchats, Gruppen und Kanäle chronologisch ab Beitrag 1 in einen privaten Ziel-Kanal oder ein Forum-Topic klont.

## Features
- **Komplett- & Zuwachs-Backup:** Startet beim ersten Lauf ab der allerersten Nachricht und sichert bei jedem weiteren Start nur noch neue Beiträge (`backup_state.json`).
- **Unabhängige 1:1-Klone:** Kopiert Texte, Fotos, Videos, Dateien und Sprachnachrichten als eigenständige Beiträge, sodass sie auch bei nachträglicher Löschung im Originalchat erhalten bleiben.
- **Metadaten als direkte Antwort:** Hängt an jeden geklonten Beitrag eine Antwort mit exakt formatiertem Zeitstempel, Quellen-Namen und Verfasser an (ohne Zeichenlimit-Probleme).
- **Topic-Unterstützung:** Kann gezielt in ein bestimmtes Thema (Topic) einer Telegram-Forumgruppe sichern.
- **Eingebauter Rate-Limit-Schutz:** Nutzt zufällige Pausen und fängt Telegrams `FloodWaitError` automatisch ab.

## Einrichtung

1. **API-Zugangsdaten erstellen:** Auf [my.telegram.org](https://telegram.org) unter *API development tools* `TELEGRAM_API_ID` und `TELEGRAM_API_HASH` anlegen.
2. **IDs ermitteln:**
   - **Einzelchats:** Positive User-ID (z. B. über `@userinfobot`).
   - **Gruppen / Kanäle:** ID mit vorangestelltem `-100` (z. B. `-1001234567890`).
   - **Ziel-Topic (optional):** Bei Links im Format `https://t.me<GRUPPE>/<TOPIC>/<NACHRICHT>` entspricht der mittlere Block der `ZIEL_TOPIC_ID`.
3. **Konfiguration anpassen:** Repository herunterladen (oder `compose.yaml` und `bot.py` gemeinsam im selben Dockge-/Docker-Stack-Ordner ablegen) und in der `compose.yaml` die eigenen Zugangsdaten sowie IDs eintragen (`QUELL_IDS` kommagetrennt).
4. **Starten & einmalig anmelden:**
   ```bash
   docker compose up -d
   docker attach telegram-chat-backup
   ```
   Telefonnummer (inkl. Ländervorwahl) und Telegram-Login-Code eingeben. Die Sitzung wird dauerhaft unter `./data` gespeichert.
