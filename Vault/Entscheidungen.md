# Entscheidungen (Decision Log)

Überholte Einträge werden markiert, nicht gelöscht.

| Datum | Entscheidung | Begründung |
| --- | --- | --- |
| 2026-12-23 | Struktur und Arbeitsweise nach dem Vorbild von BekantX (Vault, Skills, unabhängige Reviewer, Hooks) | Dort bewährt |
| 2026-12-23 | **Nur selbst geschriebene Skills**, durch Hooks erzwungen (am selben Tag erweitert, siehe unten) | Vorgabe des Nutzers: Skills im Umlauf installieren Malware |
| 2026-12-23 | Jede Aussage zur Lampe trägt eine Belegstufe | Beim Reverse Engineering sind Vermutung und Messwert sonst nicht mehr unterscheidbar |
| 2026-12-23 | Schaltplan, Layout und Firmware erst nach Messung und Architektur-Entscheid | Falsche Annahmen zu Strom oder Polung zerstören Platine oder Lampe |
| 2026-12-23 | **Skills von Anthropic sind ebenfalls erlaubt**, feste Liste in `guard-skill.mjs`; alle anderen bleiben gesperrt | Entscheid des Nutzers: der Hersteller gilt als vertrauenswürdig, das Risiko liegt bei Dritten |
| 2026-12-29 | **Bedienpult mit Pico W** steuert die unveränderte Lampe über deren eigenes WLAN (`tools/pico-panel/`), vor Phase 4 | Wunsch des Nutzers; ohne Eingriff in die Lampe, daher kein Risiko durch fehlende Messwerte. Der Controller der eigenen Elektronik ist damit nicht entschieden |
| 2026-12-29 | **Gehäuse des Bedienpults steht auf dem Lampenfuss** (200 × 200 mm, Schlitz nach hinten für die Stange, Oberseite geneigt 32 auf 55 mm); Display und Taster im Deckel, Platine am Boden (`CAD/`) | Vorgabe des Nutzers |
| 2026-12-29 | **Pico W direkt auf die Platine löten, Gehäuse so niedrig wie möglich** (18 auf 28 mm statt 32 auf 55 mm) | Vorgabe des Nutzers: das Gehäuse war zu hoch und zu leer |
| 2026-12-29 | **Beschriftung und Tastensymbole bündig in zweiter Farbe** (0,6 mm, drei Schichten) statt graviert | Vorgabe des Nutzers: weisse oder schwarze Schrift |
| 2026-12-29 | **Lizenzen wie bei BekantX:** Hardware CERN-OHL-S-2.0, Software GPL-3.0-or-later, Dokumentation CC BY-SA 4.0 | Der Nutzer überliess die Wahl; gleicher Aufbau wie im Schwesterprojekt, Änderungen bleiben offen |
| 2026-12-30 | **Projekt abgeschlossen.** Das Bedienpult ist das Ergebnis, eigene Elektronik für die Lampe wird nicht weiterverfolgt | Entscheid des Nutzers: Prototyp gebaut, funktioniert |

Zurück: [[00 Index]]
