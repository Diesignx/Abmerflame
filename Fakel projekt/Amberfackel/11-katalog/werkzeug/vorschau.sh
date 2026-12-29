#!/bin/bash
# kleine Vorschaubilder aller Leuchten, zwei gleichzeitig
cd /home/user; ls -d ${@:-glassaeule lochblech produkt glaszylinder glassteine falten ecksteine jeffart tischfeuer klein_edelstahl klein_rost klein_alu klein_chrom obelisk} >/dev/null 2>&1
printf '%s\n' ${@:-glassaeule lochblech produkt glaszylinder glassteine falten ecksteine jeffart tischfeuer klein_edelstahl klein_rost klein_alu klein_chrom obelisk} | DRJIT_THREADS=2 xargs -P 2 -I{} sh -c 'venv/bin/python kat/lauf.py {} --b 744 --A 64 --B 16 --aus _v --hell ${HELL:-.16} --led 2 --ev ${EV:-17} > tmp/v_{}.log 2>&1 || echo FEHLER {}'
