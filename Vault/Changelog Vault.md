# Changelog Vault

- 2026-12-23 – Projekt eingerichtet: `CLAUDE.md`, eigene Agents, Skills und Hooks, Faktenregister aus öffentlichen Quellen. An der Lampe wurde noch nichts geöffnet oder gemessen.
- 2026-12-23 – Skills von Anthropic freigegeben (`guard-skill.mjs`, `CLAUDE.md`), siehe [[Entscheidungen]].
- 2026-12-23 – Modell geklärt: Original mit eigenem Netzteil (O-01, F-008).
- 2026-12-23 – Messplan für ein Multimeter geschrieben (O-03, O-12); Signalanalyse damit nicht möglich (O-13).
- 2026-12-23 – Modellnummer 20LAB9901 am Typenschild bestätigt (F-009).
- 2026-12-23 – FCC-Fotos ausgewertet: Dexatek-Platine, RTL8711AM, vermutlich PCA9635, LED-Strom über 3-Ω-Widerstände; Messplan konkretisiert.
- 2026-12-23 – Funktionstest bestanden, Netzteilspannung wie erwartet, Plus innen (F-010). Nächster Schritt: Lampe öffnen.
- 2026-12-29 – Lampe über ihr eigenes WLAN lesend abgefragt: Firmware 1.0.3, lokale Schnittstelle antwortet (F-040 bis F-044, O-17).
- 2026-12-29 – Helligkeit über die Schnittstelle von 10 bis 100 % gefahren, alle Werte übernommen (F-045, O-18).
- 2026-12-29 – Bedienpult mit Pico W, Display, zwei Tastern und drei Potis: MicroPython 1.29.0 und Testprogramm aufgespielt (`tools/pico-panel/`). Display und Taster funktionieren, die Potis liefern nach einer Korrektur der Verdrahtung Werte (bis 100 % laut Nutzer, im Protokoll des Pico bisher höchstens 64, 62 und 90 %). Nicht mit der Lampe verbunden, Controller-Entscheid bleibt offen.
- 2026-12-29 – Farbtemperatur und Ein/Aus über die Schnittstelle geprüft (F-046 bis F-048, O-19). Bedienpult steuert die Lampe über deren WLAN; Code geprüft, Befunde behoben. Handtest am Gerät vom Nutzer bestätigt («Alles klappt»): Potis, Ein/Aus mit Überblenden, Speichern und Abrufen, Wiederfinden nach dem Ausschalten der Lampe.
- 2026-12-29 – Streifenraster-Aufbau für das Bedienpult geplant (`tools/pico-panel/stripboard/`): 26 Trennstellen, 5 Drahtbrücken, Netze per Skript geprüft. Noch nicht aufgebaut.
- 2026-12-29 – Gehäuse als Schaltpult für den Lampenfuss parametrisch in Fusion konstruiert (`CAD/`), Lochraster-Plan dafür gekürzt und um eine Tasterplatine ergänzt. Im Modell kollisionsfrei, noch nicht gedruckt; mehrere Masse sind Annahmen (O-20).
- 2026-12-29 – Gemessene Masse ins Gehäuse übernommen; Schlitze für den Haltestift der Potis und Freiraum für die Lötstellen des Displays ergänzt (O-20).
- 2026-12-29 – Gehäuse abgeflacht auf 18 bis 28 mm: Pico ohne Sockel, flachere Mulde, Taschen unter den Potis. Im Modell kollisionsfrei.
- 2026-12-29 – Potihöhe gemessen (höchstens 11 mm), Gehäuse bleibt unverändert (O-20).
- 2026-12-29 – Druckbare Bauanleitung erstellt (`CAD/Bauanleitung.pdf`, 15 Blätter mit Zeichnungen, Schablonen 1:1, Verdrahtung und Prüfschritten). Noch nicht am Aufbau erprobt.
- 2026-12-29 – Beschriftung des Gehäuses und Symbole der Tasten bündig als eigene Körper, 0,6 mm dick für drei Schichten in zweiter Farbe; druckfertige 3MF-Dateien (`gehaeuse-mit-schrift.3mf`, `tasten-mit-symbol.3mf` in `CAD/export/`). Import in Bambu Studio geprüft, noch nicht gedruckt.
- 2026-12-29 – Rundung der Oberkante durch eine Fase ersetzt (rund 45°, zum Druckbett 49 bis 53°), Fasen an Fenster und Tasten steiler: Der Slicer setzte dort rundherum Stützen. In Bambu Studio alt gegen neu verglichen.
- 2026-12-29 – Firmware des Bedienpults fertiggestellt: Watchdog, Tests am PC mit simulierter Lampe (`test_main.py`), Selbsttest am Gerät (`selftest.py`). Fehler behoben: Ein Regler konnte nach dem Drehen dauerhaft als bewegt gelten. Nach fünf Verbindungsversuchen ohne Antwort war keine neue Verbindung mehr möglich (`ENOMEM`, am Pico gemessen). Am Pico und mit der echten Lampe geprüft; Tasten und Regler mit der neuen Fassung noch nicht von Hand.
- 2026-12-29 – Gehäuse und Bodenplatte gedruckt (Angabe des Benutzers, Passung noch nicht gemeldet). Restliche Druckteile (zwei Tastenkappen, Displayhalter) auf einer Platte: `CAD/export/kleinteile.3mf`, in Bambu Studio probeweise ohne Stützen gesliced.
- 2026-12-29 – Für die Veröffentlichung auf GitHub vorbereitet (`MootSeeker/KeyLightAir-Controller`): README mit gerenderten Bildern (`CAD/src/render.py`), Lizenzen, `.gitignore`.
- 2026-12-30 – Bedienpult zusammengebaut (Angabe des Nutzers). Regler am Gerät ausgemessen: links und rechts waren vertauscht, alle drei liefen verkehrt herum; in `main.py` korrigiert, Tests am PC und Selbsttest am Pico bestanden, aufgespielt. Linkes und mittleres Poti haben einen Fehler, den die Firmware nicht beheben kann (O-21); Endwerte je Regler (`POT_RANGES`) und ein Pull-down links als Behelf. Handtest des linken Reglers vom Nutzer bestätigt; Mitte und rechts mit dieser Fassung nicht gemeldet.
- 2026-12-30 – Projekt abgeschlossen: README, `CLAUDE.md` und Vault nachgeführt, offene Punkte als nicht weiterverfolgt markiert.

Zurück: [[00 Index]]
