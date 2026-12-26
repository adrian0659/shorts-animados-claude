cd /home/user/shorts-animados-claude/proyectos/bebedero
S=/tmp/claude-0/s/513136089095/scratchpad; EXTRA="$1"
printf '%s\n' g f1 f2 b1 h1 c1 a1 a2 h3 c2 b2 d1 i e1 h4 e2 d2 a3 h2 | xargs -P 3 -I{} bash -c "python3 -W ignore escenas.py {} --todo $EXTRA > $S/z_{}.log 2>&1 || echo FALLO {}"
echo LISTO
