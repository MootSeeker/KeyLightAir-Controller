# Offene Punkte

> Projekt am 2026-12-30 abgeschlossen. Punkte ohne Haken wurden **nicht erledigt**, sondern werden nicht weiterverfolgt. O-21 ist ein bekannter Mangel am Prototyp.

## Vom Nutzer
- [x] **O-01 Modell** (2026-12-23): eigenes Netzteil, also das ursprüngliche Key Light Air (F-008). Modellnummer am Typenschild: siehe O-11.
- [ ] **O-02 Was heisst «lokal»?** Bedienelemente an Lampe oder Tisch ohne Netzwerk, Steuerung im eigenen Netz ohne Cloud, oder beides? Entscheidet über Controller und Funk.
- [x] **O-03 Messgeräte** (2026-12-23): nur ein Multimeter. Folgen siehe O-13.

## Phase 0
- [x] O-10 FCC-Fotos ausgewertet (2026-12-23): `Docs/reverse-engineering/board.md`, F-030 bis F-038
- [ ] O-11 Typenschilder: Modellnummer 20LAB9901 **bestätigt** (2026-12-23, F-009). Offen: Ausgang und Polung am Netzteil (erwartet 13 V / 2 A, F-001)
- [x] O-12 Messplan geschrieben (2026-12-23): `Docs/reverse-engineering/measurement-plan.md`. Nach den FCC-Fotos konkretisiert; vor Block B mit unserer Platine vergleichen.
- [ ] **O-13 Signale mitschneiden geht mit dem Multimeter nicht.** Falls U2 ein PCA9635 ist, braucht Variante A das wohl auch nicht, weil der Baustein dokumentiert ist. Vor einem Kauf F-032 klären.
- [ ] **O-16 F-032 und F-034 am eigenen Gerät beweisen** (PCA9635, Strombegrenzung nur über Widerstände).
- [ ] O-14 Multimeter: Modell, Strombereich, Frequenz- und Temperaturmessung?
- [ ] O-15 Block A messen: M-02 und M-04 erledigt (2026-12-23, Nutzer: «Funktioniert alles»), M-03 im erwarteten Bereich, Plus innen (F-010, genauer Wert fehlt); offen M-01 (Strom laut Etikett), M-05 (nicht nötig zum Öffnen)
- [x] O-17 HTTP-Schnittstelle lesend geprüft (2026-12-29): antwortet über das eigene WLAN der Lampe, Firmware 1.0.3 (F-040 bis F-044)
- [x] O-18 Helligkeit über die Schnittstelle setzen (2026-12-29): 10 bis 100 % funktioniert (F-045); damit lassen sich beim Messen feste Werte einstellen
- [x] O-19 Farbtemperatur sowie Ein/Aus über die Schnittstelle setzen (2026-12-29): funktioniert (F-046 bis F-048)
- [ ] **O-20 Masse für das Gehäuse:** Stange, Potis, Drehknöpfe, Taster und Display vom Nutzer gemessen und übernommen (2026-12-29). Höhe des Potikörpers mit Lötfahnen höchstens 11 mm, Gehäuse passt. Offen: Durchmesser des Potikörpers, genauer Eckradius; Liste in `CAD/README.md`
- [ ] **O-21 Zwei Potis des Bedienpults liefern kein brauchbares Signal** (gemessen am 2026-12-30 mit dem ADC des Pico, 100 % = 3,3 V):
  - Links (GP28): sauber von 100 % bis etwa 27 %, danach springt der Wert zwischen 10 und 54 %. Das sieht nach einem offenen Schleifer aus, der Brummen aufnimmt; beim Zurückdrehen ist der Kontakt wieder da.
  - Mitte (GP27): ganz links 97 bis 100 %, ¼ 97 %, halb 96 %, ¾ 86 %, ganz rechts 9,5 %, dazwischen Sprünge.
  - Rechts (GP26): in Ordnung (100 / 53 / 0 %).
  - Zweite Messung am selben Tag: gleiches Bild (Mitte halb 96 %, ganz rechts 9 %; links wieder offen nach etwa 70 % des Wegs).
  - Behelf in der Firmware: Der linke Regler erreicht 100 % schon vor der offenen Stelle, ein Pull-down hält ihn danach dort (Handtest am 2026-12-30, Nutzer: «bleibt ruhig» bis zum rechten Anschlag). Nebenwirkung: Verliert der linke Schleifer anderswo den Kontakt, geht die Lampe auf 100 %. Der mittlere erreicht beide Enden, regelt aber fast nur im letzten Viertel.
  - Auf dem Pad noch nicht aufgespielt: letzte Korrektur aus der Firmware-Prüfung (`POT_RANGES` Mitte ab 2500 statt 0, damit links immer 2900 K erreicht werden). Pad war nicht angeschlossen; Befehl in `tools/pico-panel/README.md`, Setup Punkt 3.
  - Ursache offen (Poti, Lötstelle oder Litze). Nächster Schritt: stromlos mit dem Multimeter messen, dann ersetzen oder nachlöten.

## Risiken
- Das WLAN der Lampe ist im jetzigen Zustand offen: Wer in Reichweite ist, kann sie steuern (F-040, F-042).
- Nur eine Lampe vorhanden: eine Beschädigung beendet das Projekt.
- Das Air kann anders aufgebaut sein als das grosse Key Light. F-020 bis F-028 sind nur Hypothesen, F-030 bis F-038 gelten für ein Prüfmuster.
- Kein anderes Netzteil verwenden: Der LED-Strom hängt vermutlich direkt von den 13 V ab (F-034).
- Verbrennungsgefahr an den 5-W-Widerständen bei offener Lampe.
- Platinen-Revisionen können sich unterscheiden.

Zurück: [[00 Index]]
