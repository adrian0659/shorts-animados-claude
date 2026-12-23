cd /home/user/shorts-animados-claude/proyectos/desgranador
seq 0 2 | xargs -P 3 -I{} bash -c "python3 -W ignore prueba.py --todo --parte {}/3 > /tmp/claude-0/s/925944787450/scratchpad/p_{}.log 2>&1 || echo FALLO {}"
echo LISTO
