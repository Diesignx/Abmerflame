# Amberfackel: Projektordner

Stand: 27.12.2026, 15:47 Uhr, mit Firmware 0.6, acht Stromlaufplänen, der Trägerplatine für das ESP32-Board, dem Leuchtenkatalog und dem Vergleich aller Leuchten. Alle bisher erstellten Dateien, zum Mitnehmen und Weiterarbeiten auf einem anderen PC. Seit dem 27.12.2026, 15:20 Uhr wird auf deinen Wunsch nichts Neues mehr gerechnet: Was offen oder nicht neu gerechnet ist, steht unten im Abschnitt „Iststand“.

**Alles hier ist Entwurf. Nichts ist gebaut oder an echter Hardware gemessen. Vor dem Bau soll eine fachkundige Person den Entwurf prüfen, vor allem Standfestigkeit, Glas und Netzanschluss.**

## Ordner

| Ordner | Inhalt | Zum Einstieg öffnen |
|---|---|---|
| `01-konzept` | **Anleitung zum Löten, Verkabeln und Einrichten** (`anleitung-loeten-verkabeln-einrichten.pdf`), Hardware-Konzept, Prüfbericht, VDE-Prüfung, Standardteile, Vergleich der Leuchten nach Bauaufwand und Kosten (`vergleich-bauaufwand-und-kosten.pdf`), Datenblatt, Vorlagen, Projektstand | `projektstand.md` |
| `02-platine-kicad` | LED-Modul als KiCad-Projekt in drei Varianten mit Fertigungsdaten, Prüfprotokoll, den Daten für eine Lotpastenschablone (`3D-Flamme KiCad/Schablone`) und Erzeuger-Skripten (`3D-Flamme KiCad`, `generator`). Dazu die Trägerplatine 0.1 für das ESP32-Board als KiCad-Projekt mit Schaltplan, Stückliste, Fertigungsdaten, Prüfprotokoll und Werkzeug (`3D-Flamme Traegerplatine`) und eine Kostenrechnung für die LED-Module (`modulkosten`): bestücken lassen oder selbst löten, für ein bis neun Module. Sie ist eine Schätzung, kein Angebot | `3D-Flamme KiCad/Variante A/flammen-modul.kicad_pro`, für die Trägerplatine `3D-Flamme Traegerplatine/LIESMICH.md`, für die Kosten `modulkosten/LIESMICH.md` |
| `03-firmware` | Firmware 0.6: Quelltext, fertige .bin-Dateien für ein bis neun Module, Tests, Netz mit Trainingsdaten, Bauwerkzeuge | `3D-Flamme Firmware/LIESMICH.md` |
| `04-lampenmodelle` | Vorläufer der Glasstein-Lampe als 3D-Modell in zwei Aufbauten, mit STEP, STL, Ansichten und Quelldateien | `glassteine-hohl/ansichten.png` |
| `05-simulationen` | Frühe Simulationen der Flamme: Vorschau, Entzünden und Vergleich hinter Rauchgläsern | die .png- und .mp4-Dateien |
| `06-produkt-glasbausteine` | Kompletter Bauordner der Glasbaustein-Lampe: Software, Bauteile mit CAD und Stromlaufplan, Aufbau, Materialliste, Montage, Installation, Simulationen | `LIESMICH.md` |
| `07-videos` | Die sieben Feuervideos, aus denen das Netz gelernt hat oder die geprüft wurden | |
| `08-archiv` | Ältere Versionen von Firmware, Platine und Stromlaufplan. Nicht mehr verwenden | |
| `09-stromlaufplan` | Acht Stromlaufpläne (Glassäule, Tischfeuer, Glasbausteine, Obelisk, gefaltete Hülle, Eck-Glasbausteine, Messerblock mit Glasrohr, Messerblock mit Glassteinen) als PDF und KiCad-Projekt, Stand 8:15 Uhr. Die Pläne des glatten Glaszylinders und der Glasstein-Lampe liegen in deren Lampenordnern | `LIESMICH.md` |
| `10-weitere-lampen` | Je ein Ordner für die übrigen Lampen: große Glassäule, Lochblech, glatter Glaszylinder, Glassteine mit Natursteinfuß, Eck-Glasbausteine, gefaltete Hülle, Tischfeuer, kleine Glassäule, Jeffart-Tischleuchte, zwei Tischleuchten mit Messerblock als Fuß, Obelisk | `LIESMICH.md` |
| `11-katalog` | Leuchtenkatalog als PDF, Stand 27.12.2026, 15:33 Uhr: vorn der Vergleich nach Kosten und Bauaufwand und die offenen Punkte aller Leuchten, dann je Leuchte ein Kapitel aus Bildern, Kennwerten, offenen Punkten, Zeichnung, Verdrahtungsplan, Materialliste, Montage und Hinweisen, im Anhang die Stromlaufpläne. Dazu die gerechneten Bilder in voller Größe und die Skripte, die den Katalog neu bauen | `amberfackel-leuchtenkatalog.pdf` |
| `12-vergleich` | Vergleich aller dreizehn Leuchten nach Bauaufwand und Kosten als Text, mit dem Skript, das die Kosten zusammenrechnet. Dasselbe liegt als PDF und Word-Datei in `01-konzept` | `UEBERSICHT.md` |

`dateiliste.txt` nennt jede Datei mit Prüfsumme.

Die Lampenordner enthalten jeweils alles zu dieser einen Lampe: Firmware-Datei, Unterlagen der Platine, Stromlaufplan, CAD, Materialliste, Montage und Simulationen. Die Tabelle „Wo steht was“ im `LIESMICH.md` der Lampe zeigt den Weg. Der Stand jeder Lampe steht in `10-weitere-lampen/LIESMICH.md`.

## Auf einen anderen PC übertragen

1. Den ganzen Ordner `Amberfackel` auf den Wechselträger kopieren. Formatierung exFAT, dann lesen ihn Mac und Windows.
2. Auf dem anderen PC den Ordner **auf die Festplatte kopieren** und dort arbeiten, nicht direkt auf dem Stick. KiCad legt neben dem Projekt eigene Dateien an.
3. Am besten nur an einem Rechner zur Zeit ändern. Beim Zurückkopieren sonst nicht ganze Ordner überschreiben.

Unter Windows einen kurzen Pfad wählen, zum Beispiel `C:\Amberfackel`.

## Programme

| Wofür | Programm | Hinweis |
|---|---|---|
| Platinen (LED-Modul, Trägerplatine) | KiCad ab Version 9 | Symbole und Lötmuster der Sonderteile liegen im Projekt. Geprüft mit 9.0.9. Einmal mit KiCad 10 gespeicherte Dateien lassen sich mit 9 nicht mehr öffnen, daher auf beiden Rechnern dieselbe Version nehmen. |
| 3D-Modelle ansehen und ändern | FreeCAD, Fusion oder ein anderes CAD mit STEP | STL zeigen auch die Mac-Vorschau und Windows-Programme wie 3D-Viewer |
| Firmware aufspielen | Chrome oder Edge | Anleitung in `03-firmware`. Braucht Internet. |
| Firmware ändern | ESP-IDF 5.3 (gebaut mit 5.3.2) | |
| Netz neu trainieren | Python 3 mit numpy | Videos umrechnen: zusätzlich Pillow und ffmpeg |
| Platinen per Skript neu erzeugen | Docker mit `kicad/kicad:9.0`, Python 3 mit shapely, für die Trägerplatine zusätzlich numpy, scipy und matplotlib sowie zip, unzip und pdftoppm | nur nötig, wenn das Gitter des LED-Moduls neu berechnet oder die Trägerplatine geändert werden soll. Der Ablauf für die Trägerplatine steht in `02-platine-kicad/3D-Flamme Traegerplatine/werkzeug/LIESMICH.md` |
| Kosten der LED-Module neu rechnen | Python 3 | `02-platine-kicad/modulkosten/modulkosten.py`, braucht keine Zusatzpakete. Neue Preise werden oben im Programm eingetragen |
| Lotpastenschablone neu erzeugen oder prüfen | Python 3 mit shapely, reportlab und pypdfium2, dazu die Schrift DejaVu Sans | braucht kein KiCad. Anleitung in `02-platine-kicad/generator/schablone/LIESMICH.md` |
| Lichtsimulation neu rechnen | Python 3 mit mitsuba, numpy, Pillow, dazu ffmpeg | |
| Katalog neu bauen | Python 3 mit Pillow, numpy, pikepdf und pypdf, dazu Google Chrome, Node mit Playwright und die Schriften Inter und Inter Display | Anleitung in `11-katalog/werkzeug/LIESMICH.md`. Für neue Bilder nennt sie weitere Pakete |

## Was sich nicht einfach mitnehmen lässt

- **Bewegliche 3D-Modelle:** Drehen, Flamme abspielen und Montageschritte laufen nur im Browser mit Internet und deinem Claude-Zugang. Die Links stehen im `LIESMICH.md` der jeweiligen Lampe und in `10-weitere-lampen/ORDNERGLIEDERUNG.md`. Offline bleiben STEP, STL und Bilder.
- **Skripte:** Die Dateien `.py` und `.sh`, zum Beispiel in den Ordnern `generator`, `werkzeuge`, `werkzeug` und `quellen`, enthalten feste Pfade wie `/tmp/k`, `/tmp/fw` oder `/home/user/kat`. Vor dem Start dort anpassen. Auf einem anderen PC sind sie nicht getestet. Für KiCad, die Firmware und die 3D-Dateien werden sie nicht gebraucht.

Die Anleitung kann online weiter geändert werden: https://claude.ai/artifact/Q3eKBa8a6v7Gt75D1PdK6i

## Iststand: was offen oder nicht neu gerechnet ist

Am 27.12.2026 um 15:20 Uhr hast du geschrieben: „bitte keine neuen berechnungen mehr beginnen nur den iststand in der doku festhalten“. Danach sind nur noch Texte nachgetragen worden, und der Katalog ist aus den Ordnern neu zusammengestellt. So steht es in den Ordnern, die sich seitdem geändert haben: Tischfeuer, Jeffart-Tischleuchte, kleine Glassäule, Stromlaufplan und Katalog. Fertig abgelegt wurde außerdem die Lotpastenschablone, die du um 14:54 Uhr gewünscht hattest. Gebaut, bestellt oder gemessen ist nichts.

Die folgenden Punkte nennen, wo die Unterlagen nicht auf demselben Stand sind. Je Leuchte steht das als Tabelle in `10-weitere-lampen/LIESMICH.md` unter „Iststand je Leuchte“.

- **Stromlaufplan:** Ausgabe 1.8 von 8:15 Uhr. Danach kamen zwei Nachträge, beide nur in `09-stromlaufplan/LIESMICH.md`: um 13:51 Uhr der bestätigte Taster, um 15:23 Uhr die Brücke am Schutzleiter. Plansatz 2 (Tischfeuer, kleine Glassäule, Jeffart-Tischleuchte) steht weiter in Revision 1.4 und zeigt die Ader zur Brücke nicht. Er ist dafür nicht neu gezeichnet und nicht neu geprüft, eine Ausgabe 1.9 gibt es nicht. Die Ader steht im Nachtrag und in den Verdrahtungsplänen der drei Lampenordner.
- **VDE-Prüfung** (`01-konzept/vde-pruefung-stromlaufplan.pdf`): Sie bezieht sich auf Ausgabe 1.8 des Stromlaufplans. Deine Wahl zur Brücke ist eingetragen. Die Ausführung, wie die Lampenordner sie zeichnen, ist dort nicht geprüft. Offen für die Elektrofachkraft nennt der Bericht dazu vier Ringkabelschuhe auf einem Bolzen M4 und die Dauer des Kontakts auf blankem Aluminium. Insgesamt entscheidet die Elektrofachkraft neun Punkte, sie stehen im Abschnitt „Offene Entscheidungen“.
- **Brücke am Schutzleiter:** Für Tischfeuer, Jeffart-Tischleuchte und kleine Glassäule hast du am 27.12.2026 um 14:10 Uhr „Nur Brücke an den Schutzleiter“ gewählt. Eingezeichnet ist das in den Ordnern aller drei Leuchten. Die Ausführung (Lasche an der Brücke mit eigenem Erdungsbolzen) stammt aus den Chats der Leuchten, eigens bestätigt hast du sie nicht. Nach dem Umbau neu gerechnet sind die Stoßversuche: Tischfeuer um 14:40 Uhr, Jeffart-Tischleuchte um 14:50 Uhr, kleine Glassäule gegen 15:15 Uhr. Nicht neu gerechnet ist die Wärme der kleinen Glassäule, ihre Zahlen gelten für den Stand davor. Beim Tischfeuer berührt der Umbau die Wärmeabschätzung laut Ordner nicht. Für die Jeffart-Tischleuchte gibt es nur einen Überschlag von Hand, eine Wärmerechnung ist nicht begonnen. Nicht noch einmal durchgesehen ist die Änderung an der Brücke in der Jeffart-Tischleuchte und in der kleinen Glassäule, so steht es in ihren Ordnern. Beim Tischfeuer galt die Sicherheitsdurchsicht dem Entwurf mit Wippschalter und Trennplatte, also dem Stand vor dem Umbau. Die enge Kabeleinführung ist nach deiner Wahl nicht umgebaut und bleibt gemeldeter Punkt.
- **Taster:** Den Schurter MSM II 22 mit Leuchtring hast du am 27.12.2026 um 13:37 Uhr bestätigt. Vermerkt ist das im Stromlaufplan, in der VDE-Prüfung, im Katalog und in den Lampenordnern `obelisk-leuchte-klein`, `stehlampe-tischfeuer`, `tischleuchte-glassaeule` und `tischleuchte-jeffart-glasstein`. Diese Lampenordner nennen denselben Taster noch ohne deine Bestätigung, das ist der Stand davor: `stehlampe-ecksteine`, `stehlampe-faltenhuelle`, `stehlampe-glassaeule`, `stehlampe-glassteine`, `stehlampe-glaszylinder`, `stehlampe-lochblech`, `tischleuchte-messerblock`, `tischleuchte-messerblock-glassteine`. Die Glasbaustein-Lampe in `06-produkt-glasbausteine` hat einen eigenen Taster (16 mm, ohne Leuchtring).
- **Beschreibung des Stromlaufplans in den Lampenordnern:** Die Pläne selbst (PDF) sind in allen Lampenordnern dieselben wie in `09-stromlaufplan`. Die Kopie der Beschreibung (`LIESMICH-stromlaufplan.md`) hat beide Nachträge in `stehlampe-tischfeuer`, `tischleuchte-glassaeule` und `tischleuchte-jeffart-glasstein`. Ohne den Nachtrag von 15:23 Uhr: `obelisk-leuchte-klein`. Ohne beide Nachträge: `06-produkt-glasbausteine`, `stehlampe-ecksteine`, `stehlampe-faltenhuelle`, `stehlampe-glassaeule`, `stehlampe-lochblech`, `tischleuchte-messerblock`, `tischleuchte-messerblock-glassteine`. Eigene Pläne ohne diese Beschreibung haben `stehlampe-glassteine` und `stehlampe-glaszylinder`. Es gilt `09-stromlaufplan/LIESMICH.md`.
- **Firmware:** Version 0.6 liegt in `03-firmware`. Diese Lampenordner enthalten noch die Dateien der Version 0.5: `06-produkt-glasbausteine`, `stehlampe-glaszylinder`, `tischleuchte-glassaeule`. Was sich geändert hat, steht in `03-firmware/3D-Flamme Firmware/LIESMICH.md` unter „Änderungen in 0.6“.
- **Kosten der LED-Module:** In allen Lampenordnern steht noch die erste Schätzung vom 26.12.2026 (ein Testmodul 180 bis 285 €, neun Module 600 bis 820 €), meist in der Materialliste. Wo die Zahlen abweichen, gilt die neue Rechnung in `02-platine-kicad/modulkosten/LIESMICH.md`. Katalog und Vergleich rechnen schon damit.
- **Angebot für die Bestückung der LED-Module:** Ein Angebot gibt es nicht, die Kostenrechnung in `02-platine-kicad/modulkosten` ist eine Schätzung von 8:35 Uhr. Du hast am 27.12.2026 um 15:16 Uhr gewählt, die Gerber-Datei im Preisrechner von JLCPCB selbst auszuwählen. Im Ordner ist dazu noch nichts eingetragen. Danach wird nur der Preis abgelesen und eingetragen, bestellt wird nichts.
- **Katalog:** 384 Seiten, Stand 27.12.2026, 15:33 Uhr. Er hält laut seinem `LIESMICH.md` den Iststand der Ordner fest, neu gerechnet ist dafür nichts. Er nennt den bestätigten Taster, die Brücke am Schutzleiter und die Gesamtpreise des Vergleichs, dazu den Hinweis, dass der Stromlaufplan die Ader zur Brücke nicht zeigt. Wo der Katalog von einem Lampenordner abweicht, gilt der Lampenordner.
- **Trägerplatine:** Sie liegt als Version 0.1 in `02-platine-kicad`. Die Leuchten sind in ihren Ordnern weiter mit Handverdrahtung gezeichnet. Ob sie auf die Platine umgestellt werden, hast du noch nicht entschieden. Einen Stromlaufplan mit der Platine gibt es noch nicht.
- **Lotpastenschablone:** Die Daten für das LED-Modul liegen je Variante in `02-platine-kicad/3D-Flamme KiCad/Schablone` (Gerber, Zeichnung 1:1, DXF). Die Prüfung der Dateien hat alle 44 Punkte bestanden. Bestellt, gefertigt oder gedruckt ist nichts.
- **Offene Punkte je Leuchte:** Alle dreizehn Leuchten sind ausgearbeitet. Was vor dem Bau noch offen ist und welche Änderungen du noch nicht bestätigt hast, steht je Leuchte in `HINWEISE.md` und `ABWEICHUNGEN.md`, gesammelt vorn im Katalog und im Vergleich (`01-konzept/vergleich-bauaufwand-und-kosten.pdf`, Abschnitt „Vor dem Bau noch offen“). Wenn du dort etwas entscheidest, ändern sich die betroffenen Ordner noch einmal, spätere Änderungen fehlen hier.
