# Werkzeug zum Leuchtenkatalog

Baut `amberfackel-leuchtenkatalog.pdf` aus den Ordnern der Leuchten. Kennwerte, Materiallisten, Montage, Bedienung, Hinweise, Alternativen, Abweichungen und Pläne liest das Werkzeug bei jedem Lauf frisch aus den Ordnern. Kosten- und Bauaufwandsvergleich liest `vergleich.py` aus `/mnt/project-files/vergleich/UEBERSICHT.md`. Die Kosten der LED-Module stammen aus `/mnt/project-files/kicad/modulkosten/`: Wo in den Ordnern noch die erste Schätzung steht, setzt `modulpreise` in `daten.py` die neuen Zahlen ein. Ändern sie sich, dort und in `vorspann.py` nachziehen. Von Hand gepflegt sind nur die Kurztexte und Eckdaten in `texte.py`, die Vergleichstabelle und die Seite zur Trägerplatine in `vorspann.py`, die Liste der Stromlaufpläne in `texte.py` (STROMLAUF) und die Seiten „Offene Punkte“ in `offen.py`: Ist ein Punkt gelöst oder eine Änderung bestätigt, dort streichen.

## Einrichten (einmal je neuer Umgebung)
1. `mkdir -p /home/user/kat /home/user/bilder /home/user/web /home/user/tmp` und den Inhalt von `werkzeug/` nach `/home/user/kat/`, den von `bilder/` nach `/home/user/bilder/` kopieren. Die Skripte rechnen fest mit diesen Pfaden.
2. `python3 -m venv /home/user/venv` und darin `pip install pillow numpy pikepdf pypdf`. Nur für neue Bilder zusätzlich `mitsuba==3.10 pyoidn trimesh scipy cadquery-ocp-novtk`, danach `kat/snap.py` (holt Firmware und Unterlagen) und `kat/texturen.py`.
3. Gebraucht werden außerdem google-chrome, Node mit Playwright (Pfad steht in `pdf.cjs`) und die Schriften Inter und Inter Display.

## Katalog neu bauen (rund 40 Sekunden)
`cd /home/user; venv/bin/python kat/build.py > tmp/bau.log 2>&1; cat tmp/bau.log`
Ergebnis: `/home/user/web/katalog.pdf`. Einzelne Kapitel zur Probe: `--nur obelisk --aus /home/user/web/probe.pdf`.
- Zeilen mit `PRUEFEN` nennen Eckdaten aus `texte.py`, die nicht mehr zu den Kennwerten im Ordner passen: dort berichtigen, auch in `vorspann.py` (VGL).
- `Ueberlauf`, `zu hoch`, `ohne Ziel` und `Bilder` sollen leer sein.
- `bash kat/zeig.sh web/katalog.pdf 62 6 1-24` legt eine Übersicht der Seiten nach `tmp/zeig.jpg`.

## Bilder neu rechnen
- `bash kat/step_neu.sh` holt geänderte CAD-Dateien der ganzen Leuchten und vernetzt sie neu (Liste in `tmp/neu.txt`).
- `bash kat/serie.sh NAME` rechnet den Aufmacher (3 bis 5 Minuten), `bash kat/schnitte.sh NAME` die aufgeschnittene Ansicht, `bash kat/nah.sh …` die Nahaufnahme, `kat/gruppe.py` das Titelbild mit allen Leuchten, `bash kat/glasarten.sh` die drei Oberflächen der Glassteine-Leuchte.
- Die Flamme kommt aus dem Code der Firmware (`flamme.py`). Glas und Oberflächen sind angenommen, die Bilder sind keine Fotos.

## Neue Leuchte aufnehmen
Eintrag in `texte.py` (LEUCHTEN), Zeile in `vorspann.py` (VGL), Eintrag in `offen.py` (OFFEN), CAD-Pfad in `step_neu.sh`, Einstellungen in `render.py` (LEUCHTEN).

Taster: Der Nutzer hat den Schurter MSM II 22 am 27.12.2026 um 13:37 Uhr bestätigt. Leuchten-Ordner, die das noch nicht nennen, berichtigt `tastertext` in `daten.py` beim Lesen. In `offen.py` steht unter `fest`, was der Nutzer selbst gewählt oder bestätigt hat, unter `wahl`, was noch offen ist.
