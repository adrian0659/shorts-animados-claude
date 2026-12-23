#!/bin/bash
# render por tandas, 3 a la vez; retoma donde quedo.  bash borr.sh "--borrador --muestras 3 --escala 28"  |  bash borr.sh ""
cd "$(dirname "$0")"; mkdir -p salida; export OP="$1"
python3 -c "from tomas import TOMAS as T; print('\n'.join(sorted(T, key=lambda k: -T[k][1])))" | xargs -P 3 -I{} bash -c 'python3 -W ignore escenas.py {} --todo $OP > salida/log_{}.txt 2>&1 || echo FALLO {}'
echo LISTO
