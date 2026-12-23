"""Lista de tomas: nombre -> (segundo en que empieza, cuadros). Los cortes siguen la voz (audio/palabras.json)."""
FPS = 24; _I = [('a1', 0), ('a2', 1.75), ('a3', 3.0), ('a4', 7.42), ('b1', 9.55), ('b2', 13.0), ('c1', 17.5), ('c2', 19.85), ('c3', 21.6), ('d', 24.35), ('e', 33.1), ('f', 41.1), ('g1', 50.0), ('g2', 56.3), ('h1', 57.95), ('h2', 62.0), ('h3', 64.5), ('fin', 68.25)]
_F = [round(t*FPS) for _, t in _I]; TOMAS = {n: (_F[i]/FPS, _F[i+1]-_F[i]) for i, (n, _) in enumerate(_I[:-1])}; TOTAL = _F[-1]
