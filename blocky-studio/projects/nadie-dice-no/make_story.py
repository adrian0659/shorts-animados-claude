"""Writes story.json for 'En este pueblo nadie puede decir no'. One line per shot, cued on the word it starts on.
usage: python projects/nadie-dice-no/make_story.py   (run from the studio folder)"""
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
NICOS = {"beto"}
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
    if not to: p1[0] += 0.7 * (1 if p0[0] >= t[0] else -1) * (-1 if len(shots) % 2 else 1)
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
WOOD, INK, RED = "#c8a878", "#2a2420", "#c8302c"
SX, SZ = 4.5, -27.0          # the old sign at the town entrance (far end of the street), facing the camera
def LETTERS(x, y, z, col, **kw):
    it = [dict(shape="box", pos=[x - 1.45, y, z], size=[0.26, 1.5, 0.06], color=col), dict(shape="box", pos=[x - 0.45, y, z], size=[0.26, 1.5, 0.06], color=col),
          dict(shape="box", pos=[x - 0.95, y, z], size=[0.26, 1.75, 0.06], color=col, rotZ=33),
          dict(shape="box", pos=[x + 0.45, y, z], size=[0.26, 1.5, 0.06], color=col), dict(shape="box", pos=[x + 1.45, y, z], size=[0.26, 1.5, 0.06], color=col),
          dict(shape="box", pos=[x + 0.95, y + 0.62, z], size=[1.0, 0.26, 0.06], color=col), dict(shape="box", pos=[x + 0.95, y - 0.62, z], size=[1.0, 0.26, 0.06], color=col)]
    for i in it: i.update(kw)
    return it
def SIGN(state="old", reveal=None, x=SX, z=SZ, y=5.2, barKeys=None):
    """old: faded word under a red strike; reveal=f: the letters darken from local frame f; clean: repainted, no strike"""
    wood = "#e2c48c" if state == "clean" else WOOD
    it = [dict(shape="box", pos=[x - 1.9, 2.6, z - 0.2], size=[0.32, 5.2, 0.32], color="#5a3a26"), dict(shape="box", pos=[x + 1.9, 2.6, z - 0.2], size=[0.32, 5.2, 0.32], color="#5a3a26"),
          dict(shape="box", pos=[x, y, z], size=[4.6, 2.6, 0.25], color=wood), dict(shape="box", pos=[x, y + 1.38, z], size=[4.9, 0.18, 0.35], color="#6a4a30")]
    if state == "clean": it += LETTERS(x, y, z + 0.14, "#2f7a3a")
    else:
        it += LETTERS(x, y, z + 0.14, "#bd9f70")
    out = [props(*it)]
    if state != "clean" and reveal is not None: out.append(props(*LETTERS(x, y, z + 0.16, INK), **{"from": reveal}))
    if state != "clean": out.append(props(dict(shape="box", pos=[x, y, z + 0.22], size=[4.2, 0.34, 0.06], color=RED, rotZ=-12), **({"keys": barKeys} if barKeys else {})))
    return out
def COW(x, z, d=1, keys=None):
    W_, B_ = "#f2f0ea", "#1e1c1c"
    it = [dict(shape="box", pos=[x, 1.7, z], size=[2.2, 1.2, 1.1], color=W_), dict(shape="box", pos=[x + 1.4 * d, 2.2, z], size=[0.8, 0.8, 0.75], color=W_),
          dict(shape="box", pos=[x + 1.86 * d, 2.02, z], size=[0.3, 0.42, 0.62], color="#e8a0a8"),
          dict(shape="box", pos=[x + 1.62 * d, 2.36, z + 0.39], size=[0.14, 0.14, 0.02], color=B_), dict(shape="box", pos=[x + 1.62 * d, 2.36, z - 0.39], size=[0.14, 0.14, 0.02], color=B_),
          dict(shape="box", pos=[x + 1.3 * d, 2.72, z + 0.26], size=[0.12, 0.32, 0.12], color="#efe2c0"), dict(shape="box", pos=[x + 1.3 * d, 2.72, z - 0.26], size=[0.12, 0.32, 0.12], color="#efe2c0"),
          dict(shape="box", pos=[x - 0.4, 1.95, z + 0.56], size=[0.7, 0.55, 0.02], color=B_), dict(shape="box", pos=[x + 0.5, 1.5, z + 0.56], size=[0.5, 0.4, 0.02], color=B_),
          dict(shape="box", pos=[x + 0.2, 1.9, z - 0.56], size=[0.8, 0.5, 0.02], color=B_), dict(shape="box", pos=[x - 0.3, 2.31, z], size=[0.6, 0.02, 0.5], color=B_),
          dict(shape="box", pos=[x - 1.15 * d, 1.6, z], size=[0.1, 0.9, 0.1], color=W_)]
    it += [dict(shape="box", pos=[x + sx * 0.75, 0.55, z + sz * 0.35], size=[0.3, 1.1, 0.3], color=W_) for sx in (-1, 1) for sz in (-1, 1)]
    return props(*it, **({"keys": keys} if keys else {}))
def CART(x, z, load=(), keys=None):
    it = [dict(shape="box", pos=[x, 1.4, z], size=[3.6, 0.5, 2.0], color="#8a5a32"), dict(shape="box", pos=[x, 1.95, z + 0.95], size=[3.6, 0.6, 0.12], color="#6a4226"),
          dict(shape="box", pos=[x, 1.95, z - 0.95], size=[3.6, 0.6, 0.12], color="#6a4226"), dict(shape="box", pos=[x + 2.4, 1.2, z], size=[1.4, 0.14, 0.14], color="#5a3a26")]
    it += [dict(shape="cyl", pos=[x + sx * 1.1, 0.75, z + sz * 1.1], size=[0.75, 0.2], color="#3a2a1c", rotX=90) for sx in (-1, 1) for sz in (-1, 1)]
    return props(*it, *load, **({"keys": keys} if keys else {}))
def LOOT(x, z):   # what Ramos has taken: chairs, a crate, a toy house
    return [dict(shape="box", pos=[x - 1.0, 2.2, z], size=[0.9, 1.0, 0.9], color="#c89a5a"), dict(shape="box", pos=[x + 0.2, 2.5, z - 0.2], size=[1.0, 1.6, 0.9], color="#e8dcc8"),
            dict(shape="box", pos=[x + 0.2, 3.5, z - 0.2], size=[1.2, 0.5, 1.1], color="#c8382c", rotZ=8), dict(shape="box", pos=[x + 1.2, 2.3, z + 0.3], size=[0.7, 1.2, 0.7], color="#2f8f83")]
def TOPHAT(x, z, y=5.06, keys=None):
    return props(dict(shape="cyl", pos=[x, y, z], size=[0.92, 0.08], color="#f0c63a", glow=0.25), dict(shape="cyl", pos=[x, y + 0.52, z], size=[0.6, 0.62, 1.0], color="#f0c63a", glow=0.25),
                 dict(shape="cyl", pos=[x, y + 0.16, z], size=[0.63, 0.2], color="#7a1e3a"), **({"keys": keys} if keys else {}))
def FLAN(x, y, z): return [dict(shape="cyl", pos=[x, y + 0.03, z], size=[0.7, 0.06], color="#f6f4ef"), dict(shape="cyl", pos=[x, y + 0.28, z], size=[0.42, 0.48, 0.44], color="#e8b860"),
                           dict(shape="cyl", pos=[x, y + 0.52, z], size=[0.43, 0.07], color="#8a4a1e"), dict(shape="cyl", pos=[x, y + 0.62, z], size=[0.1, 0.14], color="#d02838")]
MOVE = lambda f0, f1, d: [{"f": f0, "pos": [0, 0, 0]}, {"f": f1, "pos": list(d), "ease": "linear"}]
FALL_BAR = lambda at: [{"f": 0, "pos": [0, 0, 0]}, {"f": at, "pos": [0, 0, 0]}, {"f": at + 6, "pos": [0, -0.3, 0], "rot": [0, 0, -10]}, {"f": at + 16, "pos": [0, -5.05, 0], "ease": "in"}, {"f": at + 19, "pos": [0, -4.8, 0], "ease": "out"}, {"f": at + 22, "pos": [0, -5.05, 0], "ease": "in"}]

STREET_DRESS = stall(-6.6, -14, "#c8382c", 8) + stall(10.5, -18, "#2f8f83", -10) + stall(-6.2, -40, "#e8b83a", 5) + barrel(-8.4, -3) + barrel(-7.2, -3.6) + barrel(9.5, -8)
PLAZA_DRESS = stall(-10.5, -16, "#c8382c", 20) + stall(11, -18, "#2f8f83", -20) + barrel(-6.5, -22) + barrel(-5.2, -23) + barrel(8, -24)
SHELF = [dict(shape="box", pos=[-10.5, 3.2, -10], size=[5, 6.4, 1.4], color="#8a5a3a"), dict(shape="box", pos=[-10.5, 4.3, -9.25], size=[4.6, 0.15, 0.2], color="#5a3a26"),
         dict(shape="cyl", pos=[7.4, 5.1, -10.6], size=[0.4, 0.8], color="#4a7a9a"), dict(shape="box", pos=[8.5, 4.6, -10.6], size=[4.2, 0.2, 0.9], color="#6a4a30"),
         dict(shape="cyl", pos=[-2, 9.1, -5], size=[0.35, 0.7, 1.0], color="#e8b83a", glow=0.5), dict(shape="box", pos=[-2, 0.03, -4], size=[11, 0.06, 7], color="#9a3a34")]
COURT_DRESS = barrel(-9, -18) + barrel(-7.8, -19) + barrel(9.5, -17) + [dict(shape="box", pos=[-12, 1, -16], size=[3, 2, 2], color="#7a5a3a")]
SCENES["streetL"] = dict(set="fireStreet", setParams={"bowls": None}, look="DAY_SUN", lookOverrides=LATE, shadow={"focus": [0, 0, -8], "extent": 44})
SCENES["plazaL"] = dict(set="tabletPlaza", look="DAY_COOL", lookOverrides=LATE, shadow={"focus": [0, 0, -4], "extent": 30})
SCENES["streetM"] = dict(set="fireStreet", setParams={"bowls": None}, look="DAY_SUN", lookOverrides={**DAY, "post": MEMORY["post"]}, shadow={"focus": [0, 0, -8], "extent": 44})
DRESS = {"street": STREET_DRESS, "streetL": STREET_DRESS, "streetM": STREET_DRESS, "plaza": PLAZA_DRESS, "plazaL": PLAZA_DRESS, "kitchen": SHELF, "kitchenL": SHELF, "court": COURT_DRESS}
def SIDES(seed=1, mood="calm", cheer=0.0, n=24, z0=-14, z1=2, fac=45):
    """townsfolk either side of the middle, turned toward it"""
    return [crowd([-15, z0, -6, z1], n, "water", fac, cheer, seed, mood=mood), crowd([6, z0, 15, z1], n, "fire", -fac, cheer, seed + 3, mood=mood)]
def STREETFOLK(seed=1, mood="calm", walk=0.4):
    w = dict(mood=mood, walk=walk, walkDir=0, bothWays=True)
    return [crowd([-8, -60, -2, -8], 22, "water", 0, 0, seed, **w), crowd([7, -60, 12, -8], 18, "fire", 0, 0, seed + 7, **w)]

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
# ================================================================ A. the town (0-27)
CUE[0] = 0
S("pueblo", 0, "plaza", [A("vecino1", -3, -2, 20, "bigHappy", look=[0, -0.05]), A("vecina2", 3, -3, -20, "happyArcs", look=[0, -0.05])],
  wide(0, -4, side=8, dist=26, h=10, whip=-9, push=0.25), vfx=[COW(-9, -8, 1), COW(9, -10, -1)], crowds=SIDES(1, "calm", 0.2, 30, -20, -6, 20), sound="whoosh", sfx=[P("whoosh_air", at=0), P("moo", at=8, gain=-12)])
CUE[0] = 3
S("nadie", 3, "street", [A("vecino3", 0, -6, 15, "neutralTalk", faces=[(6, "angryTalk")], clips=[("shrugOut", 6)], talk=True)], med(0, -6, push=0.22),
  crowds=STREETFOLK(2), sfx=[P("pop_soft_in", 6)])
CUE[0] = 7
S("pide", 7, "street", [A("vecina2", -1.6, -8, 30, "neutralTalk", clips=[("reachForward", 10)], talk=True), A("panadera", 1.8, -8.4, -30, "blank", look=[-0.1, 0])],
  med(0, -8, side=2, dist=11, push=0.2), vfx=[props(*FLAN(-0.2, 3.2, -7.4), appear=0)], crowds=STREETFOLK(3))
CUE[0] = 12
S("boca", 12, "street", [A("panadera", 0, -8, 0, "blank", faces=[(14, "bigHappy")], clips=[("presentPlate", 14)], talk=[14, 16])], close(0, -8, push=0.06), sfx=[P("pop_b", 14)])
CUE[0] = 17
S("hermana", 17, "kitchen", [A("vecina2", -5.8, -3.6, 35, "smug", clips=[("reachForward", 21)], talk=True), A("vecino3", -1.8, -4.2, -35, "bigHappy", talk=False)],
  cam([-3.8, 3.8, -3], [-1.0, 4.8, 6.5], push=0.15), vfx=[props(*TABLE(-3.8, -1.4, 4.2, 2, 2.4), *FLAN(-2.6, 2.4, -1.2))], sfx=[P("transition", at=0)], sound="whoosh")
CUE[0] = 25
S("das", 25, "kitchen", [A("vecino3", -3.6, -4, 10, "bigHappy", faces=[(27, "deadpan")], talk=False)], cam([-3.6, 4.6, -4], [-2.6, 4.8, 4.2], push=0.05),
  vfx=[props(*TABLE(-3.6, -1.8, 4, 2, 2.4)), props(*FLAN(-3.4, 2.4, -1.4), keys=MOVE(4, 16, [-3.5, 0, 0]))], sfx=[P("whoosh_quick", at=4)])

# ================================================================ B. Beto (28-66)
CUE[0] = 28
S("beto", 28, "street", [A("beto", 1, -6, 10, "smug", clips=[("shrugOut", 30)])], med(1, -6, side=-3, push=0.25, whip=8), crowds=STREETFOLK(4), sound="whoosh", sfx=[P("pop_soft_in", 30)])
CUE[0] = 31
S("unico", 31, "street", [A("beto", 0, -10, 0, "deadpan", faces=[(35, "angryTalk")])], close(0, -10, push=0.06), crowds=[crowd([-8, -40, 12, -16], 30, "water", 0, 0.6, 5, mood="cheer")],
  vfx=[COW(7, -20, -1)])
CUE[0] = 40
S("pastel", 40, "kitchen", [A("panadera", -6, -3.4, 40, "bigHappy", clips=[("presentPlate", 41)], talk=False), A("beto", -1.8, -4.2, -35, "blank", look=[-0.1, -0.05])],
  cam([-3.8, 3.8, -3], [-0.6, 4.8, 6.5], push=0.18), vfx=[props(*TABLE(-3.8, -1.4, 4.2, 2, 2.4), *CAKE(-4.6, 2.4, -1.2)), *[{"type": "flame", "pos": [-4.6 + dx, 3.65, -1.2 + dz], "size": 0.35, "light": 0} for dx, dz in ((-0.4, 0), (0, 0.2), (0.4, 0))]],
  sfx=[P("transition", at=0), P("pop_c", 41)])
CUE[0] = 43
S("digono", 43, "kitchen", [A("beto", -3.6, -4, 10, "deadpan", faces=[(46, "angryTalk")], clips=[("shrugOut", 46)])], close(-3.6, -4, side=1.0, push=0.05), sfx=[P("bell_pop", 46)], sound="hit")
CUE[0] = 47
S("roto", 47, "kitchen", [A("ana", -5.6, -3.6, 30, "smug", faces=[(52, "laugh")], talk=True), A("beto", -1.6, -4.6, -30, "deadpan", talk=False)],
  cam([-3.6, 4.0, -3.8], [-1.6, 4.9, 5.4], push=0.15), vfx=[props(*TABLE(-3.6, -0.8, 4.2, 1.6, 2.0))], sfx=[P("pop_soft", 49)])

# ================================================================ C. the sign (54-66)
CUE[0] = 54
S("entrada", 54, "street", [], wide(2, -22, side=-4, dist=26, h=8, ty=5, push=0.25, whip=8), vfx=SIGN(), crowds=STREETFOLK(6), sound="whoosh", sfx=[P("transition", at=0)])
CUE[0] = 59
S("cartel", 59, "street", [], cam([SX, 5.0, SZ], [SX + 1.6, 4.6, SZ + 8.5], push=0.08), vfx=SIGN(), crowds=STREETFOLK(7), sfx=[P("riser", at=L(67), lead=1.84)])

# ================================================================ D. Ramos (67-93)
RP = [{"u": 0, "pos": [-1.5, -40]}, {"u": 1, "pos": [-1.5, -30]}]
CUE[0] = 67
S("llego", 67, "street", [A("ramos", -1.5, -40, 0, "smug", clips=[("walk", -900)], path=RP, talk=False)],
  track([-1.5, 4.6, -36], [-3.0, 5.2, -21], [0, 0, 9]), vfx=[*SIGN(), CART(-6.5, -46, LOOT(-6.5, -46), keys=MOVE(0, 60, [0, 0, 10])), COW(2, -48, 1, keys=MOVE(0, 60, [0, 0, 10]))],
  crowds=[crowd([-13, -30, -7, -14], 16, "water", 120, 0, 8, mood="stunned"), crowd([8, -26, 13, -12], 14, "fire", 200, 0, 9, mood="stunned")], sound="hit", sfx=[P("whoosh_short", at=0)])
CUE[0] = 72
S("brillante", 72, "street", [A("ramos", 0, -10, 0, "smug", faces=[(75, "bigHappy")], clips=[("handUpQuick", 74)], talk=False)], close(0, -10, side=-1.2, push=0.06),
  vfx=[{"type": "embers", "count": 40, "box": [3, 2, 1.5], "centre": [0, 6.4, -9.8], "size": 0.12, "gain": 1.6, "rise": 0.6}], crowds=STREETFOLK(10, "stunned", 0.0), sfx=[P("bell_pop", 74), P("money", 74, gain=-6)])
CUE[0] = 76
S("vacas", 76, "plaza", [A("ramos", 0, -4, 0, "smug", faces=[(78, "neutralTalk")], clips=[("castUpBoth", 77)], talk=True)], med(0, -4, push=0.22, whip=-8),
  vfx=[COW(-6, -10, 1), COW(6.5, -12, -1)], crowds=SIDES(11, "stunned", 0, 22), sound="whoosh")
CUE[0] = 80
S("todos", 80, "plaza", [A("alcalde", -2.2, 0, 15, "bigHappy", talk=[81, 83]), A("vecino1", 2.2, 0.4, -15, "bigHappy", clips=[("armsUp", 82)])],
  med(0, 0, side=1.5, dist=12.5, push=0.18), vfx=[COW(-8, -8, 1, keys=MOVE(0, 50, [3, 0, 0]))],
  crowds=[crowd([-14, -16, 14, -4], 44, "water", 0, 0.8, 12, mood="cheer"), crowd([-14, -16, 14, -4], 26, "fire", 0, 0.8, 13, mood="cheer")], sfx=[P("crowd_cheer", at=L(82), dur=1.0, gain=-4), P("moo", at=12, gain=-10)])
CUE[0] = 84
S("casas", 84, "plaza", [A("ramos", 0, -4, 10, "smug", faces=[(86, "bigHappy")], clips=[("pointUp", 85)], talk=True)], close(0, -4, push=0.06), sfx=[P("pop_c", 85)])
CUE[0] = 88
S("si1", 88, "street", [A("vecino3", -1.6, -6, 25, "bigHappy", talk=True), A("vecina2", 1.8, -6.4, -25, "bigHappy", clips=[("armsUp", 88)], talk=False)],
  med(0, -6, push=0.2, whip=7), vfx=[CART(6, -14, LOOT(6, -14))], crowds=STREETFOLK(14, "cheer"), sound="whoosh", sfx=[P("pop_b", at=0)])
CUE[0] = 89
S("castillo", 89, "court", [A("ramos", 0, -10, 0, "bigHappy", clips=[("castUpBoth", 89)], talk=True)], wide(0, -12, side=6, dist=24, h=9, ty=6, push=0.25),
  vfx=[props(*COURT_DRESS)], crowds=SIDES(15, "stunned", 0, 24, -18, -4, 30), sfx=[P("transition", at=0)], sound="whoosh", dress=False)
CUE[0] = 93
S("si2", 93, "court", [A("alcalde", 0, -8, 10, "bigHappy", faces=[(93, "bigHappy")], talk=True)], close(0, -8, push=0.06), crowds=SIDES(16, "stunned", 0, 18, -18, -6, 30), sfx=[P("pop_soft", at=0)])

# ================================================================ E. the reveal (94-123)
CUE[0] = 94
S("mire", 94, "street", [A("beto", SX - 1.5, SZ + 7, 185, "worried", look=[0.05, 0.05], talk=False)], cam([SX - 1.5, 4.6, SZ + 7], [SX - 0.5, 5.0, SZ + 1.8], push=0.05),
  vfx=SIGN(), crowds=[crowd([-8, -22, -2, -6], 18, "water", 0, 0, 17, mood="cheer")], sfx=[P("riser", at=L(105), lead=1.84)])
CUE[0] = 98
S("letras", 98, "street", [], cam([SX, 5.2, SZ], [SX - 1.2, 5.0, SZ + 7.0], push=0.12), vfx=SIGN(reveal=L(101)), sfx=[P("loading_soft", 101, gain=-4)])
CUE[0] = 105
S("N", 105, "street", [], cam([SX - 0.95, 5.2, SZ], [SX - 0.95, 5.2, SZ + 3.4], push=0.04), vfx=SIGN(reveal=-5), sound="hit", sfx=[P("bell_pop", at=0)])
CUE[0] = 106
S("O", 106, "street", [], cam([SX + 0.95, 5.2, SZ], [SX + 0.95, 5.2, SZ + 3.4], push=0.04), vfx=SIGN(reveal=-5), sound="hit", sfx=[P("bell_pop", at=0)])
CUE[0] = 107
S("robo", 107, "streetM", [], wide(SX, SZ, side=-3, dist=16, h=6, ty=5, push=0.2), vfx=[*SIGN(reveal=-5), props(dict(shape="box", pos=[SX, 0.02, SZ + 3], size=[7, 0.04, 4], color="#3a2e28"))],
  crowds=[crowd([-8, -40, 12, -8], 20, "water", 0, 0, 18, mood="stunned")], sfx=[P("transition", at=0), P("riser_fear", at=L(116), lead=2.0)])
CUE[0] = 116
S("ultimo", 116, "street", [A("beto", SX - 1.5, SZ + 7, 180, "hollowShock", faces=[(120, "angryFrown")], look=[0, 0.02])], cam([SX - 1.5, 4.7, SZ + 7], [SX - 0.6, 4.9, SZ + 1.6], push=0.04),
  vfx=SIGN(reveal=-5), sfx=[P("pop_soft_in", 120)])

# ================================================================ F. the question (124-142)
CUE[0] = 124
S("sonrio", 124, "plaza", [A("ramos", 0, -4, 10, "smug", faces=[(126, "bigHappy")], talk=False)], close(0, -4, side=-1.0, push=0.06, whip=-7), crowds=SIDES(19, "stunned", 0, 20), sound="whoosh")
CUE[0] = 127
S("pregunta", 127, "plaza", [A("ramos", -1.8, -4, 30, "smug", clips=[("reachForward", 130)], talk=True), A("beto", 1.8, -3, -40, "worried", talk=False)],
  med(0, -3.5, side=1.5, dist=12, push=0.18), crowds=SIDES(20, "stunned", 0, 22), vfx=[CART(-8, -12, LOOT(-8, -12))])
CUE[0] = 134
S("miraba", 134, "plaza", [], cam([0, 3.0, -10], [0.5, 8.5, 9], push=0.2), crowds=[crowd([-14, -16, 14, -4], 46, "water", 0, 0, 21, mood="stunned"), crowd([-14, -16, 14, -4], 30, "fire", 0, 0, 22, mood="stunned")],
  vfx=[COW(-9, -18, 1), COW(9, -18, -1)])
CUE[0] = 139
S("boca", 139, "plaza", [A("beto", 0, -3, 0, "nervous", faces=[(141, "blank")], talk=False)], close(0, -3, side=0.6, push=0.05, shake=RUMBLE(0, 40)), crowds=SIDES(23, "stunned", 0, 14), sfx=[P("clock_tick", at=0, gain=-6)])
CUE[0] = 142
S("NO", 142, "plaza", [A("beto", 0, -3, 0, "angryTalk", faces=[(142, "grittedAngry")], clips=[("castForward", 142)], talk=[142, 142])], close(0, -3, side=0.6, push=0.0, shake=IMPACT(0, 0.9)),
  crowds=SIDES(24, "stunned", 0, 14), sound="hit", sfx=[P("riser_burst", at=0)])

# ================================================================ G. the town says no (143-170)
CUE[0] = 143
S("raya", 143, "street", [], cam([SX, 4.0, SZ], [SX + 2.5, 4.6, SZ + 9], push=0.1), vfx=SIGN(reveal=-5, barKeys=FALL_BAR(L(147))), sfx=[P("whoosh_quick", 147), P("click", 149, gain=4)])
CUE[0] = 150
S("ana", 150, "plaza", [A("ana", 0, -3, 0, "angryTalk", talk=[151, 153], clips=[("shrugOut", 152)])], close(0, -3, side=-1.0, push=0.06), crowds=SIDES(25, "angry", 0, 14), sfx=[P("pop_b", at=0)])
CUE[0] = 154
S("alcalde", 154, "plaza", [A("alcalde", 0, -3, 0, "angryTalk", talk=[156, 158], clips=[("castUpBoth", 156)])], close(0, -3, side=1.0, push=0.06), crowds=SIDES(26, "angry", 0, 14), sfx=[P("pop_c", at=0)])
CUE[0] = 159
S("vacas", 159, "plaza", [], cam([0, 2.4, -4], [2.5, 3.0, 5], push=0.1), vfx=[COW(-1.5, -4, 1, keys=[{"f": 0, "pos": [0, 0, 0]}, {"f": L(162), "pos": [0, 0, 0]}, {"f": L(162) + 4, "pos": [0, 0.35, 0], "ease": "out"}, {"f": L(162) + 9, "pos": [0, 0, 0], "ease": "in"}]),
  COW(2.5, -6, -1, keys=[{"f": 0, "pos": [0, 0, 0]}, {"f": L(163), "pos": [0, 0, 0]}, {"f": L(163) + 4, "pos": [0, 0.35, 0], "ease": "out"}, {"f": L(163) + 9, "pos": [0, 0, 0], "ease": "in"}])],
  crowds=SIDES(27, "angry", 0, 16, -18, -8), sfx=[P("moo", 161, gain=0), P("moo", 163, gain=-4), P("pop_soft", 163)])
RUN = [{"u": 0, "pos": [0, -28]}, {"u": 1, "pos": [0, -8]}]
CUE[0] = 165
S("corre", 165, "street", [A("ramosSin", 0, -28, 0, "scream", clips=[("runLeaning", -900)], path=RUN, talk=False)], track([0, 4.4, -26], [2.0, 5.2, -12], [0, 0, 18]),
  vfx=[TOPHAT(0, -28, keys=[{"f": 0, "pos": [0, 0, 0]}, {"f": 6, "pos": [0.6, 1.8, -1.5], "rot": [30, 0, 20], "ease": "out"}, {"f": 16, "pos": [1.2, -4.6, -3.0], "rot": [90, 0, 30], "ease": "in"}])],
  crowds=[crowd([-9, -30, -3, -6], 18, "water", 90, 0.6, 28, mood="cheer"), crowd([4, -30, 10, -6], 16, "fire", -90, 0.6, 29, mood="cheer")], sound="whoosh", sfx=[P("crowd_cheer", at=0, dur="shot", gain=-6)])
CUE[0] = 168
S("sombrero", 168, "street", [], cam([1.2, 0.6, -3], [3.0, 2.2, 2.5], push=0.1), vfx=[TOPHAT(1.2, -3, y=0.05, keys=[{"f": 0, "pos": [0, 0, 0], "rot": [90, 0, 30]}])],
  crowds=STREETFOLK(30, "cheer"), sfx=[P("pop_soft", at=4)])

# ================================================================ H. coda (171-192), late afternoon
CUE[0] = 171
S("ahora", 171, "plazaL", [A("vecino1", -3, -2, 20, "bigHappy", talk=[171, 179]), A("vecina2", 3, -3, -20, "laugh", clips=[("cheerLoop", 175)])],
  wide(0, -4, side=-7, dist=24, h=9, push=0.25, whip=8), vfx=[COW(-9, -8, 1), *SIGN("clean", x=9, z=-12)], crowds=SIDES(31, "cheer", 0.5, 26, -20, -6, 20), sound="whoosh", sfx=[P("transition", at=0)])
CUE[0] = 180
S("ofrecio", 180, "kitchenL", [A("ana", -5.6, -3.6, 30, "dotSmile", clips=[("presentPlate", 183)], talk=False), A("beto", -1.6, -4.4, -30, "blank", faces=[(185, "happyArcs")], talk=False)],
  cam([-3.6, 4.0, -3.6], [-1.4, 4.9, 5.6], push=0.15), vfx=[props(*TABLE(-3.6, -0.8, 4.2, 1.6, 2.0), *FLAN(-4.2, 2.0, -0.6))], sfx=[P("transition", at=0), P("pop_soft_in", 183)])
CUE[0] = 186
S("dijesi", 186, "kitchenL", [A("beto", -3.6, -4, 10, "dotSmile", faces=[(190, "bigHappy"), (192, "laugh")], clips=[("reachForward", 190)])], close(-3.6, -4, side=1.0, push=0.05),
  vfx=[props(*TABLE(-3.6, -1.6, 4, 1.6, 2.4), *FLAN(-3.2, 2.4, -1.4))], sfx=[P("bell_pop", 191), P("crowd_cheer", 192, dur=1.5, gain=-8)])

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

story = {"audio": "audio/nadie-dice-no.wav", "names": ["Beto", "Ana", "Ramos"], "sfx": [], "endHoldFrames": 40, "cast": json.load(open(os.path.join(HERE, "cast.json"))), "shots": shots}
json.dump(story, open(os.path.join(HERE, "story.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print(f"{len(shots)} shots")
