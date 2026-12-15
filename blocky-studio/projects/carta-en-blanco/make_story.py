"""Writes story.json for 'En este pueblo todos tienen novia excepto yo'. One line per shot, cued on the word it starts on.
usage: python projects/carta-en-blanco/make_story.py   (run from the studio folder)"""
import json, os, math

HERE = os.path.dirname(os.path.abspath(__file__))
W = json.load(open(os.path.join(HERE, "words.json"), encoding="utf-8"))["words"]
fr = lambda i: round(W[i]["t"] * 30)
shots = []

# ---------------------------------------------------------------- looks
BLUE_SKY = {"top": "#4f86d8", "horizon": "#b4d2f4", "gradientHeight": 0.5, "haze": "#e2edf9", "hazeHeight": 0.06, "cloudLight": "#ffffff", "cloudDark": "#aebcd8", "cloudCover": 0.36, "cloudScale": 1.3, "cloudSeed": 5}
DAY = {"sky": BLUE_SKY, "fog": {"color": "#cfdcf2", "density": 0.0035},
       "lights": {"hemi": {"sky": "#dfe6ff", "ground": "#9a948c", "intensity": 0.95}, "key": {"color": "#fff0d8", "intensity": 3.2, "from": [0.55, 0.62, 0.6], "shadow": True}},
       "post": {"toneMapping": "none", "exposure": 1.0, "bloom": {"strength": 0.3, "radius": 0.6, "threshold": 0.9}, "ao": {"radius": 1.2, "intensity": 1.0}, "grade": {"saturation": 1.05, "contrast": 1.0, "lift": [0, 0, 0], "gain": [1, 1, 1], "gamma": 1, "vignette": 0}}}
STORM_SKY = {"top": "#3a4250", "horizon": "#6e7884", "gradientHeight": 0.5, "haze": "#7c8692", "hazeHeight": 0.1, "cloudLight": "#9aa4b0", "cloudDark": "#2e3440", "cloudCover": 0.85, "cloudScale": 1.1, "cloudSeed": 8}
STORM = {"sky": STORM_SKY, "fog": {"color": "#7a8694", "density": 0.006},
         "lights": {"hemi": {"sky": "#b8c4d4", "ground": "#4a4e54", "intensity": 2.2}, "key": {"color": "#e4ecf8", "intensity": 2.3, "from": [0.4, 0.7, 0.7], "shadow": True}}}
LATE_SKY = {"top": "#5a7ab8", "horizon": "#f0c8a0", "gradientHeight": 0.55, "haze": "#f2d2b4", "hazeHeight": 0.07, "cloudLight": "#ffe8d0", "cloudDark": "#9a8aa0", "cloudCover": 0.45, "cloudScale": 1.2, "cloudSeed": 3}
LATE = {"sky": LATE_SKY, "fog": {"color": "#e8cdb8", "density": 0.004},
        "lights": {"hemi": {"sky": "#e8cdb8", "ground": "#8a6a58", "intensity": 0.9}, "key": {"color": "#ffe2c0", "intensity": 2.6, "from": [0.5, 0.42, 0.7], "shadow": True}},
        "post": {"toneMapping": "none", "exposure": 0.85, "bloom": {"strength": 0.3, "radius": 0.6, "threshold": 0.92}, "ao": {"radius": 1.2, "intensity": 1.0}, "grade": {"saturation": 1.05, "contrast": 1.0, "lift": [0, 0, 0], "gain": [1.03, 0.99, 0.94], "gamma": 1, "vignette": 0}}}
KITCH_L = {"lights": {"hemi": {"sky": "#e6ddd2", "ground": "#8a7a6a", "intensity": 1.55}, "key": {"color": "#ffe6c0", "intensity": 2.5, "from": [-0.55, 0.6, 0.6], "shadow": True}}}
MEMORY = {**KITCH_L, "post": {"toneMapping": "none", "exposure": 1.05, "bloom": {"strength": 0.45, "radius": 0.9, "threshold": 0.8}, "ao": {"radius": 1.2, "intensity": 1.0}, "grade": {"saturation": 0.8, "contrast": 0.95, "lift": [0.04, 0.03, 0.0], "gain": [1.08, 1.0, 0.88], "gamma": 1, "vignette": 0.25}}}
COURT_P = {"bars": False, "carpet": None}
SCENES = {
    "plaza":   dict(set="tabletPlaza", look="DAY_COOL", lookOverrides=DAY, shadow={"focus": [0, 0, -4], "extent": 30}),
    "street":  dict(set="fireStreet", setParams={"bowls": None}, look="DAY_SUN", lookOverrides=DAY, shadow={"focus": [0, 0, -8], "extent": 44}),
    "kitchen": dict(set="kitchen", setParams={"chairs": [], "table": None}, look="INTERIOR_NEUTRAL", lookOverrides=KITCH_L, shadow={"focus": [-4, 3, -3], "extent": 26}),
    "memory":  dict(set="kitchen", setParams={"chairs": [], "table": None}, look="INTERIOR_NEUTRAL", lookOverrides=MEMORY, shadow={"focus": [-4, 3, -3], "extent": 26}),
    "court":   dict(set="fireCourtyard", setParams={**COURT_P, "torches": False}, look="DAY_SUN", lookOverrides=DAY, shadow={"focus": [0, 0, -14], "extent": 40}),
    "courtS":  dict(set="fireCourtyard", setParams={**COURT_P, "torches": False}, look="RAIN_OVERCAST", lookOverrides=STORM, shadow={"focus": [0, 0, -14], "extent": 40}),
    "streetS": dict(set="fireStreet", setParams={"bowls": None, "houses": {"lit": 0.6}}, look="RAIN_OVERCAST", lookOverrides=STORM, shadow={"focus": [0, 0, -8], "extent": 44}),
    "courtL":  dict(set="fireCourtyard", setParams={**COURT_P, "torches": False}, look="DAY_SUN", lookOverrides=LATE, shadow={"focus": [0, 0, -14], "extent": 40}),
    "kitchenL": dict(set="kitchen", setParams={"chairs": [], "table": None}, look="INTERIOR_NEUTRAL", lookOverrides={**KITCH_L, "post": LATE["post"]}, shadow={"focus": [-4, 3, -3], "extent": 26}),
}

# ---------------------------------------------------------------- actors and faces
NICOS = {"ivan"}
def A(ch, x, z, yaw=0, face="neutralTalk", faces=(), clips=(), **kw):
    a = {"character": ch, "pos": [x, z], **({} if yaw is None else {"yaw": yaw}), "faces": [{"f": 0, "v": face}] + [{"word": w, "v": v} for w, v in faces]}
    if clips: a["clips"] = [({"clip": c, "word": w} if w >= 0 else {"clip": c, "at": w + 1000 if w <= -900 else w}) for c, w in clips]
    a.update(kw); return a
HELD = lambda clip: (clip, -990)
PAIR = {"neutralTalk": "eyesClosedTalk", "bigHappy": "laugh", "laugh": "bigHappy", "worried": "nervous", "nervous": "worried", "blank": "worried", "deadpan": "blank", "smug": "happyArcs",
        "dotSmile": "happyArcs", "happyArcs": "dotSmile", "angryFrown": "angryTalk", "angryTalk": "angryFrown", "hollowShock": "blank", "scream": "hollowShock", "grittedAngry": "angryTalk", "disgust": "deadpan", "eyesClosedTalk": "neutralTalk", "mouthSmall": "neutralTalk"}

# ---------------------------------------------------------------- camera
def cam(target, frm, push=0.2, whip=None, out=None, shake=None, fov=47, rise=0, to=None):
    t = list(target); p0 = list(frm)
    near = math.dist(p0, t) < 9.5
    p1 = list(to) if to else [p0[i] + (t[i] - p0[i]) * (min(push, 0.06) if near else push) for i in range(3)]; p1[1] += rise
    if not to: p1[0] += (1.4 if near else 0.7) * (1 if p0[0] >= t[0] else -1) * (-1 if len(shots) % 2 else 1)
    keys = [{"f": -1, "pos": p0, "target": [t[0] + whip, t[1], t[2]]}, {"f": 4, "pos": p0, "target": t, "ease": "easeOutCubic"}] if whip else [{"u": 0, "pos": p0, "target": t}]
    if out: keys += [{"u": 0.9, "pos": p1, "target": t, "ease": "linear"}, {"u": 1.07, "pos": p1, "target": [t[0] + out, t[1], t[2]], "ease": "easeInQuart"}]
    else: keys += [{"u": 1, "pos": p1, "target": t, "ease": "linear"}]
    c = {"fov": fov, "keys": keys}
    if shake: c["shake"] = shake
    return c
def med(x, z, side=3.0, dist=12, h=4.4, ty=4.0, **kw): return cam([x, ty, z], [x + side, h, z + dist], **kw)
def close(x, z, side=1.4, dist=8.0, h=4.8, ty=4.7, **kw): return cam([x, ty, z], [x + side, h, z + dist], **kw)
def wide(x, z, side=7, dist=30, h=8, ty=5, **kw): return cam([x, ty, z], [x + side, h, z + dist], **kw)
def track(target, frm, delta, push=0.0, shake=None):
    t1 = [target[i] + delta[i] for i in range(3)]; p1 = [frm[i] + delta[i] + (t1[i] - frm[i] - delta[i]) * push for i in range(3)]
    c = {"fov": 47, "keys": [{"u": 0, "pos": list(frm), "target": list(target)}, {"u": 1, "pos": p1, "target": t1, "ease": "linear"}]}
    if shake: c["shake"] = shake
    return c
IMPACT = lambda f=0, a=0.5: [{"f0": f, "f1": f + 10, "ampDeg": [a, a], "mode": "alt", "decay": 0.75}]
RUMBLE = lambda f=0, n=50: [{"f0": f, "f1": f + n, "ampDeg": [0.04, 0.5], "mode": "alt", "bursts": 2}]

# ---------------------------------------------------------------- effects and props
CUE = [0]
L = lambda w: fr(w) - fr(CUE[0])            # word index -> local frame of the current shot
RAIN = lambda n=1800: {"type": "rain", "count": n, "centre": "cam"}
def RAIN_FOR(camera, n=1800):
    k = camera["keys"][-1]; p, t = k["pos"], k["target"]
    d = math.dist(p, t); u = [(t[i] - p[i]) / max(d, 1e-6) for i in range(3)]
    near = max(1.5, d * 0.55); far = max(near + 6, d * 1.6)        # drops start well past the lens
    mid = (near + far) / 2; n = int(n * (0.35 if d < 5 else 0.55))
    c = [p[0] + u[0] * mid, p[1] + 3, p[2] + u[2] * mid]
    return {"type": "rain", "count": n, "box": [max(8, mid * 1.4), 18, far - near], "centre": c, "length": 1.6 if d < 5 else 2.4, "width": 0.018, "opacity": 0.32}
STEAM = lambda pos, n=14, size=7, color="#e6e2de", op=0.35, **kw: {"type": "steam", "pos": list(pos), "count": n, "spread": 8, "rise": 9, "size": size, "color": color, "opacity": op, **kw}
def props(*items, **kw): return {"type": "props", "items": [dict(i) for i in items], **kw}
def crowd(area, n, pal="water", facing=0, cheer=0.0, seed=1, **kw): return {"palette": pal, "count": n, "area": list(area), "facing": facing, "cheer": cheer, "seed": seed, **kw}
def TOWN(seed=1, mood="calm", walk=0.4, cheer=0.0):
    w = dict(mood=mood, walk=walk, walkDir=0, bothWays=True)
    return [crowd([-8, -70, 12, -14], 34, "water", 0, cheer, seed, **w), crowd([-8, -70, 12, -14], 24, "fire", 0, cheer, seed + 7, **w), crowd([7, -13, 13, -5], 5, "fire", -40, cheer, seed + 5, mood=mood)]
def GATHER(seed=1, mood="calm", cheer=0.0, n=30):
    """people either side of the gate area, facing it"""
    return [crowd([-18, -19, -10, -4], n, "water", 30, cheer, seed, mood=mood), crowd([10, -19, 18, -4], n, "fire", -30, cheer, seed + 3, mood=mood)]
def RUNNERS(seed=1, mood="panic"):
    w = dict(mood=mood, walk=0.95, walkDir=180, run=True)
    return [crowd([-8, -80, -1, 0], 26, "water", 180, 0, seed, **w), crowd([4, -80, 12, 0], 26, "fire", 180, 0, seed + 4, **w)]

#TABLE
def TABLE(x, z, w=5, d=2.6, h=2.6, col="#8a5a3a"): return [dict(shape="box", pos=[x, h - 0.15, z], size=[w, 0.3, d], color=col)] + [dict(shape="box", pos=[x + sx * (w / 2 - 0.3), (h - 0.3) / 2, z + sz * (d / 2 - 0.3)], size=[0.3, h - 0.3, 0.3], color="#5a3a26") for sx in (-1, 1) for sz in (-1, 1)]
def CAKE(x, y, z): return [dict(shape="cyl", pos=[x, y + 0.35, z], size=[0.9, 0.7], color="#f2d8e0"), dict(shape="cyl", pos=[x, y + 0.72, z], size=[0.92, 0.06], color="#e86aa0")] + \
                          [dict(shape="cyl", pos=[x + dx, y + 1.0, z + dz], size=[0.05, 0.5], color="#f6f4ef") for dx, dz in ((-0.4, 0), (0, 0.2), (0.4, 0))]
def stall(x, z, col, rot=0): return [dict(shape="box", pos=[x, 1.4, z], size=[4, 2.8, 2.2], color="#8a6a4a", rotY=rot), dict(shape="box", pos=[x, 3.4, z], size=[4.6, 0.25, 2.8], color=col, rotY=rot)]
def barrel(x, z): return [dict(shape="cyl", pos=[x, 0.9, z], size=[0.75, 1.8, 0.65], color="#6a4a30"), dict(shape="cyl", pos=[x, 1.5, z], size=[0.78, 0.14], color="#2a2420")]
# ---------------------------------------------------------------- props for this story
PAPER, INKC = "#f6f2e8", "#2a2420"
def LETTER(x, y, z, written=False, rotY=0, rotX=0, s=1.0, **kw):
    """an upright sheet facing +z (rotX 90 lays it flat); written adds dark lines"""
    it = [dict(shape="box", pos=[x, y, z], size=[0.9 * s, 0.62 * s, 0.03], color=PAPER, rotY=rotY, rotX=rotX)]
    if written: it += [dict(shape="box", pos=[x - 0.05 * s, y + (0.16 - 0.12 * k) * s, z + 0.02], size=[(0.62 - 0.1 * (k % 2)) * s, 0.05 * s, 0.01], color=INKC, rotY=rotY, rotX=rotX) for k in range(4)]
    for i in it: i.update(kw)
    return it
def HOLD(x, z, yaw=0, written=False, y=3.7, up=False):
    """a letter held in front of an actor standing at (x, z) facing yaw (0 = +z)"""
    a = math.radians(yaw); d = 0.85
    return LETTER(x + math.sin(a) * d + math.cos(a) * 0.3, y + (1.6 if up else 0), z + math.cos(a) * d - math.sin(a) * 0.3, written, rotY=yaw)
def FALLING(x, z, y0=16, y1=0.05, f0=0, f1=60, sway=1.5, flat=True, s=1.7):
    keys = [{"f": f0 + (f1 - f0) * k // 6, "pos": [sway * (1 if k % 2 else -1) * (1 - k / 6), (y0 - y1) * (1 - k / 6), 0], "rot": [20 * (1 if k % 2 else -1), 15 * k, 0], "ease": "inOut"} for k in range(7)]
    return props(*LETTER(x, y1, z, rotX=90 if flat else 0, s=s), dict(shape="box", pos=[x, y1 + 0.02, z], size=[0.16, 0.02, 0.16], color="#c8302c"), keys=keys)
def PUDDLE(x, z, r=1.6): return [dict(shape="cyl", pos=[x, 0.02, z], size=[r, 0.03], color="#3a5a7a"), dict(shape="cyl", pos=[x + 0.3, 0.035, z - 0.2], size=[r * 0.5, 0.01], color="#5a7a9a")]
def PIGEON(x, y, z, d=1, bob=None):
    it = [dict(shape="box", pos=[x, y + 0.25, z], size=[0.7, 0.42, 0.42], color="#8a8e98"), dict(shape="box", pos=[x + 0.42 * d, y + 0.55, z], size=[0.3, 0.3, 0.28], color="#5a6a7a"),
          dict(shape="box", pos=[x + 0.62 * d, y + 0.5, z], size=[0.12, 0.08, 0.08], color="#e09a3a"), dict(shape="box", pos=[x - 0.42 * d, y + 0.3, z], size=[0.25, 0.1, 0.3], color="#6a6e78"),
          dict(shape="box", pos=[x + 0.5 * d, y + 0.6, z + 0.15], size=[0.06, 0.06, 0.02], color="#111111"), dict(shape="box", pos=[x + 0.5 * d, y + 0.6, z - 0.15], size=[0.06, 0.06, 0.02], color="#111111")]
    return props(*it, **({"keys": bob} if bob else {}))
BOB = lambda f0, n=4, p=6: [{"f": f0 + k * p, "pos": [0, 0.18 if k % 2 else 0, 0], "rot": [0, 0, 10 if k % 2 else 0]} for k in range(n * 2 + 1)]
LEMON = lambda x, y, z: [dict(shape="cyl", pos=[x, y + 0.25, z], size=[0.28, 0.5, 0.3], color="#e8d030", rotZ=90), dict(shape="cyl", pos=[x + 0.6, y + 0.18, z + 0.1], size=[0.27, 0.06], color="#f0e070")]
def PENCIL(x, y, z, rotZ=30): return [dict(shape="cyl", pos=[x, y, z], size=[0.06, 0.8], color="#f0c030", rotZ=rotZ), dict(shape="cyl", pos=[x - 0.4 * math.sin(math.radians(rotZ)) * -1, y + 0.4 * math.cos(math.radians(rotZ)), z], size=[0.065, 0.1], color="#e89aa8", rotZ=rotZ)]
def BAG(x, z, yaw=0): a = math.radians(yaw); return [dict(shape="box", pos=[x + math.cos(a) * 0.95, 2.6, z - math.sin(a) * 0.95], size=[0.35, 1.0, 0.9], color="#7a4a2a", rotY=yaw),
                                                     dict(shape="box", pos=[x + math.cos(a) * 0.98, 2.95, z - math.sin(a) * 0.98], size=[0.38, 0.3, 0.92], color="#5a3420", rotY=yaw)]
LANTERN_COLS = ["#f0a040", "#e05a4a", "#f0d070", "#e07ab0"]
def LANTERNS(x0, x1, y, z, n=7, sag=0.8):
    it = [dict(shape="box", pos=[(x0 + x1) / 2, y + 0.15, z], size=[x1 - x0, 0.04, 0.04], color="#2a2420")]
    for k in range(n):
        u = (k + 0.5) / n; x = x0 + (x1 - x0) * u; yy = y - sag * 4 * u * (1 - u)
        it.append(dict(shape="cyl", pos=[x, yy - 0.3, z], size=[0.32, 0.55], color=LANTERN_COLS[k % 4], glow=1.2))
    return it
NIGHT_LANTERNS = LANTERNS(-14, 14, 11, -12) + LANTERNS(-14, 14, 10, -4, 8) + LANTERNS(-14, 14, 11.5, -18, 6)
FRAME = lambda x, y, z: [dict(shape="box", pos=[x, y, z], size=[2.2, 1.7, 0.12], color="#6a4226"), dict(shape="box", pos=[x, y, z + 0.08], size=[1.8, 1.3, 0.04], color="#2a2420"),
                         dict(shape="box", pos=[x, y, z + 0.12], size=[1.3, 0.9, 0.03], color=PAPER)]
OFFICE = [dict(shape="box", pos=[3.5, 2.4, -10.2], size=[6, 4.8, 1.2], color="#6a4a30")] + [dict(shape="box", pos=[3.5 + dx, 1.2 + dy * 1.1, -9.5], size=[0.8, 0.5, 0.06], color=PAPER) for dx in (-2, -1, 0, 1, 2) for dy in (0, 1, 2, 3)] + \
         [dict(shape="box", pos=[-10.5, 3.2, -10], size=[5, 6.4, 1.4], color="#8a5a3a"), dict(shape="box", pos=[-2, 0.03, -4], size=[11, 0.06, 7], color="#4a5a7a")]
SUITCASE = lambda x, z: [dict(shape="box", pos=[x, 0.8, z], size=[1.6, 1.4, 0.6], color="#a8522e"), dict(shape="box", pos=[x, 1.62, z], size=[0.6, 0.12, 0.12], color="#2a2420"),
                         dict(shape="box", pos=[x - 0.3, 0.9, z + 0.31], size=[0.4, 0.3, 0.01], color="#e8c23a")]
MOVE = lambda f0, f1, d: [{"f": f0, "pos": [0, 0, 0]}, {"f": f1, "pos": list(d), "ease": "linear"}]

STREET_DRESS = stall(-6.6, -14, "#c8382c", 8) + stall(10.5, -18, "#2f8f83", -10) + stall(-6.2, -40, "#e8b83a", 5) + barrel(-8.4, -3) + barrel(-7.2, -3.6) + barrel(9.5, -8)
PLAZA_DRESS = stall(-10.5, -16, "#c8382c", 20) + stall(11, -18, "#2f8f83", -20) + barrel(-6.5, -22) + barrel(-5.2, -23) + barrel(8, -24)
HOME = [dict(shape="box", pos=[-10.5, 3.2, -10], size=[5, 6.4, 1.4], color="#8a5a3a"), dict(shape="box", pos=[-10.5, 4.3, -9.25], size=[4.6, 0.15, 0.2], color="#5a3a26"),
        dict(shape="cyl", pos=[7.4, 5.1, -10.6], size=[0.4, 0.8], color="#4a7a9a"), dict(shape="box", pos=[8.5, 4.6, -10.6], size=[4.2, 0.2, 0.9], color="#6a4a30"),
        dict(shape="box", pos=[-2, 0.03, -4], size=[11, 0.06, 7], color="#9a3a34")]
BALL_DRESS = barrel(-12, -8) + barrel(-11, -9) + barrel(12, -10) + NIGHT_LANTERNS + [dict(shape="box", pos=[0, 0.6, -15], size=[6, 1.2, 2.5], color="#5a3a26"), dict(shape="box", pos=[0, 1.25, -15], size=[6.2, 0.1, 2.7], color="#c8382c")]
NIGHT_O = {"post": {"toneMapping": "none", "exposure": 1.05, "bloom": {"strength": 0.35, "radius": 0.7, "threshold": 0.82}, "ao": {"radius": 1.2, "intensity": 1.0}, "grade": {"saturation": 1.05, "contrast": 1.02, "lift": [0, 0, 0], "gain": [1.02, 0.98, 0.95], "gamma": 1, "vignette": 0.15}}}
SCENES.update({
    "streetL": dict(set="fireStreet", setParams={"bowls": None}, look="DAY_SUN", lookOverrides=LATE, shadow={"focus": [0, 0, -8], "extent": 44}),
    "plazaL": dict(set="tabletPlaza", look="DAY_COOL", lookOverrides=LATE, shadow={"focus": [0, 0, -4], "extent": 30}),
    "ball": dict(set="fireCourtyard", setParams={"bars": False}, look="NIGHT_EMBER", lookOverrides=NIGHT_O, shadow={"focus": [0, 0, -8], "extent": 40}),
    "office": dict(set="kitchen", setParams={"chairs": [], "table": None}, look="INTERIOR_NEUTRAL", lookOverrides={**KITCH_L, "post": LATE["post"]}, shadow={"focus": [-4, 3, -3], "extent": 26}),
    "officeN": dict(set="kitchen", setParams={"chairs": [], "table": None}, look="INTERIOR_NEUTRAL", lookOverrides={"lights": {"hemi": {"sky": "#e0c8b0", "ground": "#6a5040", "intensity": 1.2}, "key": {"color": "#ffd0a0", "intensity": 2.2, "from": [-0.55, 0.5, 0.6], "shadow": True}}, "post": LATE["post"]}, shadow={"focus": [-4, 3, -3], "extent": 26}),
})
DRESS = {"street": STREET_DRESS, "streetL": STREET_DRESS, "plaza": PLAZA_DRESS, "plazaL": PLAZA_DRESS, "kitchen": HOME, "ball": BALL_DRESS, "office": OFFICE, "officeN": OFFICE}
def SIDES(seed=1, mood="calm", cheer=0.0, n=24, z0=-14, z1=2, fac=45, x0=6, x1=15):
    return [crowd([-x1, z0, -x0, z1], n, "water", fac, cheer, seed, mood=mood), crowd([x0, z0, x1, z1], n, "fire", -fac, cheer, seed + 3, mood=mood)]
def STREETFOLK(seed=1, mood="calm", walk=0.4):
    w = dict(mood=mood, walk=walk, walkDir=0, bothWays=True)
    return [crowd([-8, -60, -2, -8], 22, "water", 0, 0, seed, **w), crowd([7, -60, 12, -8], 18, "fire", 0, 0, seed + 7, **w)]
def DANCE(seed=1, n=26, cheer=0.85, mood="cheer"):
    """couples dancing on the courtyard floor, behind the actors"""
    return [crowd([-13, -20, -3, -9], n, "water", 0, cheer, seed, mood=mood), crowd([3, -20, 13, -9], n, "fire", 0, cheer, seed + 2, mood=mood)]
WALL_FRAME = FRAME(-4, 5.6, -10.75)

MANUAL = {}
def S(id, cue, scene, actors, camera, vfx=(), crowds=(), sound=None, sfx=(), dress=True, **over):
    CUE[0] = cue
    vfx = list(vfx) + ([props(*DRESS[scene])] if scene in DRESS and dress else [])
    if scene in ("courtS", "streetS") and not any(v["type"] == "rain" for v in vfx): vfx.append(RAIN_FOR(camera))
    for v in vfx:
        if v["type"] == "rain" and v.get("centre") == "cam": v.update(RAIN_FOR(camera, v["count"]))
    for a in actors:
        if a.get("talk") is None and a["character"] in NICOS: a["talk"] = True
        if a.get("talk") is False: del a["talk"]
    s = {"id": f"{len(shots) + 1:02d}_{id}", "cue": cue, **json.loads(json.dumps(SCENES[scene])), "actors": actors, "camera": camera}
    if vfx: s["vfx"] = vfx
    if crowds: s["crowds"] = list(crowds)
    if sound: s["sound"] = sound
    sx = list(sfx)
    if scene in ("courtS", "streetS"): sx.append({"type": "rain_heavy", "at": 0, "dur": "shot", "gain": -2})
    if sx: s["sfx"] = sx
    for k, v in over.items():
        if isinstance(v, dict) and isinstance(s.get(k), dict): s[k] = {**s[k], **v}
        else: s[k] = v
    shots.append(s)
P = lambda t, w=None, at=None, **k: {"type": t, **({"word": w} if w is not None else {}), **({"at": at} if at is not None else {}), **k}
# ================================================================ A. the world (0-68), day
CUE[0] = 0
S("pueblo", 0, "plaza", [A("raul", -1.3, -2, 15, "bigHappy", clips=[HELD("reachForward")], talk=False), A("paola", 1.3, -2.2, -15, "happyArcs", clips=[HELD("reachForward")])],
  wide(0, -4, side=8, dist=24, h=10, whip=-9, push=0.25), crowds=SIDES(1, "calm", 0.3, 26, -20, -4, 10), vfx=[PIGEON(-6.5, 3.6, -16, 1)], sound="whoosh", sfx=[P("whoosh_air", at=0)])
CUE[0] = 3
S("novia", 3, "street", [A("vecino1", -1.2, -6, 20, "bigHappy", talk=False), A("vecina2", 1.2, -6.2, -20, "laugh", faces=[(5, "happyArcs")])], med(0, -6, push=0.22), crowds=STREETFOLK(2, "cheer"), sfx=[P("pop_soft_in", 5)])
CUE[0] = 6
S("doce", 6, "plaza", [A("raul", 0, -2, 0, "neutralTalk", faces=[(9, "bigHappy")], look=[0, 0.12], talk=False)], close(0, -2, push=0.06), crowds=SIDES(3, "calm", 0, 18), sfx=[P("pop_b", 9)])
CUE[0] = 11
S("cae", 11, "plaza", [], cam([0, 6.5, -4], [1.5, 2.4, 6], push=0.12), vfx=[FALLING(0, -4, y0=10, y1=5, f0=0, f1=34, flat=False)], crowds=SIDES(4, "calm", 0, 26, -16, -4), sfx=[P("whoosh_quick", at=2), P("bell_pop", at=L(16))])
CUE[0] = 17
S("nombre", 17, "plaza", [A("raul", 0, -2, 0, "blank", faces=[(19, "bigHappy")], clips=[HELD("reachForward")], talk=False)], close(0, -2, side=-1.2, push=0.06), vfx=[props(*HOLD(0, -2, 0, True))], sfx=[P("pop_c", 19)])
CUE[0] = 23
S("raul", 23, "street", [A("raul", 1, -6, 10, "smug", faces=[(28, "blank")], look=[0, 0.1], talk=False)], med(1, -6, side=-3, push=0.25, whip=8), vfx=[FALLING(1.8, -5.2, y0=8, y1=3.7, f0=0, f1=30, flat=False)], crowds=STREETFOLK(5), sound="whoosh")
CUE[0] = 30
S("paola", 30, "street", [A("paola", 0, -8, 0, "bigHappy", faces=[(30, "laugh")], talk=False)], close(0, -8, side=1.2, push=0.06), crowds=STREETFOLK(6, "cheer"), sound="hit", sfx=[P("bell_pop", at=0)])
WALK2 = lambda x, z0, z1: [{"u": 0, "pos": [x, z0]}, {"u": 1, "pos": [x, z1]}]
CUE[0] = 31
S("mano", 31, "street", [A("raul", -0.6, -24, 0, "happyArcs", clips=[("walk", -900)], path=WALK2(-0.6, -24, -14), talk=False), A("paola", 0.8, -24, 0, "bigHappy", clips=[("walk", -900)], path=WALK2(0.8, -24, -14))],
  track([0, 4.2, -20], [2.5, 5.0, -8], [0, 0, 9]), crowds=[crowd([-9, -50, -4, -10], 18, "water", 0, 0.4, 7, mood="cheer", walk=0.4, walkDir=0, bothWays=True)], vfx=[PIGEON(5, 0, -12, -1, BOB(10))], sfx=[P("transition", at=0)])
CUE[0] = 39
S("regla", 39, "plaza", [A("rita", 0, -2, 0, "angryTalk", faces=[(43, "smug")], clips=[("pointUp", 42)], talk=True)], med(0, -2, push=0.25, whip=-8), vfx=[props(*BAG(0, -2))], crowds=SIDES(8, "calm", 0, 22), sound="whoosh", sfx=[P("click", 42)])
CUE[0] = 44
S("una", 44, "plaza", [A("rita", 0, -2, 0, "smug", clips=[HELD("handUpQuick")], talk=True)], close(0, -2, side=1.2, push=0.06), vfx=[props(*BAG(0, -2)), props(*HOLD(0, -2, 0, False, up=True))], sfx=[P("pop_soft", 47), P("bell_pop", 51)])
CUE[0] = 52
S("bolsillo", 52, "street", [A("vecina2", 0, -6, 10, "smug", clips=[("reachForward", 52)], talk=False)], close(0, -6, side=-1.2, push=0.06),
  vfx=[props(*HOLD(0, -6, 10), keys=[{"f": 0, "pos": [0, 0, 0]}, {"f": L(55), "pos": [0, 0, 0]}, {"f": L(56), "pos": [0.5, -1.4, -0.4], "ease": "in"}], **{"until": L(57)})], crowds=STREETFOLK(9), sfx=[P("whoosh_quick", 55)])
CUE[0] = 57
S("nadie", 57, "street", [A("vecino1", -1.5, -6, 30, "smug", faces=[(60, "angryFrown")], clips=[("shrugOut", 60)], talk=False), A("vecina2", 1.8, -6.4, -35, "worried", look=[-0.1, 0], talk=False)],
  med(0, -6, side=2, dist=11, push=0.2), crowds=STREETFOLK(10), sfx=[P("pop_c", 60)])
CUE[0] = 64
S("baile1", 64, "plaza", [A("panadera", -2, -3, 20, "happyArcs", clips=[("castUpBoth", 65)], talk=False), A("herrero", 2, -3.2, -20, "bigHappy", clips=[("pointUp", 66)], talk=False)],
  cam([0, 7.5, -6], [1.2, 3.4, 8], push=0.18), vfx=[props(*LANTERNS(-8, 8, 9.5, -6, 6), keys=[{"f": 0, "pos": [0, 3, 0]}, {"f": 25, "pos": [0, 0, 0], "ease": "out"}])], crowds=SIDES(11, "cheer", 0.4, 20), sfx=[P("pop_soft_in", 66)])

# ================================================================ B. Iván's blank letter (69-127)
CUE[0] = 69
S("ivan", 69, "plaza", [A("ivan", 0, -2, 10, "smug", clips=[("wave", 70)])], med(0, -2, side=-3, push=0.25, whip=8), crowds=SIDES(12, "calm", 0, 22), sound="whoosh", sfx=[P("pop_soft_in", 71)])
CUE[0] = 72
S("cielo", 72, "plaza", [A("ivan", 0, -4, 0, "neutralTalk", look=[0, 0.15])], cam([0, 1.5, -6], [2, 17, 8], push=0.2),
  crowds=[crowd([-14, -18, 14, -9], 44, "water", 0, 0, 13, mood="calm"), crowd([-14, -8, -4, 0], 16, "fire", 60, 0, 14, mood="calm"), crowd([4, -8, 14, 0], 16, "water", -60, 0, 15, mood="calm")], sfx=[P("riser", at=L(86), lead=1.84)])
CUE[0] = 83
S("cayo", 83, "plaza", [], cam([0, 6.5, -3], [1, 2.4, 6], push=0.1), vfx=[FALLING(0.5, -3, y0=10, y1=4.5, f0=0, f1=26, flat=False)], crowds=SIDES(15, "calm", 0, 24, -16, -4), sfx=[P("whoosh_quick", at=4)])
CUE[0] = 87
S("charco", 87, "plaza", [], cam([0.5, 0.2, -3], [2.4, 1.8, 2.5], push=0.08), vfx=[props(*PUDDLE(0.5, -3)), FALLING(0.5, -3, y0=5, y1=0.05, f0=0, f1=L(89) + 4, sway=0.8)],
  crowds=SIDES(16, "calm", 0, 14, -14, -6), sfx=[P("splash", 89, gain=-4), P("drip", 89, gain=-2)])
CUE[0] = 90
S("abri", 90, "plaza", [A("ivan", 0, -2, 0, "neutralTalk", faces=[(91, "blank")], clips=[HELD("reachForward")])], close(0, -2, side=1.3, push=0.05), vfx=[props(*HOLD(0, -2, 0))], sfx=[P("click", 91)])
CUE[0] = 92
S("blanco", 92, "plaza", [], cam([0.3, 3.7, -1.15], [0.6, 3.8, 1.4], push=0.06), vfx=[props(*HOLD(0, -2, 0))], sound="hit", sfx=[P("bell_pop", 94)])
CUE[0] = 95
S("rio", 95, "plaza", [], wide(0, -6, side=-6, dist=20, h=7, ty=4.5, push=0.22), crowds=[crowd([-14, -16, 14, -2], 50, "water", 0, 0.7, 17, mood="cheer"), crowd([-14, -16, 14, -2], 30, "fire", 0, 0.7, 18, mood="cheer")], sfx=[P("crowd_cheer", at=0, dur="shot", gain=-6)])
CUE[0] = 100
S("quiere", 100, "plaza", [A("raul", 0, -2, 0, "laugh", faces=[(102, "smug")], clips=[("pointUp", 101)], talk=[100, 104])], close(0, -2, side=-1.3, push=0.06), crowds=SIDES(19, "cheer", 0.5, 16), sfx=[P("pop_b", 101)])
CUE[0] = 105
S("dijo", 105, "plaza", [A("ivan", 0, -2, 0, "deadpan", faces=[(107, "worried")])], close(0, -2, side=1.3, push=0.05), crowds=SIDES(20, "cheer", 0.5, 16))
CUE[0] = 108
S("palomas", 108, "plaza", [], cam([0, 3.2, -16], [1.5, 4.0, -9], push=0.08), vfx=[PIGEON(-1.2, 2.82, -16, 1, BOB(L(111), 4, 5)), PIGEON(0.4, 2.82, -16.2, -1, BOB(L(111) + 2, 4, 5)), PIGEON(1.8, 2.82, -15.8, -1, BOB(L(111) + 4, 4, 5)),
                                                                     props(dict(shape="box", pos=[0.2, 1.4, -16], size=[5, 2.8, 2.2], color="#8a6a4a"))], sfx=[P("pop_soft", 110), P("pop_c", 111)])
CUE[0] = 113
S("probe", 113, "kitchen", [A("ivan", -4, -3.5, 10, "angryFrown", clips=[("shrugOut", 114)])], med(-4, -3.5, side=3, dist=11, push=0.22), vfx=[props(*TABLE(-4, -1.0, 4, 1.6, 2.2), *LETTER(-4, 2.32, -0.9, rotX=90))], sfx=[P("transition", at=0)], sound="whoosh")
CUE[0] = 116
S("sol", 116, "plaza", [A("ivan", 0, -2, 0, "smug", clips=[HELD("castUpBoth")], look=[0, 0.12])], cam([0, 6, -2], [1.8, 3.4, 8], push=0.15), vfx=[props(*HOLD(0, -2, 0, up=True))],
  lookOverrides={"post": {**DAY["post"], "exposure": 1.12, "bloom": {"strength": 0.55, "radius": 0.8, "threshold": 0.8}}}, sfx=[P("riser", at=L(120), lead=1.84, gain=-6)])
CUE[0] = 120
S("limon", 120, "kitchen", [A("ivan", -4, -3.5, 10, "angryFrown", clips=[("reachForward", 121)])], close(-4, -3.5, side=1.3, push=0.05),
  vfx=[props(*TABLE(-4, -1.6, 4, 1.6, 2.4), *LEMON(-4.6, 2.4, -1.4), *LETTER(-3.4, 2.42, -1.5, rotX=90))], sfx=[P("drip", 122), P("drip", 123, gain=-4)])
CUE[0] = 124
S("nada", 124, "kitchen", [], cam([-3.4, 2.4, -1.5], [-2.8, 4.8, 0.6], push=0.06), vfx=[props(*TABLE(-4, -1.6, 4, 1.6, 2.4), *LEMON(-4.6, 2.4, -1.4), *LETTER(-3.4, 2.42, -1.5, rotX=90))], sound="hit")
CUE[0] = 125
S("letra", 125, "kitchen", [A("ivan", -4, -3.5, 0, "deadpan", faces=[(127, "worried")])], close(-4, -3.5, side=-1.2, push=0.05), sfx=[P("pop_soft", 127)])

# ================================================================ C. Doña Rita (128-156), late afternoon
RW = [{"u": 0, "pos": [1.5, -26]}, {"u": 1, "pos": [1.5, -16]}]
CUE[0] = 128
S("raro", 128, "streetL", [A("ivan", 0, -6, 15, "smug", clips=[("shrugOut", 129)])], med(0, -6, push=0.22, whip=9), crowds=STREETFOLK(21), sound="whoosh", sfx=[P("transition", at=0)])
CUE[0] = 132
S("rita", 132, "streetL", [A("rita", 1.5, -26, 0, "dotSmile", clips=[("walk", -900)], path=RW, talk=False)], track([1.5, 4.4, -22], [3.5, 5.2, -10], [0, 0, 9]),
  vfx=[props(*BAG(1.5, -26), keys=MOVE(0, L(136), [0, 0, 10]))], crowds=[crowd([-9, -40, -3, -10], 16, "water", 0, 0, 22, mood="calm", walk=0.3, walkDir=0, bothWays=True)], sfx=[P("pop_soft_in", 133)])
CUE[0] = 136
S("tejados", 136, "streetL", [A("rita", 1, -9, 25, "smug", clips=[("pointUp", 137)], look=[-0.1, 0.15], talk=False)], cam([-1.5, 4.4, -11], [5, 5.2, 0], push=0.18),
  vfx=[props(*BAG(1, -9, 25)), props(*LETTER(-6.2, 3.62, -13.6, rotX=90, rotY=30, s=1.5), *LETTER(-7.4, 3.62, -14.6, rotX=90, rotY=-20, s=1.5), *LETTER(10.2, 3.62, -17.6, rotX=90, s=1.5))], crowds=STREETFOLK(23), sfx=[P("pop_b", 139), P("pop_c", 143)])
CUE[0] = 145
S("oficina", 145, "office", [A("rita", -5.5, -6.5, 120, "dotSmile", faces=[(151, "worried")], look=[0, 0.08], talk=False)], cam([-4.8, 4.9, -8.5], [2.5, 5.4, -2.5], push=0.18),
  vfx=[props(*WALL_FRAME)], sfx=[P("transition", at=0), P("clock_tick", at=6, gain=-8)])
CUE[0] = 155
S("enblanco", 155, "office", [], cam([-4, 5.6, -10.6], [-3.6, 5.5, -6.6], push=0.1), vfx=[props(*WALL_FRAME)], sound="hit", sfx=[P("bell_pop", at=2), P("riser_burst", at=L(157), lead=2.31)])

# ================================================================ D. the ball (157-241), night
CUE[0] = 157
S("noche", 157, "ball", [], wide(0, -10, side=6, dist=26, h=10, ty=6, push=0.25, whip=-9), crowds=DANCE(24), sound="hit", sfx=[P("transition", at=0), P("crowd_cheer", at=0, dur="shot", gain=-10)])
CUE[0] = 163
S("faroles", 163, "ball", [], cam([0, 9.5, -10], [-6, 6.5, 6], push=0.2), crowds=DANCE(25), sfx=[P("pop_soft_in", 166), P("pop_b", 168)])
CUE[0] = 169
S("leyeron", 169, "ball", [A("raul", -1.4, -2, 25, "bigHappy", clips=[HELD("reachForward")], talk=[172, 177]), A("paola", 1.4, -2.2, -25, "laugh", clips=[HELD("reachForward")], talk=False)],
  med(0, -2, side=2, dist=11, push=0.2), vfx=[props(*HOLD(-1.4, -2, 25, True), *HOLD(1.4, -2.2, -25, True))], crowds=DANCE(26), sfx=[P("pop_c", 172)])
CUE[0] = 178
S("bailar", 178, "ball", [A("raul", -1.4, -4, 25, "laugh", clips=[("cheerLoop", 179)], talk=False), A("paola", 1.4, -4.2, -25, "bigHappy", clips=[("cheerLoop", 179)], talk=False)],
  cam([0, 4.6, -5], [4, 6.5, 8], push=0.2), crowds=DANCE(27, 34, 1.0), sfx=[P("crowd_cheer", at=0, dur="shot", gain=-6)])
CUE[0] = 183
S("esquina", 183, "ball", [A("ivan", -10, -6, 40, "worried", look=[0.1, 0], talk=True)], cam([-9, 4.4, -7], [-3, 6.5, 6], push=0.2), crowds=DANCE(28), sfx=[P("transition", at=0, gain=-6)])
CUE[0] = 188
S("vacia", 188, "ball", [A("ivan", -10, -6, 30, "worried", faces=[(191, "nervous")], clips=[HELD("reachForward")])], close(-10, -6, side=1.4, push=0.05), vfx=[props(*HOLD(-10, -6, 30))], crowds=DANCE(29))
CUE[0] = 192
S("otra", 192, "ball", [A("sofi", 10, -8, -40, "blank", look=[-0.1, 0], talk=False)], cam([9, 4.4, -8], [2, 5.6, 6], push=0.2, whip=-8), crowds=DANCE(30), sound="whoosh", sfx=[P("pop_soft_in", 197), P("riser", at=L(201), lead=1.84, gain=-4)])
CUE[0] = 201
S("sofi", 201, "ball", [A("sofi", 10, -8, -30, "dotSmile", faces=[(203, "happyArcs")], talk=False)], close(10, -8, side=-1.3, push=0.05), crowds=DANCE(31), sound="hit", sfx=[P("bell_pop", at=0)])
CUE[0] = 206
S("mano2", 206, "ball", [A("sofi", 10, -8, -30, "blank", clips=[HELD("reachForward")], talk=False)], med(10, -8, side=-2.5, dist=11, push=0.2), vfx=[props(*HOLD(10, -8, -30))], crowds=DANCE(32), sfx=[P("pop_c", 208)])
CUE[0] = 212
S("tambien", 212, "ball", [], cam([9.6, 3.7, -7.2], [8.9, 3.8, -4.5], push=0.06), vfx=[props(*HOLD(10, -8, -30))], sound="hit", sfx=[P("bell_pop", 213)])
CUE[0] = 215
S("mirando", 215, "ball", [A("ivan", -2.8, -6, 90, "blank", look=[0.1, 0]), A("sofi", 2.8, -6, -90, "blank", look=[-0.1, 0], talk=False)], cam([0, 4.4, -6], [0.5, 5.0, 7], push=0.15),
  crowds=[crowd([-13, -20, 13, -12], 40, "water", 0, 0.8, 33, mood="cheer")], sfx=[P("loading_soft", at=0, gain=-8)])
CUE[0] = 218
S("levanto", 218, "ball", [A("sofi", 2.8, -6, -15, "dotSmile", clips=[HELD("presentPlate")], talk=False)], close(2.8, -6, side=-1.5, push=0.05), vfx=[props(*HOLD(2.8, -6, -15, y=3.4))], crowds=DANCE(34), sfx=[P("pop_soft", 219)])
CUE[0] = 222
S("mia", 222, "ball", [A("ivan", -2.8, -6, 15, "neutralTalk", faces=[(224, "dotSmile")], clips=[HELD("presentPlate")])], close(-2.8, -6, side=1.5, push=0.05), vfx=[props(*HOLD(-2.8, -6, 15, y=3.4))], crowds=DANCE(35), sfx=[P("pop_b", 223)])
CUE[0] = 226
S("vio", 226, "ball", [A("raul", 0, -10, 0, "smug", faces=[(231, "laugh")], clips=[("pointUp", 231)], talk=False)], med(0, -10, side=3, push=0.25, whip=8), crowds=DANCE(36), sound="whoosh")
CUE[0] = 232
S("miren", 232, "ball", [A("raul", 0, -10, 0, "laugh", talk=[232, 236])], close(0, -10, side=-1.3, push=0.06), crowds=DANCE(37, 30, 0.3, "calm"), sfx=[P("pop_c", at=0)])
CUE[0] = 237
S("paro", 237, "ball", [A("ivan", -2.8, -6, 90, "hollowShock", talk=False), A("sofi", 2.8, -6, -90, "worried", talk=False)], wide(0, -8, side=-4, dist=20, h=8, ty=4.5, push=0.2),
  crowds=[crowd([-13, -20, -3, -10], 26, "water", 0, 0, 38, mood="stunned"), crowd([3, -20, 13, -10], 26, "fire", 0, 0, 40, mood="stunned")], sound="hit", sfx=[P("click", 241, gain=4)])

# ================================================================ E. the pencils (242-274)
RP2 = [{"u": 0, "pos": [0, -14]}, {"u": 1, "pos": [0, -7]}]
CUE[0] = 242
S("lapices", 242, "ball", [A("rita", 0, -14, 0, "dotSmile", clips=[("walk", -900)], path=RP2, talk=False), A("ivan", -5, -6, 60, "blank", talk=False), A("sofi", 5, -6, -60, "blank", talk=False)],
  cam([0, 4.4, -9], [2.5, 5.6, 6], push=0.15), vfx=[props(*PENCIL(-0.9, 3.6, -13.2), *PENCIL(0.9, 3.6, -13.2, -30), keys=MOVE(0, L(249), [0, 0, 7]))],
  crowds=[crowd([-13, -22, -4, -16], 24, "water", 0, 0, 41, mood="stunned"), crowd([4, -22, 13, -16], 24, "fire", 0, 0, 42, mood="stunned")], sfx=[P("pop_soft_in", 246)])
CUE[0] = 249
S("hora", 249, "ball", [A("rita", 0, -7, 0, "smug", talk=True)], close(0, -7, side=1.3, push=0.05), vfx=[props(*BAG(0, -7))], crowds=DANCE(43, 20, 0, "stunned"))
CUE[0] = 253
S("error", 253, "ball", [A("rita", 0, -8, 0, "dotSmile", faces=[(257, "neutralTalk")], talk=True), A("ivan", -3, -5.5, 45, "blank", talk=False), A("sofi", 3, -5.5, -45, "blank", talk=False)],
  med(0, -7, side=2, dist=12, push=0.2), vfx=[props(*BAG(0, -8))], crowds=DANCE(44, 20, 0, "stunned"))
CUE[0] = 261
S("cielo2", 261, "ball", [A("rita", 0, -7, 0, "smug", clips=[("pointUp", 263)], talk=True, look=[0, 0.1])], cam([0, 5.2, -7], [-1.6, 3.6, 1.2], push=0.06), vfx=[props(*BAG(0, -7))], crowds=DANCE(45, 20, 0, "stunned"), sfx=[P("pop_c", 263)])
CUE[0] = 269
S("quien", 269, "ball", [A("ivan", -3, -5.5, 30, "worried", faces=[(273, "neutralTalk")], talk=[269, 272])], close(-3, -5.5, side=1.3, push=0.05), crowds=DANCE(46, 20, 0, "stunned"))
CUE[0] = 274
S("ustedes", 274, "ball", [A("rita", 0, -7, 0, "dotSmile", faces=[(274, "happyArcs")], talk=[274, 274])], close(0, -7, side=-1.0, dist=7.6, push=0.06), crowds=DANCE(47, 20, 0, "stunned"), sound="hit", sfx=[P("bell_pop", at=4)])

# ================================================================ F. writing (275-304)
CUE[0] = 275
S("tomo", 275, "ball", [A("sofi", 3, -5.5, -30, "dotSmile", clips=[("reachForward", 276)], talk=False)], close(3, -5.5, side=-1.3, push=0.05), vfx=[props(*PENCIL(2.6, 3.6, -4.7), **{"from": L(277)})], crowds=DANCE(48, 20, 0, "stunned"), sfx=[P("pop_soft", 277)])
CUE[0] = 279
S("otro", 279, "ball", [A("ivan", -3, -5.5, 30, "dotSmile", clips=[("reachForward", 280)])], close(-3, -5.5, side=1.3, push=0.05), vfx=[props(*PENCIL(-2.6, 3.6, -4.7, -30), **{"from": L(281)})], crowds=DANCE(49, 20, 0, "stunned"), sfx=[P("pop_b", 281)])
CUE[0] = 283
S("espalda", 283, "ball", [A("ivan", -0.8, -6, 270, "blank", clips=[HELD("reachForward")]), A("sofi", 0.8, -6, 90, "blank", clips=[HELD("reachForward")], talk=False)], cam([0, 4.2, -6], [0.6, 5.0, 5], push=0.2),
  crowds=[crowd([-13, -20, 13, -13], 40, "water", 0, 0, 50, mood="stunned")], sfx=[P("whoosh_quick", at=2)])
ROWS = lambda n: [dict(shape="box", pos=[0.3, 3.8 - 0.12 * k, -1.2], size=[0.6 - 0.1 * (k % 2), 0.05, 0.01], color=INKC) for k in range(n)]
CUE[0] = 287
S("escribimos", 287, "ball", [], cam([0.3, 3.7, -1.15], [0.55, 3.85, 1.6], push=0.08), vfx=[props(*HOLD(0, -2, 0))] + [props(r, **{"from": L(288) + 6 * k}) for k, r in enumerate(ROWS(4))],
  sfx=[P("loading_anim", 288, gain=-6)])
CUE[0] = 292
S("vuelta", 292, "ball", [A("ivan", -1.4, -6, 50, "nervous", clips=[HELD("reachForward")]), A("sofi", 1.4, -6, -50, "nervous", clips=[HELD("reachForward")], talk=False)], med(0, -6, side=2, dist=11, push=0.2, whip=7),
  vfx=[props(*HOLD(-1.4, -6, 50, True), *HOLD(1.4, -6, -50, True))], crowds=DANCE(51, 30, 0, "stunned"), sound="whoosh", sfx=[P("riser", at=L(300), lead=1.84, gain=-4)])
CUE[0] = 297
S("decia", 297, "ball", [A("sofi", 1.4, -6, -12, "bigHappy", clips=[HELD("presentPlate")], talk=False)], close(1.4, -6, side=-1.3, push=0.05), vfx=[props(*HOLD(1.4, -6, -12, True, y=3.4))], crowds=DANCE(52, 30, 0, "stunned"), sound="hit", sfx=[P("bell_pop", 300)])
CUE[0] = 301
S("sofi2", 301, "ball", [A("ivan", -1.4, -6, 12, "bigHappy", faces=[(304, "laugh")], clips=[HELD("presentPlate")])], close(-1.4, -6, side=1.3, push=0.05), vfx=[props(*HOLD(-1.4, -6, 12, True, y=3.4))], crowds=DANCE(53, 30, 0, "stunned"), sfx=[P("bell_pop", 304)])

# ================================================================ G. the town (305-327)
CUE[0] = 305
S("sonrio", 305, "ball", [A("rita", 0, -9, 0, "blank", faces=[(307, "bigHappy")], talk=False)], close(0, -9, side=1.0, push=0.06), vfx=[props(*BAG(0, -9))], crowds=DANCE(54, 24, 0, "calm"), sfx=[P("pop_soft_in", 307)])
CUE[0] = 314
S("banda", 314, "ball", [], wide(0, -10, side=-7, dist=24, h=11, ty=5, push=0.25, whip=8), crowds=DANCE(55, 36, 1.0), sound="whoosh", sfx=[P("crowd_cheer", at=L(316), dur=2.0, gain=-4)])
CUE[0] = 319
S("nadie2", 319, "ball", [A("ivan", -1.2, -4, 25, "laugh", clips=[("cheerLoop", 320)]), A("sofi", 1.2, -4.2, -25, "bigHappy", clips=[("cheerLoop", 320)], talk=False)], med(0, -4, side=2, dist=11.5, push=0.2), crowds=DANCE(56, 30, 1.0))
CUE[0] = 324
S("aplaudio", 324, "ball", [A("raul", -1.2, -8, 20, "laugh", clips=[("cheerLoop", 326)], talk=False), A("paola", 1.2, -8.2, -20, "bigHappy", talk=False)], close(0, -8, side=1.5, dist=9, push=0.06),
  crowds=DANCE(57, 24, 1.0), sfx=[P("crowd_cheer", 327, dur=1.4, gain=-8)])

# ================================================================ H. coda (328-366), dusk
CUE[0] = 328
S("ahora", 328, "plazaL", [], cam([0, 4, -8], [1, 2.4, 10], push=0.22, whip=-8), crowds=[crowd([-14, -18, 14, -3], 54, "water", 0, 0, 58, mood="worried"), crowd([-14, -18, 14, -3], 30, "fire", 0, 0, 59, mood="worried")],
  sound="whoosh", sfx=[P("transition", at=0), P("riser_fear", at=L(340), lead=2.5, gain=-6)])
RUNV = [{"u": 0, "pos": [0, -2]}, {"u": 1, "pos": [-9, 2]}]
CUE[0] = 340
S("caiga", 340, "plazaL", [A("vecino1", 0, -2, None, "scream", clips=[("runLeaning", -900)], path=RUNV, talk=False)], cam([-3, 4.2, -1], [3, 5.2, 10], push=0.1), vfx=[FALLING(0.6, -2, y0=10, y1=4, f0=0, f1=40)],
  crowds=SIDES(60, "panic", 0, 18), sfx=[P("crowd_panic", at=0, dur="shot", gain=-8), P("whoosh_quick", at=6)])
CUE[0] = 345
S("todos", 345, "plazaL", [A("vecina2", -1.4, -2, 8, "bigHappy", clips=[HELD("presentPlate")], talk=False), A("vecino1", 1.4, -2.2, -8, "laugh", clips=[HELD("presentPlate")], talk=False)], med(0, -2, side=2, dist=11.5, push=0.2),
  vfx=[props(*HOLD(-1.4, -2, 8, y=3.4), *HOLD(1.4, -2.2, -8, y=3.4))], crowds=SIDES(61, "cheer", 0.5, 20), sfx=[P("pop_b", 346), P("pop_c", 348)])
CUE[0] = 350
S("descolgo", 350, "officeN", [A("rita", -4.6, -8.4, 125, "dotSmile", clips=[("reachForward", 352)], talk=False)], cam([-4, 5.0, -9.4], [2.5, 5.4, -4.5], push=0.15),
  vfx=[props(*FRAME(-4, 5.6, -10.75)[:2]), props(FRAME(-4, 5.6, -10.75)[2], keys=[{"f": 0, "pos": [0, 0, 0]}, {"f": L(355), "pos": [0, 0, 0]}, {"f": L(357), "pos": [0, -1.6, 1.4], "ease": "out"}])],
  sfx=[P("transition", at=0), P("whoosh_quick", 355)])
CUE[0] = 358
S("escribio", 358, "officeN", [A("rita", -4, -3.5, 10, "smug", clips=[("reachForward", 359)], talk=False)], close(-4, -3.5, side=1.3, push=0.05),
  vfx=[props(*TABLE(-4, -1.6, 4, 1.6, 2.4), *LETTER(-3.6, 2.42, -1.5, rotX=90), *PENCIL(-3.2, 2.7, -1.4, 60))] + [props(dict(shape="box", pos=[-3.6, 2.44, -1.5 - 0.1 + 0.12 * k], size=[0.6, 0.01, 0.05], color=INKC), **{"from": L(362) + 6 * k}) for k in range(2)],
  sfx=[P("loading_soft", 361, gain=-4)])
CUE[0] = 366
S("vacaciones", 366, "officeN", [A("rita", -4, -3.5, 10, "bigHappy", faces=[(366, "laugh")], clips=[HELD("castUpBoth")], talk=False)], med(-4, -3.5, side=2.5, dist=11, push=0.2),
  vfx=[props(*SUITCASE(-1.4, -3.2), *LETTER(-4, 5.4, -2.6, written=True))], sound="hit", sfx=[P("bell_pop", at=0), P("money", at=6, gain=-8), P("crowd_cheer", at=10, dur=1.5, gain=-12)])

# ---------------------------------------------------------------- faces stay alive: give one-face actors a second face half-way
cues = [s["cue"] for s in shots] + [len(W)]
for i, s in enumerate(shots):
    n = (fr(cues[i + 1]) if cues[i + 1] < len(W) else fr(len(W) - 1) + 32) - fr(s["cue"])
    for a in s["actors"]:
        if len(a["faces"]) == 1 and n > 30:
            a["faces"].append({"f": n // 2, "v": PAIR.get(a["faces"][0]["v"], "blank")})
    # word-cued sounds are absolute word indices: make them relative frames
    for x in s.get("sfx", []):
        if "word" in x: x["at"] = fr(x.pop("word")) - fr(s["cue"])
        x["at"] = max(0, x.get("at", 0)) if x.get("lead") is None else x.get("at", 0)

story = {"audio": "audio/carta-en-blanco.wav", "names": ["Iván", "Raúl", "Paola", "Doña", "Rita", "Sofi"], "sfx": [], "endHoldFrames": 40, "cast": json.load(open(os.path.join(HERE, "cast.json"))), "shots": shots}
json.dump(story, open(os.path.join(HERE, "story.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print(f"{len(shots)} shots")
