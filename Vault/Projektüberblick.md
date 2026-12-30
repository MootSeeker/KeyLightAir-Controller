# Projektüberblick

**Ziel:** Herausfinden, wie das Elgato Key Light Air funktioniert, und danach eine eigene Elektronik entwickeln, mit der die Lampe lokal am Tisch läuft.

**Status: abgeschlossen am 2026-12-30.** Das Bedienpult mit Pico W ist gebaut und funktioniert (Angabe des Nutzers). Die eigene Elektronik wird nicht weiterverfolgt; die Lampe wurde nie geöffnet, die Phasen 1 bis 6 wurden nicht begonnen. Bei einer Wiederaufnahme geht es bei Phase 0 weiter.

| Phase | Inhalt | Fertig, wenn |
| --- | --- | --- |
| 0 Recherche | Modell bestimmen, öffentliche Quellen und FCC-Innenfotos auswerten | Modell bekannt, Hypothesen in `facts.md`, Messplan steht |
| 1 Öffnen | Zerlegen ohne Beschädigung, fotografieren, Bauteile bestimmen | Beide Platinenseiten fotografiert, Hauptbausteine benannt oder als unlesbar vermerkt |
| 2 Messen | Versorgung, LED-Stränge (Spannung, Strom, Polung), Temperatur | Alle Werte, die eine Platine zerstören könnten, sind `MEASURED` |
| 3 Signale | Bus zwischen Funkmodul und LED-Ansteuerung mitschneiden, PWM vermessen | Helligkeit und Farbtemperatur lassen sich aus den Signalen erklären |
| 4 Architektur | Variante und Bedienung festlegen, Anforderungen schreiben | Entscheid des Nutzers in [[Entscheidungen]] |
| 5 Elektronik | Schaltplan, Review, Layout, Review | ERC/DRC sauber, Reviews ohne Blocker |
| 6 Aufbau | Firmware, Inbetriebnahme, Einbau | Lampe läuft am Tisch, Dauertest bestanden |

## Varianten für Phase 4 (noch nicht entschieden)
- **A: nur die Steuerung ersetzen.** Die Leistungsstufe für die LEDs bleibt, ein eigener Controller übernimmt die Signale. Beim grossen Key Light hat das jemand so gelöst (F-020 bis F-027).
- **B: ganze Platine ersetzen.** Eigene LED-Treiber direkt an den Strängen. Mehr Aufwand, dafür volle Kontrolle über Dimmung und Flimmern.

Phase 2 und 3 liefern die Grundlage. Ohne Messwerte ist beides Raten.

## Nicht-Ziele
- Firmware von Elgato verändern oder veröffentlichen
- Netzteil öffnen oder ersetzen, Arbeiten an Netzspannung

Siehe [[Offene Punkte]]. Zurück: [[00 Index]]
