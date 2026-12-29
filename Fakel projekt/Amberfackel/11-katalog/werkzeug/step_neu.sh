#!/bin/bash
# STEP-Dateien der Leuchten holen, wenn sie sich geaendert haben, und neu vernetzen
P=/mnt/project-files; cd /home/user; mkdir -p step netze; : > tmp/neu.txt
hol(){ q="$P/$2"; [ -f "$q" ] || { echo "FEHLT $q"; return; }; if ! cmp -s "$q" step/$1.step; then cp "$q" step/$1.step; echo "$1" >> tmp/neu.txt; fi; }
hol glassaeule stehlampe-glassaeule/02-bauteile/mechanik/step/glassaeule-gesamt.step
hol lochblech stehlampe-lochblech/02-bauteile/mechanik/step/lochblech-lampe-gesamt.step
hol produkt stehlampe-produkt/02-bauteile/mechanik/step/stehlampe-gesamt.step
hol glaszylinder stehlampe-glaszylinder/02-bauteile/mechanik/step/stehlampe-glaszylinder-gesamt.step
hol jeffart tischleuchte-jeffart-glasstein/02-bauteile/mechanik/step/tischleuchte-gesamt.step
hol glassteine stehlampe-glassteine/02-bauteile/mechanik/step/glasstein-lampe-gesamt.step
hol falten stehlampe-faltenhuelle/02-bauteile/mechanik/step/faltenlampe-gesamt.step
hol ecksteine stehlampe-ecksteine/02-bauteile/mechanik/step/eckstein-lampe-gesamt.step
hol tischfeuer stehlampe-tischfeuer/02-bauteile/mechanik/step/tischfeuer-gesamt.step
hol klein_edelstahl tischleuchte-glassaeule/02-bauteile/mechanik/step/edelstahl-geschliffen-und-verchromt/glassaeule-klein-gesamt.step
hol klein_rost tischleuchte-glassaeule/02-bauteile/mechanik/step/korrodierter-stahl/glassaeule-klein-gesamt.step
hol klein_alu tischleuchte-glassaeule/02-bauteile/mechanik/step/aluminium-geschliffen/glassaeule-klein-gesamt.step
hol messerblock tischleuchte-messerblock/02-bauteile/mechanik/step/tischleuchte-messerblock-gesamt.step
hol obelisk obelisk-leuchte-klein/02-bauteile/mechanik/step/obelisk-leuchte-mit-spitze-aluminium.step
g=$(ls $P/tischleuchte-messerblock-glassteine/02-bauteile/mechanik/step/*gesamt*.step 2>/dev/null | head -1); [ -n "$g" ] && hol messerstein "${g#$P/}"
echo "geaendert: $(tr '\n' ' ' < tmp/neu.txt)"
xargs -a tmp/neu.txt -r -P 4 -I{} sh -c 'timeout 170 venv/bin/python kat/step2npz.py step/{}.step netze/{} 2>&1 | tail -1'
