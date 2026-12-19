"""Prop builders for the magic pets. Each returns a list of prop items (centre positions in studs). d = +1 faces +x, -1 faces -x."""
def B(pos, size, color, **k): return dict(shape="box", pos=list(pos), size=list(size), color=color, **k)
def EYES(x, y, z, w=0.26):
    return [B([x, y, z + w], [0.1, 0.12, 0.02], "#111111"), B([x, y, z - w], [0.1, 0.12, 0.02], "#111111")]
def FOX(x, y, z, d=1, glow=0.55, col="#9fe8ff"):
    g = dict(glow=glow) if glow else {}
    it = [B([x, y + 0.55, z], [1.1, 0.55, 0.5], col, **g), B([x + 0.62 * d, y + 0.85, z], [0.5, 0.48, 0.48], col, **g),
          B([x + 0.95 * d, y + 0.78, z], [0.26, 0.2, 0.24], "#e8fbff", **g), B([x + 1.09 * d, y + 0.8, z], [0.06, 0.08, 0.08], "#1a1a1a"),
          B([x + 0.55 * d, y + 1.2, z + 0.14], [0.14, 0.26, 0.12], col, **g), B([x + 0.55 * d, y + 1.2, z - 0.14], [0.14, 0.26, 0.12], col, **g),
          B([x - 0.75 * d, y + 0.8, z], [0.7, 0.28, 0.28], col, rotZ=-30 * d, **g), B([x - 1.08 * d, y + 1.0, z], [0.24, 0.24, 0.24], "#ffffff", **g)]
    it += [B([x + dx, y + 0.15, z + dz], [0.14, 0.32, 0.14], col, **g) for dx in (-0.4, 0.4) for dz in (-0.16, 0.16)]
    it += [B([x + 0.86 * d, y + 0.95, z + s * 0.12], [0.04, 0.1, 0.08], "#111111") for s in (-1, 1)]
    return it
def DRAGON(x, y, z, d=1, col="#4ab05a", dark="#2e7a3a"):
    it = [B([x, y + 0.6, z], [1.0, 0.6, 0.6], col), B([x, y + 0.5, z], [0.8, 0.4, 0.62], "#c8e08a"), B([x + 0.62 * d, y + 1.0, z], [0.55, 0.5, 0.5], col),
          B([x + 0.96 * d, y + 0.92, z], [0.32, 0.26, 0.36], col), B([x + 1.1 * d, y + 0.98, z + 0.1], [0.04, 0.05, 0.05], "#1a1a1a"), B([x + 1.1 * d, y + 0.98, z - 0.1], [0.04, 0.05, 0.05], "#1a1a1a"),
          B([x + 0.55 * d, y + 1.35, z + 0.15], [0.1, 0.24, 0.1], "#e8d8a0"), B([x + 0.55 * d, y + 1.35, z - 0.15], [0.1, 0.24, 0.1], "#e8d8a0"),
          B([x - 0.1 * d, y + 1.05, z + 0.5], [0.7, 0.06, 0.55], dark, rotX=-30), B([x - 0.1 * d, y + 1.05, z - 0.5], [0.7, 0.06, 0.55], dark, rotX=30),
          B([x - 0.75 * d, y + 0.55, z], [0.7, 0.24, 0.24], col, rotZ=20 * d), B([x - 1.1 * d, y + 0.7, z], [0.22, 0.22, 0.1], dark)]
    it += [B([x + dx, y + 0.17, z + dz], [0.18, 0.34, 0.18], col) for dx in (-0.3, 0.3) for dz in (-0.2, 0.2)]
    it += [B([x + 0.8 * d, y + 1.1, z + s * 0.2], [0.04, 0.1, 0.08], "#111111") for s in (-1, 1)]
    return it
def PHOENIX(x, y, z, d=1, glow=0.55, flap=0):
    g = dict(glow=glow)
    w = 25 + flap
    return [B([x, y, z], [0.5, 0.38, 0.34], "#ff8a2a", **g), B([x + 0.3 * d, y + 0.2, z], [0.3, 0.3, 0.3], "#ffb84a", **g), B([x + 0.5 * d, y + 0.17, z], [0.14, 0.08, 0.1], "#ffe08a", **g),
            B([x + 0.38 * d, y + 0.26, z + 0.12], [0.05, 0.07, 0.04], "#111111"), B([x + 0.38 * d, y + 0.26, z - 0.12], [0.05, 0.07, 0.04], "#111111"),
            B([x + 0.28 * d, y + 0.44, z], [0.1, 0.22, 0.06], "#ff5a2a", **g),
            B([x - 0.05 * d, y + 0.16, z + 0.42], [0.42, 0.05, 0.6], "#ff5a2a", rotX=-w, **g), B([x - 0.05 * d, y + 0.16, z - 0.42], [0.42, 0.05, 0.6], "#ff5a2a", rotX=w, **g),
            B([x - 0.42 * d, y - 0.02, z], [0.5, 0.06, 0.22], "#ffcc3a", rotZ=-20 * d, **g), B([x - 0.5 * d, y - 0.12, z], [0.5, 0.06, 0.16], "#ff7a2a", rotZ=-35 * d, **g)]
def EGG(x, y, z, warm=0.0, crack=False):
    it = [dict(shape="cyl", pos=[x, y + 0.07, z], size=[0.26, 0.14], color="#8a8a90"), dict(shape="cyl", pos=[x, y + 0.34, z], size=[0.38, 0.42], color="#8a8a90"),
          dict(shape="cyl", pos=[x, y + 0.66, z], size=[0.31, 0.24], color="#8a8a90"), dict(shape="cyl", pos=[x, y + 0.86, z], size=[0.2, 0.16], color="#8a8a90"),
          B([x + 0.1, y + 0.45, z + 0.35], [0.26, 0.2, 0.04], "#ff8a2a" if warm else "#5a5a60", **({"glow": warm} if warm else {}))]
    if crack:
        it += [B([x - 0.1, y + 0.6, z + 0.36], [0.4, 0.04, 0.02], "#2a1a10", rotZ=25), B([x + 0.12, y + 0.52, z + 0.36], [0.3, 0.04, 0.02], "#2a1a10", rotZ=-30)]
    return it

def SCALE(items, s, anchor):
    """grow a pet by s around its anchor point [x, y, z] (its feet)"""
    out = []
    for it in items:
        it = dict(it); it["pos"] = [anchor[i] + (it["pos"][i] - anchor[i]) * s for i in range(3)]
        it["size"] = [v * s for v in it["size"]]; out.append(it)
    return out
def fox(x, y, z, d=1, s=1.5, **k): return SCALE(FOX(x, y, z, d, **k), s, [x, y, z])
def dragon(x, y, z, d=1, s=1.5, **k): return SCALE(DRAGON(x, y, z, d, **k), s, [x, y, z])
def phoenix(x, y, z, d=1, s=1.3, **k): return SCALE(PHOENIX(x, y, z, d, **k), s, [x, y, z])
def egg(x, y, z, s=1.0, **k): return SCALE(EGG(x, y, z, **k), s, [x, y, z])
