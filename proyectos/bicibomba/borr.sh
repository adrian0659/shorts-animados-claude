cd /home/user/shorts-animados-claude/proyectos/bicibomba
S=/tmp/claude-0/s/513136089095/scratchpad; EXTRA="$1"
printf '%s\n' d h i1 b1 c1 e f2 c2 i4 a3 f3 g2 f1 g1 b3 b2 i3 a2 g3 a4 a1 i2 | xargs -P 3 -I{} bash -c "python3 -W ignore escenas.py {} --todo $EXTRA > $S/z_{}.log 2>&1 || echo FALLO {}"
echo LISTO
