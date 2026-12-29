cd /home/user
ls step/*.step | sed 's#step/##; s#.step##' | xargs -P 4 -I{} sh -c 'timeout 170 venv/bin/python kat/step2npz.py step/{}.step netze/{} 2>&1 | tail -1'
