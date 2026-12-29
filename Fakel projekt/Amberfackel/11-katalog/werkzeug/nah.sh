#!/bin/bash
# Mehrere Laeufe nebeneinander teilen sich die Arbeit ueber tmp/lock_NAME (vor einem neuen Durchgang loeschen).
# Nahaufnahmen im Hochformat (120 x 210 mm im Katalog). Aufruf: nah.sh breite hoehe A B zusatz name...
cd /home/user; B=$1; H=$2; A=$3; BB=$4; Z=$5; shift 5
for n in "$@"; do mkdir tmp/lock_$n$Z 2>/dev/null || continue; case $n in glassaeule|lochblech|glaszylinder|falten) w="0,520,640";; produkt) w="0,500,640";; glassteine) w="0,520,640";; ecksteine) w="0,520,690";; messerblock|klein_*) w="0,110,480";; messerstein) w="0,40,640";; obelisk) w="0,190,470";; jeffart) w="0,50,560";; tischfeuer) w="0,60,600";; *) w="0,90,420";; esac
venv/bin/python kat/lauf.py $n --b $B --h $H --A $A --B $BB --hell .45 --led 2 --ev 15 --nah "$w" --aus $Z > bilder/log/nah_$n.log 2>&1 && echo "$n$Z $(date -u +%H:%M:%S)" || echo "FEHLER $n$Z"; done; echo ENDE
