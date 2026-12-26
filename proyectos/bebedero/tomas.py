"""Tomas: nombre -> (inicio en segundos, cuadros). Cortes pegados a la voz."""
FPS = 24
_C = [('a1', 0), ('a2', 4.25), ('a3', 8.33), ('b1', 9.625), ('b2', 15.46), ('c1', 19.29), ('c2', 24.0), ('d1', 27.875), ('d2', 31.46), ('e1', 33.42), ('e2', 37.67), ('f1', 40.04), ('f2', 46.04), ('g', 51.625), ('h1', 56.46), ('h2', 58.92), ('h3', 60.21), ('h4', 63.625), ('i', 66.5), ('', 69.75)]
_F = [round(t*FPS) for _, t in _C]; TOMAS = {k: (_F[i]/FPS, _F[i+1]-_F[i]) for i, (k, _) in enumerate(_C[:-1])}; TOTAL = _F[-1]
