"""Writes story.json for 'En este pueblo todos nacen con un superpoder excepto yo'. One line per shot, cued on the word it starts on.
usage: python projects/sin-poder/make_story.py   (run from the studio folder)"""
import json, os, math

HERE = os.path.dirname(os.path.abspath(__file__))
W = json.load(open(os.path.join(HERE, "words.json"), encoding="utf-8"))["words"]
fr = lambda i: round(W[i]["t"] * 30)
shots = []

# ---------------------------------------------------------------- looks
BLUE_SKY = {"top": "#4f86d8", "horizon": "#b4d2f4", "gradientHeight": 0.5, "haze": "#e2edf9", "hazeHeight": 0.06, "cloudLight": "#ffffff", "cloudDark": "#aebcd8", "cloudCover": 0.36, "cloudScale": 1.3, "cloudSeed": 5}
POST = lambda exp=1.0, gain=(1, 1, 1), sat=1.05, bloom=0.3, thr=0.9, vig=0: {"toneMapping": "none", "exposure": exp, "bloom": {"strength": bloom, "radius": 0.6, "threshold": thr}, "ao": {"radius": 1.2, "intensity": 1.0}, "grade": {"saturation": sat, "contrast": 1.0, "lift": [0, 0, 0], "gain": list(gain), "gamma": 1, "vignette": vig}}
DAY = {"sky": BLUE_SKY, "fog": {"color": "#cfdcf2", "density": 0.0035},
       "lights": {"hemi": {"sky": "#dfe6ff", "ground": "#9a948c", "intensity": 0.95}, "key": {"color": "#fff0d8", "intensity": 3.2, "from": [0.55, 0.62, 0.6], "shadow": True}}, "post": POST(1.0, (1.01, 1, 0.98), 1.05, 0.4, 0.85)}
LATE_SKY = {"top": "#5a7ab8", "horizon": "#f0c8a0", "gradientHeight": 0.55, "haze": "#f2d2b4", "hazeHeight": 0.07, "cloudLight": "#ffe8d0", "cloudDark": "#9a8aa0", "cloudCover": 0.45, "cloudScale": 1.2, "cloudSeed": 3}
LATE = {"sky": LATE_SKY, "fog": {"color": "#e8cdb8", "density": 0.004},
        "lights": {"hemi": {"sky": "#e8cdb8", "ground": "#8a6a58", "intensity": 0.9}, "key": {"color": "#ffd8b0", "intensity": 2.6, "from": [0.5, 0.42, 0.7], "shadow": True}}, "post": POST(0.9, (1.05, 0.99, 0.92))}
STORM_SKY = {"top": "#140c22", "horizon": "#4a2a3a", "gradientHeight": 0.5, "haze": "#3a2434", "hazeHeight": 0.05, "cloudLight": "#5a4258", "cloudDark": "#160e1c", "cloudCover": 0.85, "cloudScale": 1.1, "cloudSeed": 9}
STORM = {"sky": STORM_SKY, "fog": {"color": "#2a1c2c", "density": 0.006},
         "lights": {"hemi": {"sky": "#8a8ab8", "ground": "#3a2a2a", "intensity": 1.05}, "key": {"color": "#ffbe88", "intensity": 2.1, "from": [0.4, 0.55, 0.7], "shadow": True}}, "post": POST(1.08, (1.06, 0.98, 0.94), 1.05, 0.45, 0.88, 0.14)}
GOLD = {**STORM, "lights": {"hemi": {"sky": "#b8a090", "ground": "#4a3a2a", "intensity": 1.15}, "key": {"color": "#ffcc80", "intensity": 2.6, "from": [0.3, 0.5, 0.8], "shadow": True}}, "post": POST(1.08, (1.1, 1.0, 0.86), 1.1, 0.5, 0.85, 0.12)}
MORN_SKY = {**LATE_SKY, "top": "#6a8ac8", "horizon": "#f8d2a0", "cloudCover": 0.3}
MORN = {"sky": MORN_SKY, "fog": {"color": "#f0d4b8", "density": 0.0035},
        "lights": {"hemi": {"sky": "#f0d8c0", "ground": "#8a6a50", "intensity": 0.95}, "key": {"color": "#ffcc90", "intensity": 2.8, "from": [0.6, 0.35, 0.65], "shadow": True}}, "post": POST(0.95, (1.07, 0.99, 0.9), 1.08, 0.45, 0.8)}
STALLS = [{"x": 15, "z": -16, "yaw": -90, "color": "#d84a4a"}, {"x": -18, "z": -4, "yaw": 90, "color": "#3a8ad8"}]
PZ = lambda **k: dict(set="villagePlaza", setParams={"fountain": [-22, -16], "stalls": STALLS, "lamps": [[-14, -2], [14, -4], [-14, 18], [14, 18]], **k}, look="DAY_COOL")
SH = {"shadow": {"focus": [0, 0, -8], "extent": 50}}
SCENES = {
    "day":   {**PZ(), "lookOverrides": DAY, **SH},
    "late":  {**PZ(lit=0.2), "lookOverrides": LATE, **SH},
    "storm": {**PZ(lit=0.7), "lookOverrides": STORM, **SH},
    "gold":  {**PZ(lit=0.7), "lookOverrides": GOLD, **SH},
    "morn":  {**PZ(lit=0.1), "lookOverrides": MORN, **SH},
}
# ---------------------------------------------------------------- actors and faces
NICOS = {"beto"}
def A(ch, x, z, yaw=0, face="neutralTalk", faces=(), clips=(), **kw):
    a = {"character": ch, "pos": [x, z], **({} if yaw is None else {"yaw": yaw}), "faces": [{"f": 0, "v": face}] + [{"word": w, "v": v} for w, v in faces]}
    if clips: a["clips"] = [({"clip": c, "word": w} if w >= 0 else {"clip": c, "at": w + 1000 if w <= -900 else w}) for c, w in clips]
    a.update(kw); return a
PAIR = {"neutralTalk": "eyesClosedTalk", "bigHappy": "laugh", "laugh": "bigHappy", "worried": "nervous", "nervous": "worried", "blank": "worried", "deadpan": "blank", "smug": "happyArcs",
        "dotSmile": "happyArcs", "happyArcs": "dotSmile", "angryFrown": "angryTalk", "angryTalk": "angryFrown", "hollowShock": "blank", "scream": "hollowShock", "grittedAngry": "angryTalk", "disgust": "deadpan", "eyesClosedTalk": "neutralTalk", "mouthSmall": "neutralTalk"}

# ---------------------------------------------------------------- camera (lesson: faster moves than last time)
def cam(target, frm, push=0.3, whip=None, out=None, shake=None, fov=47, rise=0, to=None):
    t = list(target); p0 = list(frm)
    near = math.dist(p0, t) < 9.5
    p1 = list(to) if to else [p0[i] + (t[i] - p0[i]) * (min(push, 0.12) if near else push) for i in range(3)]; p1[1] += rise
    if not to: p1[0] += (2.0 if near else 1.4) * (1 if p0[0] >= t[0] else -1) * (-1 if len(shots) % 2 else 1)
    keys = [{"f": -1, "pos": p0, "target": [t[0] + whip, t[1], t[2]]}, {"f": 4, "pos": p0, "target": t, "ease": "easeOutCubic"}] if whip else [{"u": 0, "pos": p0, "target": t}]
    if out: keys += [{"u": 0.9, "pos": p1, "target": t, "ease": "linear"}, {"u": 1.07, "pos": p1, "target": [t[0] + out, t[1], t[2]], "ease": "easeInQuart"}]
    else: keys += [{"u": 1, "pos": p1, "target": t, "ease": "linear"}]
    c = {"fov": fov, "keys": keys}
    if shake: c["shake"] = shake
    return c
def med(x, z, side=3.0, dist=12, h=4.4, ty=4.0, **kw): return cam([x, ty, z], [x + side, h, z + dist], **kw)
def close(x, z, side=1.4, dist=8.0, h=4.8, ty=4.7, **kw): return cam([x, ty, z], [x + side, h, z + dist], **kw)
def wide(x, z, side=7, dist=30, h=8, ty=5, **kw): return cam([x, ty, z], [x + side, h, z + dist], **kw)
def track(target, frm, delta, shake=None):
    c = {"fov": 47, "keys": [{"u": 0, "pos": list(frm), "target": list(target)}, {"u": 1, "pos": [frm[i] + delta[i] for i in range(3)], "target": [target[i] + delta[i] for i in range(3)], "ease": "linear"}]}
    if shake: c["shake"] = shake
    return c
def tilt(x, z, y0, y1, dist=11, side=2, h=3.5):
    p = [x + side, h, z + dist]
    return {"fov": 47, "keys": [{"u": 0, "pos": p, "target": [x, y0, z]}, {"u": 0.85, "pos": [p[0], p[1] + 1.2, p[2] - 1.5], "target": [x, y1, z], "ease": "easeInOutSine"}, {"u": 1, "pos": [p[0], p[1] + 1.3, p[2] - 1.7], "target": [x, y1, z], "ease": "linear"}]}
IMPACT = lambda f=0, a=0.5: [{"f0": f, "f1": f + 10, "ampDeg": [a, a], "mode": "alt", "decay": 0.75}]
RUMBLE = lambda f=0, n=50, a=0.5: [{"f0": f, "f1": f + n, "ampDeg": [0.04, a], "mode": "alt", "bursts": 2}]

# ---------------------------------------------------------------- effects, props and crowds
CUE = [0]
def C(n): CUE[0] = n; return n
L = lambda w: fr(w) - fr(CUE[0])
def props(*items, **kw): return {"type": "props", "items": [dict(i) for i in items], **kw}
def crowd(area, n, facing=0, seed=1, mood="calm", cheer=0.0, pal="water", **kw): return {"palette": pal, "count": n, "area": list(area), "facing": facing, "cheer": cheer, "seed": seed, "mood": mood, "slim": 0.72, **kw}
def SIDES(seed=1, mood="calm", n=22, cheer=0.0, z0=-10, z1=6, x0=6, x1=16, fac=50):
    return [crowd([-x1, z0, -x0, z1], n, fac, seed, mood, cheer), crowd([x0, z0, x1, z1], n, -fac, seed + 3, mood, cheer, pal="fire")]
def RING(seed=1, mood="calm", n=40, cheer=0.0):   # people round the stone, facing it, leaving the camera side open
    return [crowd([-16, -22, -5, -2], n // 2, 70, seed, mood, cheer), crowd([5, -22, 16, -2], n // 2, -70, seed + 2, mood, cheer, pal="fire"), crowd([-8, -26, 8, -19], n // 3, 0, seed + 4, mood, cheer)]
P = lambda t, w=None, at=None, **k: {"type": t, **({"word": w} if w is not None else {}), **({"at": at} if at is not None else {}), **k}
STEAM = lambda pos, n=14, size=4, color="#f2f6fb", op=0.6, **kw: {"type": "steam", "pos": list(pos), "count": n, "spread": 4, "rise": 4, "size": size, "color": color, "opacity": op, **kw}
FLAME = lambda pos, size=1.2, light=9, **kw: {"type": "flame", "pos": list(pos), "size": size, "light": light, **kw}
EMBERS = lambda centre, n=160, box=(10, 8, 10), size=0.2, **kw: {"type": "embers", "centre": list(centre), "count": n, "box": list(box), "size": size, **kw}
WIND = lambda centre=(0, 8, 0), n=220, leaves=50, op=0.35, speed=1.8, box=(60, 18, 40): {"type": "wind", "centre": list(centre), "count": n, "leaves": leaves, "opacity": op, "speed": speed, "box": list(box)}

# the stone of light, in the middle of the plaza
SX, SZ = 0, -10
COL = {"red": "#ff4a3a", "blue": "#4aa8ff", "green": "#4ae06a", "white": "#f4f8ff", "grey": "#8a8a92", "gold": "#ffc83a", "dim": "#c8d4e8"}
BASE = [dict(shape="cyl", pos=[SX, 0.6, SZ], size=[1.8, 1.2], color="#7a7068"), dict(shape="cyl", pos=[SX, 1.3, SZ], size=[1.3, 0.3], color="#9a9088")]
def STONE(c="dim", glow=0.35, **kw):
    return props(*BASE, dict(shape="box", pos=[SX, 2.9, SZ], size=[1.4, 2.9, 1.4], color=COL.get(c, c), glow=glow, rotY=45), dict(shape="box", pos=[SX, 4.65, SZ], size=[0.9, 0.7, 0.9], color=COL.get(c, c), glow=glow, rotY=45), **kw)
def CYCLE(f0, cols, every=8, glow=0.6):
    """the stone flashing through colours from local frame f0"""
    out = [props(*BASE)]
    for k, c in enumerate(cols):
        a, b = f0 + k * every, f0 + (k + 1) * every
        out.append(props(dict(shape="box", pos=[SX, 2.9, SZ], size=[1.4, 2.9, 1.4], color=COL[c], glow=glow, rotY=45), dict(shape="box", pos=[SX, 4.65, SZ], size=[0.9, 0.7, 0.9], color=COL[c], glow=glow, rotY=45),
                         **({"from": a} if k else {}), **({"until": b} if k < len(cols) - 1 else {})))
    return out
def HALVES(gap=1.1, c="grey", glow=0.1, keys=None, tiltd=14):
    """the broken stone: two halves leaning apart (gap = half distance). keys move them together"""
    out = [props(*BASE)]
    for s in (-1, 1):
        it = [dict(shape="box", pos=[SX + s * 0.36, 2.9, SZ], size=[0.7, 2.9, 1.4], color=COL[c], glow=glow), dict(shape="box", pos=[SX + s * 0.25, 4.65, SZ], size=[0.45, 0.7, 0.9], color=COL[c], glow=glow)]
        k = keys(s) if keys else [{"f": 0, "pos": [s * (gap - 0.36), 0, 0], "rot": [0, 0, -s * tiltd]}]
        out.append(props(*it, keys=k))
    return out
BOLT = lambda f0, n=5: props(*[dict(shape="box", pos=[SX + (0.8 if k % 2 else -0.8), 6 + k * 4.5, SZ], size=[0.35, 5.2, 0.35], color="#fff8d0", glow=1.4, rotZ=(18 if k % 2 else -18)) for k in range(6)], **{"from": f0, "until": f0 + n})
CART = lambda x, z: [dict(shape="box", pos=[x, 1.4, z], size=[3.0, 1.1, 1.8], color="#9a6a3a"), dict(shape="box", pos=[x, 2.1, z], size=[3.0, 0.3, 1.8], color="#7a4a2a"),
                     dict(shape="cyl", pos=[x - 1, 0.7, z + 1.0], size=[0.7, 0.2], color="#3a2a1a", rotX=90), dict(shape="cyl", pos=[x + 1, 0.7, z + 1.0], size=[0.7, 0.2], color="#3a2a1a", rotX=90),
                     dict(shape="cyl", pos=[x - 1, 0.7, z - 1.0], size=[0.7, 0.2], color="#3a2a1a", rotX=90), dict(shape="cyl", pos=[x + 1, 0.7, z - 1.0], size=[0.7, 0.2], color="#3a2a1a", rotX=90),
                     dict(shape="box", pos=[x - 0.6, 2.6, z], size=[0.8, 0.7, 0.8], color="#e8a03a"), dict(shape="box", pos=[x + 0.6, 2.6, z], size=[0.8, 0.7, 0.8], color="#d84a3a")]
SCHOOL = [dict(shape="box", pos=[-6, 3.5, -24], size=[10, 7, 6], color="#d8a070"), dict(shape="box", pos=[-6, 7.15, -24], size=[10.6, 0.3, 6.6], color="#8a4a3a"),
          dict(shape="box", pos=[-6, 5.4, -20.9], size=[4.2, 1.1, 0.1], color="#f4efe4"), dict(shape="box", pos=[-6, 1.6, -20.95], size=[1.8, 3.2, 0.1], color="#5a3a2a"),
          dict(shape="box", pos=[-9.5, 3.8, -20.95], size=[1.6, 1.6, 0.1], color="#a8d0e8", glow=0.1), dict(shape="box", pos=[-2.5, 3.8, -20.95], size=[1.6, 1.6, 0.1], color="#a8d0e8", glow=0.1)]
ICE = lambda x, y, z, s=1.6, f0=None: props(dict(shape="box", pos=[x, y, z], size=[s, s, s], color="#bfe8ff", glow=0.35, rotY=30), dict(shape="box", pos=[x + s * 0.5, y + s * 0.3, z + 0.3], size=[s * 0.6, s * 0.9, s * 0.6], color="#dff4ff", glow=0.35, rotY=-20), **({"from": f0} if f0 is not None else {}))
FROZEN = lambda f0=None: props(dict(shape="cyl", pos=[-22, 1.1, -16], size=[3.9, 2.3], color="#bfe8ff", glow=0.35), dict(shape="cyl", pos=[-22, 3.6, -16], size=[1.1, 3.0], color="#dff4ff", glow=0.4),
                               dict(shape="box", pos=[-20, 2.6, -14], size=[1, 1.6, 1], color="#dff4ff", glow=0.4, rotY=30), **({"from": f0} if f0 is not None else {}))
BALL = lambda x, y, z: dict(shape="cyl", pos=[x, y, z], size=[0.45, 0.9], color="#f2efe6")
GOLDGLOW = lambda n=220: EMBERS([SX, 4, SZ], n, (14, 10, 14), 0.22)
RAIN = {"type": "rain", "count": 2600, "length": 1.4, "opacity": 0.35}

MANUAL = {}
def S(id, cue, scene, actors, camera, vfx=(), crowds=(), sound=None, sfx=(), stone=True, **over):
    CUE[0] = cue
    for a in actors:
        if a.get("talk") is None and a["character"] in NICOS: a["talk"] = True
        if a.get("talk") is False: del a["talk"]
    s = {"id": f"{len(shots) + 1:02d}_{id}", "cue": cue, **json.loads(json.dumps(SCENES[scene])), "actors": actors, "camera": camera}
    v = list(vfx)
    if stone is True: v.insert(0, STONE())
    elif stone: v[0:0] = stone if isinstance(stone, list) else [stone]
    if scene == "storm":   # rain in a box between the camera and what it looks at
        k0 = camera["keys"][0]; p, t = k0["pos"], k0["target"]
        v.append({**RAIN, "centre": [p[i] + (t[i] - p[i]) * 0.4 for i in range(3)], "box": [26, 22, 12]})
    if v: s["vfx"] = v
    if crowds: s["crowds"] = list(crowds)
    if sound: s["sound"] = sound
    sx = list(sfx)
    if scene == "storm": sx.append({"type": "rain_heavy", "at": 0, "dur": "shot", "gain": -6})
    if sx: s["sfx"] = sx
    for k, v in over.items():
        if isinstance(v, dict) and isinstance(s.get(k), dict): s[k] = {**s[k], **v}
        else: s[k] = v
    shots.append(s)

REV = lambda ty=3.9, push=0.15, **kw: cam([-0.7, ty, -10], [2.4, 4.3, 0.5], push=push, **kw)
GLOWS = lambda c, g=0.6: STONE(c, min(g, 0.8))
# ================================================================ A. the rule (0-58), day
S("pueblo", C(0), "day", [], wide(0, -10, side=10, dist=40, h=14, ty=6, whip=-10, push=0.35), stone=GLOWS("white", 0.6), crowds=RING(1, n=50), sound="whoosh", sfx=[P("whoosh_air", at=0)])
S("superpoder", C(3), "day", [A("panadero", -1.5, -2, 15, "smug", clips=[("presentPlate", 4)]), A("maestra", 2.0, -2.4, -20, "bigHappy", clips=[("castUpBoth", 5)])], med(0.2, -2, side=2.5, dist=12, push=0.3),
  vfx=[FLAME([-0.3, 3.9, -0.9], 0.8, 6, **{"from": L(5)}), ICE(2.0, 7.4, -2.4, 0.9, L(6))], crowds=SIDES(2), sfx=[P("fire", 5, gain=-6), P("hiss", 6, gain=-6)])
S("excepto", C(8), "day", [A("beto", 0, -2, 0, "blank", faces=[(10, "worried")], talk=[8, 11])], close(0, -2, side=-1.4, push=0.1), crowds=SIDES(3, n=12), sfx=[P("pop_soft", 10)])
S("diez", C(11), "day", [A("nino", 0, -3, 180, "nervous", clips=[("walk", -900)], path=[{"u": 0, "pos": [0, 4]}, {"u": 1, "pos": [0, -6]}])], cam([0, 4, -7], [5, 6, 14], push=0.3), crowds=RING(4, n=46), sound="whoosh", sfx=[P("transition", at=0)])
S("frente", C(21), "day", [A("nino", -1.5, -10, 90, "worried")], REV(), crowds=RING(5, n=40))
S("brilla", C(34), "day", [A("nino", -1.5, -10, 90, "hollowShock", faces=[(38, "bigHappy")])], REV(shake=IMPACT(L(37), 0.3)),
  stone=CYCLE(L(37), ["dim", "red", "blue", "green", "white", "red"], 7), vfx=[EMBERS([0, 4, -10], 120, (6, 6, 6), 0.18, **{"from": L(37)})], crowds=RING(6, n=40), sfx=[P("riser_burst", 37, gain=-6), P("bell_pop", 39)])
S("fuego", C(43), "day", [A("panadero", 0, -4, 0, "bigHappy", clips=[("castForward", 44)])], med(0, -4, side=-3, push=0.3, whip=8),
  vfx=[{"type": "jet", "from": [0.9, 3.9, -3.2], "dir": [0.5, 0.1, 1], "length": 9, "start": L(44) + 6}], stone=GLOWS("red"), crowds=SIDES(7, "cheer", 14, 0.3), sfx=[P("fire", 45)])
S("hielo", C(46), "day", [A("maestra", 0, -4, 0, "smug", clips=[("castForward", 46)])], med(0, -4, side=3, push=0.3),
  vfx=[ICE(1.6, 0.8, -1.2, 1.6, L(47)), ICE(3.2, 0.7, 0.0, 1.3, L(47) + 4), STEAM([2, 1, -1], 10, 2, "#e8f6ff", 0.4, **{"from": L(47)})], stone=GLOWS("blue"), crowds=SIDES(8, "cheer", 14, 0.3), sfx=[P("hiss", 47)])
S("fuerza", C(49), "day", [A("rodri", -1, -4, 15, "smug", clips=[("castUpBoth", 50)])], med(0, -4, side=-3, push=0.3, rise=1.5),
  vfx=[props(*CART(0.4, -4), keys=[{"f": 0, "pos": [0, 0, 0]}, {"f": L(50) + 2, "pos": [0, 0, 0]}, {"f": L(51) + 8, "pos": [-1.2, 5.2, 0], "ease": "easeOutCubic"}])], stone=GLOWS("green"), crowds=SIDES(9, "cheer", 14, 0.3), sfx=[P("whoosh_quick", 50), P("pop_b", 51)])
S("volar", C(52), "day", [A("lupe", 0, -4, 0, "bigHappy", clips=[("castUpBoth", 56)], lift=[{"f": 0, "y": 0}, {"f": L(56), "y": 0}, {"f": L(58) + 12, "y": 5.5}])], tilt(0, -4, 3.5, 8, dist=12, side=2),
  vfx=[STEAM([0, 0.4, -4], 10, 2, "#ffffff", 0.35, **{"from": L(56)})], stone=GLOWS("white"), crowds=SIDES(10, "stunned", 14), sfx=[P("whoosh_air", 56), P("bell_pop", 58, gain=-4)])
# ================================================================ B. Lupe and Rodri (59-89)
S("lupe", C(59), "day", [A("lupe", 0, -6.4, 0, "bigHappy", faces=[(63, "laugh")], clips=[("armsUp", 63)])], cam([0, 4.2, -6.4], [2.5, 4.4, 2.5], push=0.2), stone=GLOWS("white", 1.6),
  vfx=[EMBERS([0, 4, -9], 120, (6, 6, 6), 0.18)], crowds=RING(11, "cheer", 40, 0.5), sfx=[P("bell_pop", 63), P("crowd_cheer", 64, dur=1.2, gain=-10)])
S("escuela", C(65), "day", [A("lupe", 0, -14, 270, "laugh", clips=[("armsUp", -990)], path=[{"u": 0, "pos": [14, -10]}, {"u": 1, "pos": [-8, -20]}], lift=[{"f": 0, "y": 7}, {"f": 90, "y": 9}])],
  track([12, 9.4, -11], [17, 8.4, -2], [-18, 0, -6]), vfx=[props(*SCHOOL)], crowds=SIDES(12, n=16), sound="whoosh", sfx=[P("whoosh_air", at=0)])
S("techo", C(71), "day", [A("lupe", -6, -24, 0, "bigHappy", clips=[("wave", 72)], lift=[{"f": 0, "y": 7.3}]), A("beto", -3.2, -14, 180, "dotSmile", faces=[(74, "happyArcs")], clips=[("wave", 74)], talk=False)],
  cam([-6, 8, -22], [-2, 3.2, -6], push=0.2), vfx=[props(*SCHOOL)], stone=False, sfx=[P("pop_soft", 72)])
S("rodri", C(76), "day", [A("rodri", 0, -6.4, 0, "smug", faces=[(80, "bigHappy")], clips=[("castUpBoth", 80)])], cam([0, 4.2, -6.4], [-2.5, 4.6, 2.5], push=0.2), stone=GLOWS("green", 1.6),
  vfx=[EMBERS([0, 4, -9], 100, (6, 6, 6), 0.18)], crowds=RING(13, "cheer", 40, 0.4), sfx=[P("bell_pop", 80)])
S("carreta", C(82), "day", [A("rodri", 0, -4, 0, "smug", faces=[(87, "laugh")], clips=[("pointUp", 87), ("castUpBoth", 89)])], cam([0, 5, -4], [4, 3.2, 8], push=0.3, rise=1.2),
  vfx=[props(*CART(0, -4), keys=[{"f": 0, "pos": [2.2, 0, 1]}, {"f": L(86), "pos": [2.2, 0, 1]}, {"f": L(88) + 6, "pos": [0.2, 5.6, 0], "ease": "easeOutCubic"}])], crowds=SIDES(14, "stunned", 14), stone=False, sfx=[P("whoosh_quick", 86), P("pop_b", 88)])
# ================================================================ C. Beto's tenth birthday (90-136)
S("beto", C(90), "day", [A("beto", 0, -2, 10, "dotSmile", clips=[("wave", 90)])], med(0, -2, side=-3, push=0.3, whip=8), crowds=SIDES(15, n=14), stone=False, sound="whoosh", sfx=[P("pop_soft_in", 91)])
S("pare", C(93), "day", [A("beto", 0, -3, 180, "nervous", clips=[("walk", -900)], path=[{"u": 0, "pos": [0, 3]}, {"u": 1, "pos": [0, -6.4]}])], cam([0, 4.4, -6], [-1.5, 5.2, 10], push=0.3), crowds=RING(16, n=46), sfx=[P("clock_tick", 100, gain=-8)])
S("mirando", C(105), "day", [A("beto", 0, -6.4, 180, "nervous")], cam([0, 3.8, -6], [-9, 8, 10], push=0.35), crowds=RING(17, "stunned", 60))
S("nada", C(110), "day", [A("beto", -1.5, -10, 90, "worried")], REV(), stone=STONE("grey", 0.0), sfx=[P("riser_fear", at=L(116), lead=1.5, gain=-10)])
S("chispa", C(116), "day", [A("beto", 0, -6.4, 0, "worried", faces=[(119, "blank"), (122, "hollowShock")])], cam([0, 4.7, -6.4], [1.2, 4.8, 1.2], push=0.12), stone=STONE("grey", 0.0), sfx=[P("clock_tick", 117, gain=-4), P("clock_tick", 120, gain=-4), P("pop_soft", 122)])
S("rio", C(123), "day", [A("vecino", 0, -4, 20, "smug", faces=[(125, "laugh")], talk=[123, 126]), A("panadero", 2.8, -5, -10, "deadpan", faces=[(128, "laugh")])], med(1.4, -4.5, side=3, dist=11, push=0.3), stone=False, crowds=SIDES(18, n=12), sfx=[P("pop_c", 125), P("pop_b", 128)])
S("entera", C(130), "day", [A("beto", 0, -6.4, 0, "worried", faces=[(134, "nervous")])], cam([0, 4, -8], [8, 10, 16], push=0.3), stone=STONE("grey", 0.0), crowds=[c for c in RING(19, "cheer", 66, 0.7)], sfx=[P("crowd_cheer", 133, dur=2.0, gain=-6)])
# ================================================================ D. "el apagado" (137-182), late afternoon
S("apagado", C(137), "late", [A("beto", 0, -2, 0, "worried", faces=[(143, "blank")]), A("nino", -3, -3.2, 40, "laugh", clips=[("reachForward", 141)]), A("nina", 3.2, -3.4, -40, "laugh", clips=[("reachForward", 142)])],
  med(0, -2.6, side=2, dist=12, push=0.3, whip=-8), stone=False, crowds=SIDES(20, n=12), sound="whoosh", sfx=[P("transition", at=0), P("pop_c", 143)])
S("solo", C(144), "late", [A("beto", -11, -18.5, 20, "blank"), A("lupe", -3, -19, -30, "bigHappy"), A("nino", -1.2, -18.4, -50, "laugh"), A("nina", -4.6, -18, 20, "laugh")],
  cam([-6, 3.6, -19], [-9, 4.6, -6], push=0.3), vfx=[props(*SCHOOL)], stone=False, sfx=[P("pop_soft", 149)])
S("escoge", C(150), "late", [A("rodri", 2, -4, -20, "bigHappy", clips=[("reachForward", 153)]), A("nino", -0.6, -4.5, 20, "laugh"), A("nina", 4.4, -4.6, -20, "laugh"), A("beto", 8.5, -3, -60, "worried", faces=[(155, "blank")])],
  med(4, -4, side=-2, dist=13, push=0.3), vfx=[props(BALL(3, 0.45, -2))], stone=False, sfx=[P("pop_soft", 155, gain=-4)])
S("abuela", C(156), "late", [A("abuela", -1.4, -2, 30, "dotSmile", talk=[156, 161]), A("beto", 1.4, -2.2, -30, "worried", talk=False)], med(0, -2, side=2, dist=11, push=0.3), stone=False, crowds=SIDES(21, n=10), sound="whoosh")
S("equivoca", C(161), "late", [A("abuela", 0, -2, 0, "neutralTalk", faces=[(165, "eyesClosedTalk")], talk=[161, 167])], close(0, -2, side=-1.4, push=0.12), stone=False)
S("tarda", C(167), "late", [A("abuela", 0, -2, 0, "dotSmile", faces=[(171, "happyArcs")], talk=[167, 173])], close(0, -2, side=1.4, push=0.12), stone=False, sfx=[P("bell_pop", 172, gain=-8)])
S("llorara", C(173), "late", [A("beto", 0, -2, 0, "worried", faces=[(180, "nervous")], look=[0, -0.06])], close(0, -2, side=-1.4, push=0.12), stone=False, sfx=[P("riser_fear", at=L(183), lead=2.0, gain=-8)])
# ================================================================ E. the storm (183-270)
S("tormenta", C(183), "storm", [], wide(0, -10, side=-8, dist=36, h=12, ty=7, push=0.35, shake=RUMBLE(L(188), 40, 0.4)), vfx=[WIND((0, 8, -8)), BOLT(L(188) + 6, 4)], crowds=[crowd([-20, -24, 20, 8], 30, 90, 22, "worried", walk=0.6, walkDir=90, run=True)],
  sound="whoosh", sfx=[P("thunder", 188), P("whoosh_air", at=0)])
S("rayo", C(190), "storm", [], cam([0, 5, -10], [3, 3, 4], push=0.3, shake=IMPACT(L(192), 0.9)), vfx=[BOLT(L(192), 6), EMBERS([0, 4, -10], 200, (5, 5, 5), 0.25, **{"from": L(192)})], stone=STONE("white", 0.8, until=L(193)), sound="hit", sfx=[P("thunder", 192), P("anvil", 192, gain=-6)])
S("partio", C(199), "storm", [], cam([0, 3.6, -10], [-2.5, 3.2, -3], push=0.15, shake=IMPACT(L(203), 0.7)),
  stone=HALVES(keys=lambda s: [{"f": 0, "pos": [0, 0, 0], "rot": [0, 0, 0]}, {"f": L(203), "pos": [0, 0, 0], "rot": [0, 0, 0]}, {"f": L(203) + 8, "pos": [s * 0.74, 0, 0], "rot": [0, 0, -s * 14], "ease": "easeOutCubic"}], c="white", glow=0.5),
  vfx=[EMBERS([0, 4, -10], 160, (4, 6, 4), 0.2, **{"from": L(203)})], sfx=[P("anvil", 203), P("riser_burst", 205, gain=-8)])
S("locos", C(206), "storm", [], wide(0, -10, side=8, dist=26, h=9, ty=5, push=0.35, shake=RUMBLE(0, 60, 0.35)), stone=HALVES(c="white", glow=0.45),
  vfx=[FLAME([15, 4.6, -16], 2.4, 12), FLAME([-18, 4.6, -4], 2.0, 10), FROZEN(), WIND((0, 8, -8)), EMBERS([0, 6, -10], 300, (30, 14, 20), 0.2)], crowds=[crowd([-14, -6, 14, 8], 40, 180, 23, "panic", walk=0.5, run=True, bothWays=True)],
  sfx=[P("crowd_panic", at=0, dur="shot", gain=-8), P("fire", 210, gain=-6)])
S("toldos", C(214), "storm", [A("panadero", 12, -12, -60, "scream", clips=[("armsUp", 216)])], cam([13, 4.5, -14], [6, 4, -2], push=0.3, shake=RUMBLE(0, 40, 0.3)), stone=HALVES(c="white", glow=0.45),
  vfx=[FLAME([12.6, 4.2, -11.3], 0.9, 6), FLAME([15, 4.8, -16], 2.6, 14, **{"from": L(218)}), FLAME([15, 4.8, -18], 2.2, 10, **{"from": L(219)}), EMBERS([15, 6, -16], 200, (6, 8, 6), 0.22, **{"from": L(218)})], sfx=[P("fire", 218), P("whoosh_quick", 218)])
S("fuente", C(221), "storm", [A("maestra", -8.5, -15, -130, "hollowShock", clips=[("castForward", 222)])], cam([-11, 3.4, -18], [-2.5, 4.5, -8], push=0.3), stone=False,
  vfx=[FROZEN(L(226)), STEAM([-22, 2, -16], 14, 3, "#e8f6ff", 0.45, **{"from": L(226)})], sfx=[P("hiss", 226), P("anvil", 227, gain=-10)])
S("nubes", C(229), "storm", [A("lupe", 0, -6, 0, "scream", clips=[("armsUp", 230)], lift=[{"f": 0, "y": 0}, {"f": L(230), "y": 0}, {"f": L(234), "y": 16, "ease": "linear"}])],
  {"fov": 50, "keys": [{"u": 0, "pos": [4, 3.4, 8], "target": [0, 4, -6]}, {"u": 1, "pos": [5, 9, 9], "target": [0, 18, -6], "ease": "easeInOutSine"}]}, sound="whoosh", sfx=[P("whoosh_air", 230), P("riser", 231, gain=-8)])
S("bajar", C(235), "storm", [A("lupe", 0, -6, 0, "scream", faces=[(237, "worried")], clips=[("armsUp", -990)], lift=[{"f": 0, "y": 18}, {"f": 80, "y": 19}])], cam([0, 22.6, -6], [1.6, 23, 3], push=0.1),
  vfx=[{"type": "cloud", "pos": [-5, 24, -24], "size": 9, "dark": 0.8, "rain": 0.5, "glow": 0.22}, {"type": "cloud", "pos": [7, 27, -28], "size": 9, "dark": 0.8, "rain": 0, "glow": 0.22}], stone=False)
S("alcalde", C(239), "storm", [A("alcalde", 0, -2, 0, "angryTalk", faces=[(242, "scream")], clips=[("castUpBoth", 242)], talk=[239, 248])], close(0, -2, side=1.4, push=0.12), stone=False, vfx=[WIND((0, 6, -2), 140, 30)], sfx=[P("pop_b", 242)])
S("rodri", C(248), "storm", [A("rodri", 0, -4, 180, "grittedAngry", clips=[("walk", -900)], path=[{"u": 0, "pos": [0, 1]}, {"u": 1, "pos": [0, -6.5]}])], cam([0, 4.4, -7], [-4, 5.5, 8], push=0.3), stone=HALVES(c="white", glow=0.6))
S("aires", C(252), "storm", [A("rodri", 0, -6.5, 180, "hollowShock", faces=[(256, "scream")], clips=[("armsUp", 255)], path=[{"f": 0, "pos": [0, -6.5]}, {"f": L(255), "pos": [0, -6.5]}, {"f": L(259) + 8, "pos": [10, 6]}],
  lift=[{"f": 0, "y": 0}, {"f": L(255), "y": 0}, {"f": L(257), "y": 7}, {"f": L(259) + 8, "y": 0.2}])], cam([2, 4.5, -4], [-12, 6, 12], push=0.2, shake=IMPACT(L(255), 0.8)),
  stone=HALVES(c="white", glow=0.5), vfx=[EMBERS([0, 4, -10], 160, (4, 6, 4), 0.2, **{"from": L(255)})], sound="hit", sfx=[P("anvil", 255), P("whoosh_air", 256), P("pop_b", 259)])
S("otro", C(260), "storm", [A("vecino", 0, -6.5, 180, "hollowShock", faces=[(263, "scream")], path=[{"f": 0, "pos": [0, -6.5]}, {"f": L(262), "pos": [0, -6.5]}, {"f": L(264), "pos": [-9, 4]}],
  lift=[{"f": 0, "y": 0}, {"f": L(262), "y": 0}, {"f": L(263), "y": 6}, {"f": L(264) + 4, "y": 0.2}], clips=[("armsUp", 262)]),
  A("panadero", 0, 2, 180, "grittedAngry", path=[{"f": 0, "pos": [3, 2]}, {"f": L(265), "pos": [0, -6.5]}], clips=[("walk", -900)])], cam([0, 4.5, -5], [8, 6, 12], push=0.2, shake=IMPACT(L(262), 0.6)),
  stone=HALVES(c="white", glow=0.5), sfx=[P("anvil", 262, gain=-3), P("whoosh_air", 263)])
S("lejos", C(266), "storm", [A("panadero", 0, -6.5, 180, "scream", path=[{"f": 0, "pos": [0, -6.5]}, {"f": 8, "pos": [0, -6.5]}, {"f": 40, "pos": [-6, 10]}], lift=[{"f": 0, "y": 0}, {"f": 8, "y": 0}, {"f": 22, "y": 8}, {"f": 40, "y": 0.2}], clips=[("armsUp", 266)])],
  wide(0, -8, side=10, dist=28, h=12, ty=4, push=0.3, shake=IMPACT(8, 0.6)), stone=HALVES(c="white", glow=0.5), crowds=[crowd([-16, 2, 16, 12], 40, 180, 24, "panic")], vfx=[EMBERS([0, 4, -10], 160, (4, 6, 4), 0.2)], sfx=[P("anvil", at=8, gain=-3), P("crowd_panic", at=0, dur="shot", gain=-10)])
# ================================================================ F. Beto understands (271-313)
S("entendi", C(271), "storm", [A("beto", 0, 2, 180, "hollowShock", faces=[(272, "blank")])], cam([0, 4.7, 2], [-1.2, 4.8, -6], push=0.12), stone=False, sfx=[P("riser_fear", at=L(273), lead=1.0, gain=-6)])
S("rechazaba", C(273), "storm", [], cam([0, 3.6, -10], [4.5, 3.6, 0], push=0.25, shake=RUMBLE(0, 60, 0.25)), stone=HALVES(c="white", glow=0.3), vfx=[EMBERS([0, 4, -10], 220, (5, 6, 5), 0.2)], sfx=[P("hiss", 275, gain=-8)])
S("ninguno", C(282), "storm", [A("beto", 0, 2, 180, "blank", faces=[(285, "grittedAngry")])], cam([0, 4.7, 2], [1.4, 4.6, -6], push=0.12), stone=False, sfx=[P("pop_b", 286)])
S("camine", C(287), "storm", [A("beto", 0, 0, 180, "grittedAngry", clips=[("walk", -900)], path=[{"u": 0, "pos": [0, 6]}, {"u": 1, "pos": [0, -4]}])], track([0, 3.8, 5], [11, 4.6, 7], [0, 0, -9]),
  vfx=[FLAME([-4, 1.2, 0], 2.0, 10), FLAME([-4.5, 1.2, -4], 1.6, 8), ICE(4, 0.8, 1, 1.8), ICE(4.4, 0.8, -3, 1.6), ICE(5.6, 1, -6, 2.0), STEAM([4, 1, -1], 8, 2, "#e8f6ff", 0.35)], stone=HALVES(c="white", glow=0.5), sfx=[P("fire", 290, gain=-6), P("hiss", 293, gain=-6)])
S("empujo", C(294), "storm", [A("beto", -1.5, -10, 90, "grittedAngry", faces=[(301, "hollowShock")])], REV(push=0.2), stone=HALVES(c="white", glow=0.5), sfx=[P("clock_tick", 299, gain=-6)])
S("mitades", C(302), "storm", [A("beto", -1.5, -10, 90, "grittedAngry", clips=[("castUpBoth", 303)])], REV(push=0.12), stone=HALVES(c="white", glow=0.5))
S("junte", C(309), "storm", [A("beto", -1.5, -10, 90, "grittedAngry", faces=[(313, "scream")], clips=[("castUpBoth", -990)])], REV(push=0.12, shake=RUMBLE(0, 40, 0.3)),
  stone=HALVES(c="white", glow=0.5, keys=lambda s: [{"f": 0, "pos": [s * 0.74, 0, 0], "rot": [0, 0, -s * 14]}, {"f": L(311), "pos": [s * 0.6, 0, 0], "rot": [0, 0, -s * 10]}, {"f": L(313) + 4, "pos": [0, 0, 0], "rot": [0, 0, 0], "ease": "easeInCubic"}]),
  sfx=[P("riser", at=L(313) + 4, lead=1.84, gain=-8), P("anvil", 313)])
# ================================================================ G. gold (314-363)
S("brillar", C(314), "storm", [A("beto", -1.5, -10, 90, "hollowShock")], REV(push=0.25, shake=IMPACT(L(317), 0.4)), stone=STONE("white", 0.55), vfx=[EMBERS([0, 4, -10], 200, (8, 8, 8), 0.2)], sfx=[P("riser_burst", 317, gain=-6)])
S("nunca", C(320), "storm", [A("lupe", -1.4, 0, 180, "hollowShock", lift=[{"f": 0, "y": 9}, {"f": 60, "y": 8}]), A("abuela", 1.6, 0.4, 200, "worried", faces=[(326, "dotSmile")]), A("alcalde", 4.6, 0.6, 210, "hollowShock")],
  cam([1.5, 5, 0], [0, 5.5, -9], push=0.3), stone=False, crowds=[crowd([-14, 2, 14, 10], 40, 180, 25, "stunned")])
S("dorado", C(331), "gold", [A("beto", -1.5, -10, 90, "bigHappy", clips=[("castUpBoth", -990)])], cam([-0.6, 4.2, -10], [3.4, 4.6, 3.5], push=0.3, shake=IMPACT(0, 0.8)), stone=STONE("gold", 1.3), vfx=[GOLDGLOW(400)], sound="hit", sfx=[P("bell_pop", at=0), P("riser_burst", at=0, gain=-4)])
S("apago", C(332), "gold", [], wide(0, -10, side=-8, dist=28, h=10, ty=4, push=0.35), stone=STONE("gold", 1.0),
  vfx=[FLAME([15, 4.8, -16], 2.4, 12, until=L(334)), STEAM([15, 5, -16], 14, 3, "#c8c0b8", 0.4, **{"from": L(334)}), FROZEN(None) | {"until": L(338)}, STEAM([-22, 2, -16], 14, 3, "#e8f6ff", 0.4, **{"from": L(338)}), GOLDGLOW(260)],
  crowds=[crowd([-16, 2, 16, 12], 40, 180, 26, "stunned")], sfx=[P("hiss", 334), P("drip", 338), P("splash", 339, gain=-8)])
S("lado", C(340), "gold", [A("lupe", 1.6, -2, -20, "dotSmile", faces=[(345, "bigHappy")], lift=[{"f": 0, "y": 9}, {"f": L(345), "y": 0, "ease": "easeOutCubic"}]), A("beto", -1.2, -2.2, 20, "bigHappy", talk=False)],
  cam([0.2, 4.6, -2], [2, 5.4, 10], push=0.2), stone=STONE("gold", 0.9), vfx=[GOLDGLOW(160)], sfx=[P("pop_soft", 345), P("bell_pop", 347, gain=-6)])
S("abuela2", C(349), "gold", [A("abuela", -1, -2, 30, "dotSmile", clips=[("walk", -900)], path=[{"u": 0, "pos": [-6, 0]}, {"u": 0.8, "pos": [-1.4, -2]}, {"u": 1, "pos": [-1.4, -2]}]), A("beto", 1.4, -2.2, -40, "bigHappy", talk=False)],
  med(0, -2, side=2, dist=12, push=0.3), stone=STONE("gold", 0.9), vfx=[GOLDGLOW(120)])
S("guardian", C(357), "gold", [A("abuela", 0, -2, 0, "dotSmile", faces=[(359, "happyArcs"), (362, "neutralTalk")], talk=[357, 364])], close(0, -2, side=-1.4, push=0.12), stone=STONE("gold", 0.9), vfx=[GOLDGLOW(100)], sfx=[P("bell_pop", 363, gain=-4)])
# ================================================================ H. coda (364-394), morning
S("ahora", C(364), "morn", [A("beto", 0, -6.4, 0, "dotSmile", faces=[(369, "happyArcs")])], cam([0, 4, -8], [5, 5.5, 6], push=0.35, whip=-8), stone=STONE("gold", 0.8), crowds=SIDES(27, n=18), sound="whoosh", sfx=[P("transition", at=0)])
S("yanadie", C(372), "morn", [A("beto", 0, -2, 0, "bigHappy"), A("nino", -2.8, -2.8, 40, "bigHappy", clips=[("wave", 374)]), A("nina", 3, -3, -40, "bigHappy", clips=[("wave", 375)]), A("rodri", 5.6, -4.4, -40, "happyArcs")],
  med(0.5, -3, side=2, dist=13, push=0.3), stone=False, crowds=SIDES(28, "cheer", 12, 0.3), sfx=[P("pop_c", 377)])
S("todos", C(379), "morn", [A("lupe", -6, -8, 90, "laugh", clips=[("armsUp", -990)], lift=[{"f": 0, "y": 6}, {"f": 90, "y": 8}], path=[{"u": 0, "pos": [-10, -14]}, {"u": 1, "pos": [8, -6]}]), A("panadero", -7, -2, 30, "bigHappy", clips=[("presentPlate", 381)]), A("maestra", 7, -2, -30, "smug", clips=[("castForward", 382)])],
  wide(0, -6, side=-6, dist=22, h=8, ty=5, push=0.35), stone=STONE("gold", 0.8), vfx=[FLAME([-6.5, 3.9, -0.9], 0.7, 5, **{"from": L(381) + 4}), ICE(7.8, 0.8, 0, 1.2, L(383))], crowds=SIDES(29, n=14, x0=10, x1=20), sfx=[P("whoosh_air", at=0, gain=-6), P("fire", 382, gain=-8), P("hiss", 383, gain=-8)])
S("tocar", C(386), "morn", [A("beto", 0, -6.4, 0, "smug", faces=[(391, "dotSmile")])], cam([0, 4.4, -7], [1.4, 4.8, 1.5], push=0.12), stone=STONE("gold", 0.9), vfx=[GOLDGLOW(140)], sound="hit", sfx=[P("bell_pop", 394)])

# ---------------------------------------------------------------- faces stay alive: give one-face actors a second face half-way
cues = [s["cue"] for s in shots] + [len(W)]
for i, s in enumerate(shots):
    n = (fr(cues[i + 1]) if cues[i + 1] < len(W) else fr(len(W) - 1) + 32) - fr(s["cue"])
    for a in s["actors"]:
        if len(a["faces"]) == 1 and n > 30:
            a["faces"].append({"f": n // 2, "v": PAIR.get(a["faces"][0]["v"], "blank")})
    for x in s.get("sfx", []):
        if "word" in x: x["at"] = fr(x.pop("word")) - fr(s["cue"])
        x["at"] = max(0, x.get("at", 0)) if x.get("lead") is None else x.get("at", 0)

story = {"audio": "audio/sin-poder.wav", "names": ["Beto", "Lupe", "Rodri"], "sfx": [], "endHoldFrames": 32, "cast": json.load(open(os.path.join(HERE, "cast.json"))), "shots": shots}
json.dump(story, open(os.path.join(HERE, "story.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print(f"{len(shots)} shots")
