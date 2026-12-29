#!/bin/bash
# Aufmacher in voller Groesse, einer nach dem anderen. Aufruf: serie.sh name...
cd /home/user; mkdir -p bilder/log
for n in "$@"; do venv/bin/python kat/lauf.py $n --b 2480 --A 192 --B 32 --hell .45 --led 2 --ev 15 > bilder/log/$n.log 2>&1 && echo "$n $(date -u +%H:%M:%S)" || echo "FEHLER $n"; done
echo ENDE
