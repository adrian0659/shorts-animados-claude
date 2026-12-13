"""Writes story.json for 'Tu sombrero elige tu oficio'. One line per shot, cued on the word it starts on.
usage: python projects/sombrero-taza/make_story.py   (run from the studio folder)"""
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
NICOS = {"nico", "nicoSin", "nicoCasco"}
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

GOLD, IRON, BRASS = "#d8a23a", "#2a2622", "#c9a43a"
GATE_Z = -23.2
HORN = None  # set below
def PORTCULLIS(keys=None):
    it = [dict(shape="box", pos=[k * 1.25, 6, GATE_Z], size=[0.28, 12, 0.28], color="#1a1614") for k in range(-3, 4)]
    it += [dict(shape="box", pos=[0, k * 2.4, GATE_Z], size=[9, 0.28, 0.28], color="#1a1614") for k in range(1, 5)]
    it += [dict(shape="box", pos=[0, 4.2, GATE_Z + 0.5], size=[1.9, 2.3, 0.7], color=IRON), dict(shape="box", pos=[0, 4.2, GATE_Z + 0.86], size=[1.5, 1.9, 0.05], color="#4a3a2e"),
           dict(shape="box", pos=[0, 4.0, GATE_Z + 0.9], size=[0.28, 0.7, 0.05], color="#050404"), dict(shape="cyl", pos=[0, 4.5, GATE_Z + 0.9], size=[0.22, 0.05], color="#050404", rotX=90)]
    return props(*it, **({"keys": keys} if keys else {}))
TINY = [3.12, 1.4, -23.75]
HORN = props(dict(shape="cyl", pos=[0, 23.6, -23.5], size=[0.35, 1.6, 4.5], color=BRASS, rotZ=90), dict(shape="cyl", pos=[2.4, 23.6, -23.5], size=[1.62, 0.12], color="#a8842a", rotZ=90), dict(shape="box", pos=[0, 22.8, -23.5], size=[0.3, 1.2, 0.3], color="#3a2a20"))
def TINYLOCK(rust=False):
    x, y, z = TINY
    return props(dict(shape="box", pos=[x, y, z], size=[0.42, 0.48, 0.3], color="#8a5a32" if rust else BRASS), dict(shape="cyl", pos=[x, y + 0.06, z + 0.16], size=[0.05, 0.02], color="#050404", rotX=90),
                 dict(shape="box", pos=[x, y - 0.06, z + 0.16], size=[0.04, 0.12, 0.02], color="#050404"), dict(shape="box", pos=[x, 0.9, z - 0.36], size=[0.8, 1.8, 0.4], color="#5a4e48"))
def GATE(keys=None, rust=False): return [PORTCULLIS(keys), TINYLOCK(rust)]
def KEY(keys=None, x=TINY[0], y=TINY[1], z=TINY[2] + 0.42):
    it = [dict(shape="cyl", pos=[x, y + 0.06, z], size=[0.035, 0.5], color=GOLD, rotX=90), dict(shape="cyl", pos=[x, y + 0.06, z + 0.3], size=[0.08, 0.03], color=GOLD, rotZ=90),
          dict(shape="box", pos=[x + 0.05, y + 0.02, z - 0.18], size=[0.07, 0.08, 0.05], color=GOLD)]
    return props(*it, **({"keys": keys} if keys else {}))
def NECKKEY(x, z): return props(dict(shape="box", pos=[x, 3.55, z + 0.53], size=[0.16, 0.3, 0.04], color=GOLD), dict(shape="cyl", pos=[x, 3.8, z + 0.53], size=[0.1, 0.03], color=GOLD, rotX=90))
def TINYHAT(x, z, y=5.26, keys=None, color="#1e1c26"):
    it = [dict(shape="cyl", pos=[x, y, z], size=[0.38, 0.06], color=color), dict(shape="cyl", pos=[x, y + 0.2, z], size=[0.24, 0.38, 0.25], color=color), dict(shape="cyl", pos=[x, y + 0.08, z], size=[0.258, 0.1], color=GOLD)]
    return props(*it, **({"keys": keys} if keys else {}))
def GIANT(x, z, y=5.18, keys=None):
    it = [dict(shape="cyl", pos=[x, y, z], size=[1.45, 0.12, 1.5], color="#9aa4ad"), dict(shape="cyl", pos=[x, y + 0.6, z], size=[0.75, 1.1, 1.17], color="#9aa4ad"),
          dict(shape="cyl", pos=[x, y + 0.15, z], size=[1.18, 0.22], color=BRASS), dict(shape="box", pos=[x, y + 1.3, z], size=[0.22, 0.5, 1.4], color=BRASS)]
    return props(*it, **({"keys": keys} if keys else {}))
def CHEF(x, z, y=4.98, keys=None): return props(dict(shape="cyl", pos=[x, y, z], size=[0.68, 0.3], color="#f6f4ef"), dict(shape="cyl", pos=[x, y + 0.55, z], size=[0.72, 0.8, 0.6], color="#f6f4ef"), **({"keys": keys} if keys else {}))
def FIREHAT(x, z, y=4.85, keys=None): return props(dict(shape="cyl", pos=[x, y, z], size=[0.98, 0.08], color="#d8322c"), dict(shape="cyl", pos=[x, y + 0.35, z], size=[0.55, 0.62, 0.72], color="#d8322c"),
                                                   dict(shape="box", pos=[x, y + 0.45, z + 0.66], size=[0.42, 0.46, 0.06], color="#e8c23a"), **({"keys": keys} if keys else {}))
def FALL(at, h=24): return [{"f": at - 14, "pos": [0, h, 0]}, {"f": at, "pos": [0, 0, 0], "ease": "in"}, {"f": at + 3, "pos": [0, 0.25, 0], "ease": "out"}, {"f": at + 6, "pos": [0, 0, 0], "ease": "in"}]
def CATBREAD(x, y, z): return [dict(shape="box", pos=[x, y, z], size=[1.3, 0.55, 0.9], color="#c88a3e"), dict(shape="box", pos=[x - 0.38, y + 0.42, z], size=[0.28, 0.35, 0.3], color="#c88a3e", rotZ=12),
                               dict(shape="box", pos=[x + 0.38, y + 0.42, z], size=[0.28, 0.35, 0.3], color="#c88a3e", rotZ=-12), dict(shape="box", pos=[x - 0.2, y + 0.1, z + 0.46], size=[0.1, 0.1, 0.02], color="#3a2414"),
                               dict(shape="box", pos=[x + 0.2, y + 0.1, z + 0.46], size=[0.1, 0.1, 0.02], color="#3a2414")]
def TABLE(x, z, w=5, d=2.6, h=2.6, col="#8a5a3a"): return [dict(shape="box", pos=[x, h - 0.15, z], size=[w, 0.3, d], color=col)] + [dict(shape="box", pos=[x + sx * (w / 2 - 0.3), (h - 0.3) / 2, z + sz * (d / 2 - 0.3)], size=[0.3, h - 0.3, 0.3], color="#5a3a26") for sx in (-1, 1) for sz in (-1, 1)]
def CAKE(x, y, z): return [dict(shape="cyl", pos=[x, y + 0.35, z], size=[0.9, 0.7], color="#f2d8e0"), dict(shape="cyl", pos=[x, y + 0.72, z], size=[0.92, 0.06], color="#e86aa0")] + \
                          [dict(shape="cyl", pos=[x + dx, y + 1.0, z + dz], size=[0.05, 0.5], color="#f6f4ef") for dx, dz in ((-0.4, 0), (0, 0.2), (0.4, 0))]
def BITS(x, y, z):
    it, k = [], 0
    for i in range(9):
        px, pz = x - 1.6 + (i % 5) * 0.75, z - 0.4 + (i // 5) * 0.6
        it.append(dict(shape="cyl", pos=[px, y + 0.12, pz], size=[0.09, 0.24], color="#9aa0a8") if i % 3 else dict(shape="box", pos=[px, y + 0.05, pz], size=[0.45, 0.06, 0.14], color=GOLD, rotY=30 * i))
    return it
SHELF = [dict(shape="box", pos=[-10.5, 3.2, -10], size=[5, 6.4, 1.4], color="#8a5a3a"), dict(shape="box", pos=[-10.5, 4.3, -9.25], size=[4.6, 0.15, 0.2], color="#5a3a26"),
         dict(shape="cyl", pos=[7.4, 5.1, -10.6], size=[0.4, 0.8], color="#4a7a9a"), dict(shape="box", pos=[8.5, 4.6, -10.6], size=[4.2, 0.2, 0.9], color="#6a4a30"),
         dict(shape="cyl", pos=[-2, 9.1, -5], size=[0.35, 0.7, 1.0], color="#e8b83a", glow=0.5), dict(shape="box", pos=[-2, 0.03, -4], size=[11, 0.06, 7], color="#9a3a34")]
def stall(x, z, col, rot=0): return [dict(shape="box", pos=[x, 1.4, z], size=[4, 2.8, 2.2], color="#8a6a4a", rotY=rot), dict(shape="box", pos=[x, 3.4, z], size=[4.6, 0.25, 2.8], color=col, rotY=rot)]
def barrel(x, z): return [dict(shape="cyl", pos=[x, 0.9, z], size=[0.75, 1.8, 0.65], color="#6a4a30"), dict(shape="cyl", pos=[x, 1.5, z], size=[0.78, 0.14], color="#2a2420")]
STREET_DRESS = stall(-6.6, -24, "#c8382c", 8) + stall(7.5, -32, "#2f8f83", -10) + stall(-6.2, -52, "#e8b83a", 5) + barrel(-8.4, -3) + barrel(-7.2, -3.6) + barrel(9, -15)
PLAZA_DRESS = stall(-10.5, -16, "#c8382c", 20) + stall(11, -18, "#2f8f83", -20) + barrel(-6.5, -22) + barrel(-5.2, -23) + barrel(8, -24)
COURT_DRESS = barrel(-9, -18) + barrel(-7.8, -19) + barrel(9.5, -17) + [dict(shape="box", pos=[-12, 1, -16], size=[3, 2, 2], color="#7a5a3a"), dict(shape="box", pos=[12.5, 0.75, -12], size=[2.4, 1.5, 1.8], color="#7a5a3a")]
DRESS = {"street": STREET_DRESS, "streetS": STREET_DRESS, "plaza": PLAZA_DRESS, "kitchen": SHELF, "kitchenL": SHELF, "memory": SHELF, "court": COURT_DRESS, "courtS": COURT_DRESS, "courtL": COURT_DRESS}
WATER_S = {"type": "water", "pos": [0, 0.35, -10], "size": [70, 60], "deep": "#2a3640", "light": "#46525c", "line": "#7a8894", "lineAmount": 0.25, "glint": 0, "foam": 0}

# ---------------------------------------------------------------- shot builder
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

# ================================================================ A. the law (0-61)
S("mundo", 0, "plaza", [A("lolaSin", -3, -2, 20, "happyArcs", look=[0, -0.05]), A("tomasSin", 3, -3, -20, "bigHappy", look=[0, -0.05])],
  wide(0, -4, side=8, dist=26, h=10, whip=-9, push=0.25), crowds=[crowd([-14, -20, 14, -7], 40, "water", 0, 0.3, 2), crowd([-14, -20, 14, -7], 24, "fire", 0, 0.3, 3)], sound="whoosh", sfx=[P("whoosh_air", at=0)])
S("cumples", 3, "plaza", [A("tomasSin", 0, 0, 10, "bigHappy", faces=[(5, "laugh")], clips=[("armsUp", 5)], look=[0, -0.04])], med(0, 0, push=0.22),
  crowds=[crowd([-14, -20, 14, -6], 40, "water", 0, 0.5, 2)], sfx=[P("pop_soft_in", 5)])
S("cae", 7, "plaza", [A("lolaSin", -4, -3, 10, "blank", look=[0, -0.05]), A("tomasSin", 3.5, -4, -10, "blank", look=[0, -0.05])],
  cam([0, 9, -4], [1.5, 2.4, 11], push=0.15), vfx=[CHEF(-4, -3, y=11, keys=[{"f": 0, "pos": [0, 8, 0]}, {"f": 70, "pos": [0, -4, 0], "ease": "linear"}]), FIREHAT(3.5, -4, y=12, keys=[{"f": 0, "pos": [0, 9, 0]}, {"f": 70, "pos": [0, -5, 0], "ease": "linear"}]),
                                                    TINYHAT(0.5, -8, y=13, keys=[{"f": 0, "pos": [0, 7, 0]}, {"f": 70, "pos": [0, -6, 0], "ease": "linear"}])],
  crowds=[crowd([-14, -22, 14, -8], 30, "water", 0, 0, 4, mood="stunned")], sfx=[P("whoosh_quick", at=2), P("riser", at=L(12), lead=1.84)])
S("decide", 12, "plaza", [A("lola", 0, 0, 10, "bigHappy", faces=[(15, "smug")], clips=[("handUpQuick", 15)], talk=False)], close(0, 0, push=0.2), sfx=[P("bell_pop", at=0)], sound="hit")
S("lola", 18, "kitchen", [A("lolaSin", -4, -3, 20, "blank", faces=[(24, "bigHappy")], look=[0, -0.05])], cam([-4, 5.2, -3], [-1.0, 5.0, 6.0], push=0.05),
  vfx=[CHEF(-4, -3, keys=FALL(L(24)))], sfx=[P("transition", at=0), P("pop_b", 24)])
S("pan", 27, "kitchen", [A("lola", -4, -3.5, 10, "smug", faces=[(30, "bigHappy")], clips=[("handUpQuick", 30)])], cam([-3.8, 3.6, -1.8], [-5.2, 4.8, 4.8], push=0.15),
  vfx=[props(*TABLE(-3.6, -1.2, 4, 2, 2.2), *CATBREAD(-3.6, 2.6, -1.0), *CATBREAD(-2.0, 2.6, -1.4)), STEAM((-3.6, 3.2, -1.0), 5, 1.2, "#ffffff", 0.3)], sfx=[P("pop_c", 30), P("money", 31, gain=-6)])
S("tomas", 33, "street", [A("tomasSin", 0, -6, 10, "neutralTalk", faces=[(38, "hollowShock"), (40, "bigHappy")], look=[0, -0.05])], med(0, -6, side=-3, push=0.22, whip=8),
  vfx=[FIREHAT(0, -6, keys=FALL(L(38)))], crowds=TOWN(3), sound="whoosh", sfx=[P("pop_soft", 38)])
S("velas", 41, "kitchen", [A("tomas", -5.5, -3, 40, "angryTalk", faces=[(45, "smug")], clips=[("castForward", 43)]), A("nicoSin", -1.5, -4.2, -30, "bigHappy", faces=[(46, "blank")], talk=False)],
  cam([-3.4, 3.6, -2], [0.5, 4.8, 6.5], push=0.18), vfx=[props(*TABLE(-3.4, -1.2, 4, 2, 2.2), *CAKE(-3.4, 2.6, -1.2)),
  *[{"type": "flame", "pos": [-3.4 + dx, 3.85, -1.2 + dz], "size": 0.35, "light": 0, "until": L(45)} for dx, dz in ((-0.4, 0), (0, 0.2), (0.4, 0))], STEAM((-3.4, 4.0, -1.2), 6, 1.4, "#d8d8d8", 0.4, **{"from": L(45)})],
  sfx=[P("hiss", 45, gain=-3)])
S("regla", 47, "plaza", [A("herrero", 0, 0, 0, "angryTalk", clips=[("pointUp", 50)])], med(0, 0, push=0.25, whip=-8), crowds=[crowd([-14, -20, 14, -6], 30, "fire", 0, 0, 5)], sound="whoosh", sfx=[P("click", 50)])
S("cuerno", 52, "court", [], cam([0, 21, -22], [4, 4, 4], push=0.2), vfx=[*GATE(), HORN],
  sfx=[P("horn", 55, gain=-2), P("riser", at=L(58), lead=1.84)])
S("corren", 58, "street", [A("nicoSin", 2, -2, None, "worried", clips=[("runLeaning", -900)], to=[2, -20], talk=False)], track([2, 4.2, -4], [4, 5, 9], [0, 0, -18]), crowds=RUNNERS(6, "worried"), sound="whoosh",
  sfx=[P("crowd_panic", at=0, dur="shot", gain=-6)])

# ================================================================ B. the odd detail (62-88)
S("raro", 62, "court", [A("nico", 0, -12, 15, "smug", clips=[("shrugOut", 63)])], med(0, -12, push=0.22, whip=9), vfx=GATE(), crowds=GATHER(2), sound="whoosh")
S("porton", 66, "court", [], wide(0, -20, side=4, dist=26, h=7, ty=6, push=0.2), vfx=GATE(), crowds=GATHER(3), sfx=[P("pop_soft_in", 71)])
S("enorme", 73, "court", [], cam([0, 4.2, GATE_Z], [1.2, 4.6, -15.5], push=0.06, shake=IMPACT(L(74))), vfx=GATE(), sound="hit")
S("boton", 75, "court", [], cam(TINY, [3.12, 1.8, -20.9], push=0.06), vfx=GATE(), sfx=[P("pop_c", 81)])
S("nadie", 82, "court", [A("herrero", 0.6, -19.6, 45, "worried", faces=[(86, "nervous")], look=[0.04, 0.04], talk=False), A("lola", 5.8, -19.4, -45, "blank", clips=[("shrugOut", 85)], talk=False)],
  cam([3.2, 3.4, -20.5], [3.6, 4.6, -8.5], push=0.15), vfx=GATE())

# ================================================================ C. the narrator (89-146)
S("nico", 89, "street", [A("nico", 0, -6, 10, "neutralTalk", faces=[(91, "dotSmile")], clips=[("wave", 90)])], med(0, -6, push=0.22, whip=-9), crowds=TOWN(4), sound="whoosh", sfx=[P("pop_b", 91)])
S("manos", 92, "street", [A("nico", 0, -6, 10, "deadpan", faces=[(96, "blank")], clips=[("handUpQuick", 94)])], close(0, -6, push=0.2), crowds=TOWN(4))
S("colecciono", 99, "kitchen", [A("nico", -4, -4.6, 10, "dotSmile", faces=[(104, "deadpan")], look=[0, 0.04])], cam([-4, 3.4, -3.4], [-2.2, 5.2, 4.6], push=0.18),
  vfx=[props(*TABLE(-4, -2.3, 5, 2.2, 2.4), *BITS(-4, 2.4, -2.2))], sfx=[P("transition", at=0), P("click", 100), P("click", 102)])
S("tiro", 107, "plaza", [A("nicoSin", 0, 0, 10, "blank", faces=[(111, "hollowShock")], look=[0, -0.05])], cam([0, 5.6, 0], [1.2, 4.8, 10], push=0.15), vfx=[TINYHAT(0, 0, keys=FALL(L(111)))],
  crowds=[crowd([-14, -20, 14, -7], 30, "water", 0, 0, 6)], sfx=[P("whoosh_quick", 110), P("pop_soft_in", 111)])
S("taza", 113, "plaza", [A("nico", 0, 0, 10, "deadpan", faces=[(117, "blank")])], close(0, 0, ty=4.9, h=5.0), sfx=[P("camera_shutter", 119)])
S("dice", 120, "plaza", [A("nico", 0, 0, 10, "smug", faces=[(122, "deadpan")], clips=[("pointUp", 121)])], med(0, 0, side=-3, push=0.22, whip=8), crowds=[crowd([-14, -20, 14, -7], 30, "fire", 0, 0, 7)], sound="whoosh", sfx=[P("bell_pop", 121)])
S("bruno", 125, "plaza", [A("brunoSin", 0, 0, 0, "bigHappy", faces=[(130, "hollowShock"), (133, "smug")], look=[0, -0.05], talk=False)], med(0, 0, dist=13, h=4.8, ty=4.4, push=0.2, shake=IMPACT(L(130) + 1, 0.7)),
  vfx=[GIANT(0, 0, keys=FALL(L(130), 30))], crowds=[crowd([-14, -20, 14, -7], 34, "water", 0, 0.4, 8, mood="cheer")], sfx=[P("whoosh_air", 129), P("riser_burst", at=L(130), lead=2.31)], sound="hit")
S("guardian", 135, "court", [A("bruno", 0, -15, 10, "smug", clips=[("shrugOut", 136)], talk=False)], cam([0, 6.0, -17], [-3, 3.4, -3], push=0.2), vfx=GATE(), crowds=GATHER(4, cheer=0.3), sfx=[P("pop_b", 136)])
S("llamaTaza", 138, "street", [A("bruno", -2, -6, 30, "laugh", clips=[("handUpQuick", 139)], talk=False), A("nico", 2.4, -6.4, -30, "deadpan", talk=False)], cam([0.2, 4.0, -6.2], [0.6, 4.6, 6.5], push=0.15), crowds=TOWN(5),
  sfx=[P("pop_soft", 141)])
S("todos", 142, "street", [A("nico", 0, -6, 10, "deadpan", faces=[(145, "blank")])], close(0, -6, push=0.2), crowds=[crowd([-9, -16, 9, -9], 30, "water", 0, 0.6, 9, mood="cheer"), crowd([-9, -16, 9, -9], 20, "fire", 0, 0.6, 10, mood="cheer")],
  sfx=[P("crowd_cheer", at=0, dur="shot", gain=-8)])

# ================================================================ D. the keepsake (147-169)
S("abuela", 147, "memory", [A("abuela", -4, -3, 20, "dotSmile", faces=[(151, "happyArcs")], talk=[147, 152])], cam([-4, 4.2, -3], [3.5, 4.8, 4.5], push=0.18), sfx=[P("transition", at=0)])
S("frase", 153, "memory", [A("abuela", -4, -3, 20, "eyesClosedTalk", faces=[(156, "dotSmile")], talk=[153, 159])], cam([-4, 4.7, -3], [-1.8, 4.9, 4.2], push=0.05), sfx=[P("loading_soft", at=0, gain=-6)])
S("colgo", 160, "memory", [A("abuela", -5.6, -3.2, 60, "dotSmile", clips=[("reachForward", 161)], talk=False), A("nico", -2.2, -3, -50, "bigHappy", faces=[(163, "blank")], talk=False)],
  cam([-3.6, 4.0, -3], [-0.8, 4.6, 5.0], push=0.15), vfx=[props(dict(shape="box", pos=[-2.2, 3.55, -2.47], size=[0.16, 0.3, 0.04], color=GOLD, rotY=-50), appear=True)], sfx=[P("bell_pop", 163)])
S("nunca", 166, "memory", [A("nico", -4, -3, 15, "worried", faces=[(168, "nervous")], clips=[("shrugOut", 167)], look=[0, 0.05])], close(-4, -3, push=0.2), vfx=[NECKKEY(-4, -3)])

# ================================================================ E. the storm (170-194)
S("tormenta", 170, "streetS", [], wide(0, -16, side=6, dist=34, h=11, ty=7, push=0.25, shake=RUMBLE(0, 40)), crowds=TOWN(11, "worried", 0.7),
  sfx=[P("riser_fear", at=0, lead=7.15), P("thunder", at=2, gain=3)], sound="hit", lookOverrides={"post": {"toneMapping": "none", "exposure": 1.1, "bloom": {"strength": 0.35, "radius": 0.8, "threshold": 0.85}, "ao": {"radius": 1.2, "intensity": 1.0}, "grade": {"saturation": 0.85, "contrast": 1.05, "lift": [0, 0, 0.02], "gain": [0.95, 1.0, 1.08], "gamma": 1, "vignette": 0.15}}})
S("sono", 175, "courtS", [], cam([0, 21, -22], [5, 3, 2], push=0.2, shake=RUMBLE(L(177), 30)), vfx=[*GATE(), HORN], sfx=[P("transition", at=0), P("horn", 176, gain=2)])
S("corrio", 178, "streetS", [A("nico", 2, -2, None, "scream", clips=[("runLeaning", -900)], to=[2, -22], talk=False)], track([2, 4.2, -4], [4.5, 5, 9], [0, 0, -20]), crowds=RUNNERS(12),
  sfx=[P("crowd_panic", at=0, dur="shot", gain=-2), P("whoosh_air", at=0)])
S("noAbrio", 184, "courtS", [], wide(0, -18, side=5, dist=24, h=8, ty=6, push=0.22), vfx=[*GATE(), WATER_S], crowds=GATHER(13, "panic", n=34), sound="hit", sfx=[P("crowd_panic", at=0, dur="shot", gain=-4)])
S("atascada", 190, "courtS", [A("bruno", 0, -20.2, 160, "worried", faces=[(194, "hollowShock")], clips=[("reachForward", 191)], talk=False)], cam([0, 4.4, -21.5], [7.5, 4.8, -16.5], push=0.15), vfx=GATE(), sfx=[P("click", 193), P("click", 194)])

# ================================================================ F. everyone fails (195-248)
S("tiro", 195, "courtS", [A("bruno", 0, -20.2, 200, "grittedAngry", clips=[("reachForward", -990), ("runLeaning", 196)], talk=False)], cam([0, 4.0, -20.5], [-7.5, 4.6, -15.5], push=0.15, shake=[{"f0": 8, "f1": 45, "ampDeg": [0.2, 0.2], "mode": "random"}]),
  vfx=GATE(), crowds=GATHER(14, "worried"))
S("nada1", 201, "courtS", [A("bruno", 0, -17.5, 20, "blank")], close(0, -17.5, push=0.05), vfx=GATE(), sound="hit")
S("herrero", 202, "courtS", [A("herrero", -1.5, -19.6, 150, "grittedAngry", clips=[("castForward", 206)], talk=False)], cam([-1, 4.4, -20.5], [7, 4.8, -14], push=0.15, whip=-8),
  vfx=[*GATE(), props(dict(shape="cyl", pos=[-0.7, 5.6, -19.2], size=[0.12, 2.2], color="#6a4a30"), dict(shape="box", pos=[-0.7, 6.8, -19.2], size=[1.0, 0.5, 0.5], color="#4a4a52"))], crowds=GATHER(15, "worried"), sound="whoosh")
for k, (w, sd, ty) in enumerate([(208, 2.5, 4.4), (209, -2.5, 4.0), (210, 0.5, 4.6)]):
    S(f"bum{k + 1}", w, "courtS", [], cam([0, ty, GATE_Z + 0.5], [sd, 4.6, -16.5], push=0.06, shake=IMPACT(0, 0.9)), vfx=[*GATE(), {"type": "embers", "count": 60, "box": [2, 2, 1], "centre": [0, 4.2, GATE_Z + 1], "size": 0.12, "gain": 3, "until": 12}],
      sound="hit", sfx=[P("anvil", at=0, gain=-1), P("pop_b" if k % 2 else "pop_c", at=0, gain=-8)])
S("nada2", 211, "courtS", [A("herrero", 0, -17.5, 20, "hollowShock")], close(0, -17.5, push=0.05), vfx=GATE())
LOG = lambda keys: props(dict(shape="cyl", pos=[0, 2.6, -14], size=[0.6, 8], color="#6a4a30", rotX=90), dict(shape="cyl", pos=[0, 2.6, -10], size=[0.62, 0.1], color="#c8a070", rotX=90), keys=keys)
S("tronco", 212, "courtS", [A("tomas", -2.2, -8, 180, "grittedAngry", clips=[("reachForward", -990)], talk=False), A("herrero", 2.2, -9.5, 180, "grittedAngry", clips=[("reachForward", -990)], talk=False)],
  cam([0, 3.4, -15], [15, 7, 4], push=0.15), vfx=[*GATE(), LOG([{"f": 0, "pos": [0, 0, 0]}, {"f": L(217), "pos": [0, 0, -4.6], "ease": "in"}])], crowds=GATHER(16, "worried"), sfx=[P("whoosh_quick", 214)])
S("nisemovio", 218, "courtS", [], cam([0, 4.2, GATE_Z], [-2.5, 4.4, -13], push=0.06, shake=IMPACT(0, 1.0)), vfx=[*GATE(), LOG([{"f": 0, "pos": [0, 0, -4.6]}, {"f": 6, "pos": [0, 0, -3.6], "ease": "out"}])],
  crowds=GATHER(17, "stunned"), sound="hit", sfx=[P("thunder", 221, gain=-2)])
S("lluvia", 223, "courtS", [], wide(0, -12, side=-6, dist=28, h=9, ty=5, push=0.25), vfx=[*GATE(), WATER_S, RAIN(2600)], crowds=GATHER(18, "panic", n=34), sfx=[P("crowd_panic", at=0, dur="shot", gain=-6)])
S("tobillos", 228, "courtS", [A("nico", 0, -10, 10, "worried", talk=False), A("lola", -3, -12, 20, "worried", talk=False), A("tomas", 3, -12.5, -20, "worried", talk=False)],
  cam([0, 1.6, -11], [1.5, 1.3, 1], push=0.15), vfx=[*GATE(), WATER_S], sfx=[P("splash", 232)])
S("lloraban", 236, "courtS", [A("tomas", 0, -12, 10, "scream", clips=[("armsUp", 237)], talk=False)], close(0, -12, push=0.05), vfx=GATE(), crowds=[crowd([-10, -20, 10, -15], 24, "water", 0, 0, 19, mood="panic")],
  sfx=[P("crowd_panic", at=0, dur="shot", gain=-3)])
S("cesta", 239, "courtS", [A("lola", 0, -12, 10, "deadpan", faces=[(244, "worried")], talk=False)], close(0, -12, push=0.05),
  vfx=[*GATE(), props(dict(shape="cyl", pos=[0, 5.9, -12], size=[1.15, 0.9, 0.9], color="#a87a40"), dict(shape="cyl", pos=[0, 6.4, -12], size=[1.2, 0.12], color="#6a4a26"),
                     dict(shape="box", pos=[0.4, 6.5, -11.6], size=[0.7, 0.3, 0.4], color="#c88a3e"))], sfx=[P("drip", 246)])

# ================================================================ G. the reframe (249-285)
S("vi", 249, "courtS", [A("nico", 1.2, -16.5, 170, "blank", faces=[(252, "hollowShock")], look=[0.04, 0.05], talk=False)], cam([1.2, 4.4, -16.5], [2.2, 4.8, -21.6], push=0.06), vfx=GATE(), sfx=[P("pop_soft_in", 252)])
S("pequena", 252, "courtS", [], cam(TINY, [3.0, 1.6, -21.3], push=0.06), vfx=GATE(), sound="whoosh", sfx=[P("bell_pop", 253)])
S("toque", 254, "courtS", [A("nico", 0, -15, 10, "worried", faces=[(256, "blank")], look=[0, 0.05], clips=[("handUpQuick", 255)])], close(0, -15, push=0.05), vfx=[*GATE(), NECKKEY(0, -15)], sfx=[P("click", 256)])
S("eco", 260, "memory", [A("abuela", -4, -3, 20, "dotSmile", faces=[(264, "happyArcs")], talk=[260, 266])], close(-4, -3, side=-1.4, push=0.05), sound="whoosh", sfx=[P("transition", at=0)])
S("nodemi", 267, "courtS", [A("nico", 0, -15, 10, "worried", faces=[(270, "hollowShock")], talk=[267, 272])], close(0, -15, push=0.05), vfx=[*GATE(), NECKKEY(0, -15)], sfx=[P("transition", at=0)])
S("delporton", 273, "courtS", [], cam([0, 7, -22], [2, 1.2, -6], push=0.3), vfx=[*GATE(), WATER_S], sound="hit")
S("ellatambien", 276, "memory", [A("abuela", -4, -3, 20, "smug", faces=[(280, "dotSmile")], talk=False), A("nicoSin", -0.8, -2.5, -40, "dotSmile", talk=False)], cam([-3.5, 5.0, -3], [-0.2, 5.3, 4.2], push=0.12), sfx=[P("bell_pop", 280)])

# ================================================================ H. the act (286-337)
S("meti", 286, "courtS", [A("nico", 3.12, -21.7, 180, "angryTalk", clips=[("reachForward", 286)], talk=False)], cam([3.12, 3.6, -22.4], [10, 4.4, -21.2], push=0.15), vfx=GATE(), sfx=[P("whoosh_quick", 287)])
S("cabia", 292, "courtS", [A("bruno", 0.5, -18.5, 10, "hollowShock", faces=[(296, "blank")], talk=False)], close(0.5, -18.5, push=0.05), vfx=GATE())
S("lamia", 297, "courtS", [A("nico", 3.12, -21.7, 140, "smug", clips=[HELD("reachForward")], talk=False)], cam([3.12, 4.5, -21.7], [8.8, 4.8, -19.4], push=0.06), vfx=GATE(), sfx=[P("pop_soft", 298)])
S("entro", 299, "courtS", [], cam(TINY, [3.25, 1.7, -21.6], push=0.06), vfx=[*GATE(), KEY(keys=[{"f": 0, "pos": [0, 0, 0.8]}, {"f": L(301), "pos": [0, 0, 0], "ease": "out"}])], sfx=[P("click", 301)])
S("nogiro", 302, "courtS", [A("nico", 3.12, -21.7, 140, "grittedAngry", faces=[(304, "worried")], clips=[HELD("reachForward")], talk=False)], cam([3.12, 4.5, -21.7], [8.8, 4.8, -19.4], push=0.06), vfx=GATE(),
  sfx=[P("click", 303), P("click", 304)])
S("oxido", 305, "courtS", [], cam(TINY, [3.0, 1.55, -22.3], push=0.06), vfx=[*GATE(rust=True), KEY()], sound="hit")
S("tornillo", 309, "courtS", [A("nico", 0, -16, 10, "smug", clips=[("presentPlate", 310)])], close(0, -16, push=0.05),
  vfx=[*GATE(), props(dict(shape="cyl", pos=[1.0, 5.0, -15.2], size=[0.09, 0.5], color="#9aa0a8"), dict(shape="cyl", pos=[1.0, 5.27, -15.2], size=[0.16, 0.06], color="#9aa0a8"), appear=None)], sfx=[P("pop_c", 311)])
for k, w in enumerate((314, 315, 316)):
    S(f"rasque{k + 1}", w, "courtS", [], cam(TINY, [3.12 + 0.18 * (k - 1), 1.6 + 0.1 * k, -22.0 + 0.2 * k], push=0.06, shake=IMPACT(0, 0.3)),
      vfx=[*GATE(rust=k < 2), KEY(), props(dict(shape="cyl", pos=[TINY[0] - 0.12, TINY[1] - 0.1, TINY[2] + 0.4], size=[0.06, 0.45], color="#9aa0a8", rotX=70),
           keys=[{"f": 0, "pos": [0, 0, 0]}, {"f": 4, "pos": [0.12, 0.05, 0]}, {"f": 8, "pos": [-0.1, 0, 0]}, {"f": 12, "pos": [0.12, 0.05, 0]}, {"f": 16, "pos": [-0.1, 0, 0]}, {"f": 20, "pos": [0.1, 0.04, 0]}])],
      sfx=[P("whoosh_short" if k % 2 else "whoosh_quick", at=0)])
S("probe", 317, "courtS", [A("nico", 3.12, -21.7, 220, "nervous", clips=[HELD("reachForward")], talk=False)], cam([3.12, 4.5, -21.7], [-2.5, 4.8, -19.4], push=0.06), vfx=GATE(), sfx=[P("riser", at=L(320), lead=1.84)])
S("clic", 320, "courtS", [], cam(TINY, [3.12, 1.65, -21.9], push=0.06, shake=IMPACT(L(320) + 2, 0.4)), vfx=[*GATE(), KEY(keys=[{"f": 0, "pos": [0, 0, 0], "rot": [90, 0, 0]}])],
  sfx=[P("click", 320, gain=4), P("bell_pop", 320)], sound="hit")
S("rodo", 321, "courtS", [], wide(0, -20, side=4, dist=20, h=6, ty=7, push=0.15, shake=RUMBLE(0, 45)), vfx=[*GATE(), STEAM((-6, 10, -21), 10, 6, "#8a8a8a", 0.4), STEAM((6, 14, -21), 10, 6, "#8a8a8a", 0.4)],
  crowds=GATHER(20, "stunned"), sfx=[P("loading_anim", at=0, gain=-4)])
RISE = lambda f0, f1, y0, y1: [{"f": f0, "pos": [0, y0, 0]}, {"f": f1, "pos": [0, y1, 0], "ease": "linear"}]
S("abrio", 327, "courtS", [A("nico", 2.5, -16, 160, "blank", look=[0, -0.05], talk=False)], cam([0, 6, -22], [-3, 2.2, -4], push=0.2, rise=1),
  vfx=[PORTCULLIS(RISE(L(331), L(334), 0, 4.5)), TINYLOCK(), WATER_S], crowds=GATHER(21, "stunned"), sfx=[P("riser_burst", at=L(334), lead=2.31), P("chains", 331, dur=2.0, gain=6)])
S("fondo", 334, "courtS", [A("nico", 2.5, -16, 160, "bigHappy", look=[0, -0.05], talk=False)], wide(0, -18, side=-5, dist=22, h=5, ty=7, push=0.25),
  vfx=[PORTCULLIS(RISE(0, L(337) + 10, 4.5, 11.8)), TINYLOCK(), WATER_S, STEAM((0, 2, -26), 12, 8, "#c8d4e0", 0.35)], crowds=GATHER(22, "stunned"), sound="hit", sfx=[P("chains", at=0, dur=3.2, gain=6)])

# ================================================================ I. after (338-362)
OPEN = lambda: [PORTCULLIS([{"f": 0, "pos": [0, 11.8, 0]}]), TINYLOCK(), WATER_S]
S("nadiedijo", 338, "courtS", [], cam([0, 3.6, -4], [1.5, 5.6, -20.5], push=0.2), vfx=OPEN(), crowds=[crowd([-14, -11, 14, 2], 44, "water", 180, 0, 23, mood="stunned"), crowd([-14, -11, 14, 2], 30, "fire", 180, 0, 24, mood="stunned")])
S("mirandome", 341, "courtS", [A("lola", -3, -9, 160, "blank", talk=False), A("tomas", 3, -9.5, 200, "blank", faces=[(346, "worried")], talk=False), A("herrero", 0, -7, 180, "blank", talk=False)],
  cam([0, 4.4, -9], [0.5, 4.6, -20.5], push=0.15), vfx=OPEN(), crowds=[crowd([-12, -4, 12, 6], 36, "fire", 180, 0, 25, mood="stunned")])
S("quito", 348, "courtS", [A("brunoSin", 0, -14, 160, "dotSmile", faces=[(353, "happyArcs")], talk=False)], med(0, -14, side=-3, dist=11, h=4.8, ty=4.6, push=0.18),
  vfx=[*OPEN(), GIANT(0, -14, keys=[{"f": 0, "pos": [0, 0, 0]}, {"f": L(351), "pos": [0, 0, 0]}, {"f": L(354), "pos": [0, 1.4, 0], "ease": "out"}])], sfx=[P("whoosh_quick", 351)])
S("puso", 355, "courtS", [A("nicoCasco", 0, -14, 10, "blank", faces=[(358, "bigHappy")], talk=False)], cam([0, 5.4, -14], [1.2, 5.6, -6], push=0.05), vfx=OPEN(),
  crowds=[crowd([-12, -24, 12, -17], 40, "water", 0, 0.8, 26, mood="cheer")], sound="hit", sfx=[P("crowd_cheer", at=L(358), dur=3.5, gain=0), P("pop_b", 358)])

# ================================================================ J. coda (363-388)
UMB = lambda x, z: props(dict(shape="cyl", pos=[x, 4.2, z], size=[0.06, 5.6], color="#2a2420"), dict(shape="cyl", pos=[x, 7.2, z], size=[0.3, 0.75, 2.8], color="#1fa3a8"), dict(shape="cyl", pos=[x, 7.0, z], size=[2.8, 0.12], color="#e0a020"))
S("ahora", 363, "courtL", [A("nico", 3.12, -21.7, 140, "dotSmile", clips=[HELD("reachForward")], talk=False)], cam([1.5, 4.2, -20], [9, 5.2, -11], push=0.2, whip=-9),
  vfx=[PORTCULLIS([{"f": 0, "pos": [0, 0, 0]}, {"f": L(369), "pos": [0, 0, 0]}, {"f": L(371) + 15, "pos": [0, 7, 0], "ease": "out"}]), TINYLOCK(), RAIN(700)],
  sound="whoosh", sfx=[P("transition", at=0), P("rain_light", at=0, dur="shot", gain=-6), P("click", 370), P("chains", 370, dur=2.0, gain=2)])
S("paraguas", 372, "courtL", [A("bruno", -1.6, -14, 20, "dotSmile", clips=[("presentPlate", -990)], talk=False), A("nico", 1.4, -14, -15, "smug", faces=[(375, "dotSmile")])],
  cam([0, 5.2, -14], [1.5, 5.6, -3], push=0.15), vfx=[UMB(0.2, -13.6), RAIN(700)], sfx=[P("rain_light", at=0, dur="shot", gain=-6), P("pop_soft_in", 375)])
CUP = lambda x, y, z: [dict(shape="cyl", pos=[x, y, z], size=[0.48, 0.06], color="#1e1c26"), dict(shape="cyl", pos=[x, y - 0.22, z], size=[0.3, 0.42, 0.32], color="#1e1c26"),
                       dict(shape="cyl", pos=[x, y + 0.04, z], size=[0.29, 0.03], color="#5a2e18"), dict(shape="cyl", pos=[x, y - 0.12, z], size=[0.325, 0.1], color=GOLD)]
S("todavia", 377, "kitchenL", [A("bruno", -5.8, -4, 30, "laugh", faces=[(380, "bigHappy")], talk=[377, 381]), A("nicoSin", -1.8, -4.4, -30, "deadpan", talk=False)],
  cam([-3.8, 4.0, -3], [0.8, 5.0, 6], push=0.18), vfx=[props(*TABLE(-3.8, -1.8, 5, 2.2, 2.4))], sfx=[P("transition", at=0)])
S("chocolate", 382, "kitchenL", [A("nicoSin", -3.6, -4, 10, "deadpan", faces=[(386, "bigHappy"), (388, "laugh")], talk=False)], cam([-3.6, 3.6, -3], [-2.6, 4.4, 3.2], push=0.06),
  vfx=[props(*TABLE(-3.6, -2.0, 4, 2, 2.4), *CUP(-3.6, 2.92, -1.6)), STEAM((-3.6, 3.1, -1.6), 6, 1.3, "#ffffff", 0.35, **{"from": L(386)})], sfx=[P("loading_soft", 385, gain=-6), P("pop_c", 386)])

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

story = {"audio": "audio/sombrero-taza.wav", "names": ["Lola", "Tomás", "Nico", "Bruno"], "sfx": ["¡Bum!", "Clic."], "endHoldFrames": 40, "cast": json.load(open(os.path.join(HERE, "cast.json"))), "shots": shots}
json.dump(story, open(os.path.join(HERE, "story.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print(f"{len(shots)} shots")
