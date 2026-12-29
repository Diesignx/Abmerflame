#!/bin/bash
cd /home/user; run(){ n=$1; shift; DRJIT_THREADS=2 nice -n 3 venv/bin/python kat/schnitt.py $n --px 2000 --spp 96 "$@" > bilder/log/schnitt_$n.log 2>&1 && echo "$n ok $(date -u +%H:%M:%S)" || echo "FEHLER $n"; }
[ $# -gt 0 ] && { W=" $* "; } || W=" alle "
w(){ [[ "$W" == " alle " || "$W" == *" $1 "* ]]; }
w glassaeule && run glassaeule; w lochblech && run lochblech; w produkt && run produkt --dreh 90; w glaszylinder && run glaszylinder --dreh 35; w glassteine && run glassteine --dreh 90
w falten && run falten --dreh 30; w ecksteine && run ecksteine; w jeffart && run jeffart; w tischfeuer && run tischfeuer; w klein_edelstahl && run klein_edelstahl; w obelisk && run obelisk; w messerblock && run messerblock --dreh 90; w messerstein && run messerstein --dreh 90
echo ENDE
