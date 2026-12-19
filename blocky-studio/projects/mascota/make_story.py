"""Writes story.json for 'En este pueblo todos tienen una mascota mágica excepto yo'. One line per shot, cued on the word it starts on.
usage: python projects/mascota/make_story.py   (run from the studio folder)"""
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
PZ = lambda **k: dict(set="villagePlaza", setParams={"fountain": [-14, -18], "stalls": STALLS, "lamps": [[-14, -2], [14, -4], [-14, 18], [14, 18]], **k}, look="DAY_COOL")
SH = {"shadow": {"focus": [0, 0, -8], "extent": 50}}
ICE_SKY = {"top": "#8aa4c8", "horizon": "#dfe8f2", "gradientHeight": 0.5, "haze": "#e8eef6", "hazeHeight": 0.08, "cloudLight": "#f4f6fa", "cloudDark": "#b8c4d4", "cloudCover": 0.8, "cloudScale": 1.2, "cloudSeed": 4}
ICE = {"sky": ICE_SKY, "fog": {"color": "#d8e4f0", "density": 0.007},
       "lights": {"hemi": {"sky": "#e8f0ff", "ground": "#a8b4c4", "intensity": 1.1}, "key": {"color": "#e8f0ff", "intensity": 1.7, "from": [0.5, 0.6, 0.6], "shadow": True}}, "post": POST(1.0, (0.94, 0.99, 1.08), 0.75, 0.3, 0.9)}
ICEN_SKY = {"top": "#080c1c", "horizon": "#1e2c48", "gradientHeight": 0.5, "haze": "#202a40", "hazeHeight": 0.05, "cloudLight": "#3a4660", "cloudDark": "#101624", "cloudCover": 0.6, "cloudScale": 1.1, "cloudSeed": 7}
ICEN = {"sky": ICEN_SKY, "fog": {"color": "#141c30", "density": 0.008},
        "lights": {"hemi": {"sky": "#7a8ac0", "ground": "#2a3040", "intensity": 1.0}, "key": {"color": "#b8c8f0", "intensity": 1.5, "from": [0.4, 0.6, 0.6], "shadow": True}}, "post": POST(1.12, (0.96, 0.98, 1.06), 0.85, 0.6, 0.8, 0.16)}
FIRE = {"sky": ICEN_SKY, "fog": {"color": "#2a1c24", "density": 0.006},
        "lights": {"hemi": {"sky": "#b0a0a8", "ground": "#4a3a30", "intensity": 1.1}, "key": {"color": "#ffb878", "intensity": 2.4, "from": [0.4, 0.55, 0.7], "shadow": True}}, "post": POST(1.1, (1.1, 0.99, 0.88), 1.05, 0.6, 0.8, 0.12)}
NIGHTS = {"sky": ICEN_SKY, "fog": {"color": "#1c2238", "density": 0.006},
          "lights": {"hemi": {"sky": "#8a90c0", "ground": "#3a3030", "intensity": 1.05}, "key": {"color": "#ffc890", "intensity": 1.9, "from": [0.4, 0.6, 0.6], "shadow": True}}, "post": POST(1.1, (1.05, 0.98, 0.94), 1.0, 0.55, 0.82, 0.12)}
SCENES = {
    "ice":   {**PZ(lit=0.0), "lookOverrides": ICE, **SH},
    "icen":  {**PZ(lit=0.0), "lookOverrides": ICEN, **SH},
    "fire":  {**PZ(lit=0.5), "lookOverrides": FIRE, **SH},
    "night": {**PZ(lit=0.6), "lookOverrides": NIGHTS, **SH},
    "day":   {**PZ(), "lookOverrides": DAY, **SH},
    "late":  {**PZ(lit=0.2), "lookOverrides": LATE, **SH},
    "storm": {**PZ(lit=0.7), "lookOverrides": STORM, **SH},
    "gold":  {**PZ(lit=0.7), "lookOverrides": GOLD, **SH},
    "morn":  {**PZ(lit=0.1), "lookOverrides": MORN, **SH},
}
# ---------------------------------------------------------------- actors and faces
NICOS = {"tono"}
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
def S(id, cue, scene, actors, camera, vfx=(), crowds=(), sound=None, sfx=(), stone=False, **over):
    CUE[0] = cue
    for a in actors:
        if a.get("talk") is None and a["character"] in NICOS: a["talk"] = True
        if a.get("talk") is False: del a["talk"]
    s = {"id": f"{len(shots) + 1:02d}_{id}", "cue": cue, **json.loads(json.dumps(SCENES[scene])), "actors": actors, "camera": camera}
    v = list(vfx)
    if stone is True: v.insert(0, STONE())
    elif stone: v[0:0] = stone if isinstance(stone, list) else [stone]
    if scene in SNOWY:   # light snow in a box between the camera and what it looks at
        k0 = camera["keys"][0]; p, t = k0["pos"], k0["target"]
        v.append({**SNOW, "centre": [p[i] + (t[i] - p[i]) * 0.55 for i in range(3)], "box": [26, 20, 14]})
    if scene in ICY: v[0:0] = [ICEFLOOR]
    if v: s["vfx"] = v
    if crowds: s["crowds"] = list(crowds)
    if sound: s["sound"] = sound
    sx = list(sfx)
    if scene in SNOWY: sx.append({"type": "wind", "at": 0, "dur": "shot", "gain": -8})
    if sx: s["sfx"] = sx
    for k, v in over.items():
        if isinstance(v, dict) and isinstance(s.get(k), dict): s[k] = {**s[k], **v}
        else: s[k] = v
    shots.append(s)

REV = lambda ty=3.9, push=0.15, **kw: cam([-0.7, ty, -10], [2.4, 4.3, 0.5], push=push, **kw)
GLOWS = lambda c, g=0.6: STONE(c, min(g, 0.8))
# ---------------------------------------------------------------- pets and winter
import sys; sys.path.insert(0, HERE)
from pets import fox, dragon, phoenix, egg
SNOWY, ICY = {"ice", "icen"}, {"ice", "icen"}
SNOW = {"type": "rain", "count": 1400, "length": 0.22, "opacity": 0.75}
ICEFLOOR = props(*[dict(shape="box", pos=[x, 0.04, z], size=[w, 0.06, d], color="#e4f0fa", glow=0.04) for x, z, w, d in
                   ((-8, -6, 14, 10), (9, -14, 12, 9), (2, 6, 16, 8), (-16, 8, 8, 10), (16, 4, 8, 10), (0, -22, 18, 8))],
                 dict(shape="cyl", pos=[-14, 1.2, -18], size=[3.9, 2.4], color="#cfe6f8", glow=0.15))
FROSTFOX = dict(col="#b8c8d8", glow=0)
FROSTDRAGON = dict(col="#8aa4a8", dark="#6a8488")
EGGH = lambda ax, az, **k: egg(ax + 0.9, 3.0, az + 1.0, **k)          # the egg held out (presentPlate) by an actor facing the camera
EGGBIG = lambda x, y, z, **k: egg(x, y, z, s=2.2, **k)
def PETS_TOWN(n=8, seed=0, frost=False, t0=None):
    """a few pets around the plaza for crowd shots"""
    spots = [(-10, -6, 1), (-6, 2, -1), (7, -4, -1), (11, 3, 1), (-13, -14, 1), (12, -14, -1), (-3, -16, 1), (4, 6, 1)][:n]
    out = []
    for k, (x, z, d) in enumerate(spots):
        f = fox(x, 0, z, d, s=1.3, **(FROSTFOX if frost else {})) if (k + seed) % 2 else dragon(x, 0, z, d, s=1.3, **(FROSTDRAGON if frost else {}))
        out.append(props(*f))
    return out
CHEER = lambda seed, n=40: [crowd([-18, -24, 18, -12], n, 0, seed, "cheer", 0.5), crowd([-18, 6, -8, 14], n // 3, 160, seed + 1, "cheer", 0.5, pal="fire"), crowd([8, 6, 18, 14], n // 3, 200, seed + 2, "cheer", 0.5, pal="fire")]
SAD = lambda seed, n=40: [crowd([-18, -24, 18, -12], n, 0, seed, "worried"), crowd([-18, 4, -8, 12], n // 3, 160, seed + 1, "worried", pal="fire"), crowd([8, 4, 18, 12], n // 3, 200, seed + 2, "worried", pal="fire")]
BREADSTICK = lambda x, y, z: [dict(shape="box", pos=[x, y, z], size=[0.1, 0.1, 1.6], color="#6a4a2a", rotX=-20), dict(shape="box", pos=[x, y + 0.25, z + 0.8], size=[0.6, 0.35, 0.4], color="#d8a060")]
SCHOOL = [dict(shape="box", pos=[-6, 3.5, -24], size=[10, 7, 6], color="#d8a070"), dict(shape="box", pos=[-6, 7.15, -24], size=[10.6, 0.3, 6.6], color="#8a4a3a"),
          dict(shape="box", pos=[-6, 5.4, -20.9], size=[4.2, 1.1, 0.1], color="#f4efe4"), dict(shape="box", pos=[-6, 1.6, -20.95], size=[1.8, 3.2, 0.1], color="#5a3a2a"),
          dict(shape="box", pos=[-9.5, 3.8, -20.95], size=[1.6, 1.6, 0.1], color="#a8d0e8", glow=0.1), dict(shape="box", pos=[-2.5, 3.8, -20.95], size=[1.6, 1.6, 0.1], color="#a8d0e8", glow=0.1)]
def FLY(path, f0, f1, s=1.3, d=1):
    """the phoenix flying along a list of [x, y, z] points between local frames f0 and f1, with a trail of embers"""
    x0, y0, z0 = path[0]
    keys = [{"f": f0 + (f1 - f0) * k // (len(path) - 1), "pos": [p[0] - x0, p[1] - y0, p[2] - z0]} for k, p in enumerate(path)]
    return [props(*phoenix(x0, y0, z0, d, s=s), keys=keys), ]
TOWNSPOTS = [(-4, -6), (5, -8), (-2, 4)]

# ================================================================ A. the rule (0-48), day
S("pueblo", C(0), "day", [], wide(0, -8, side=10, dist=36, h=12, ty=4, whip=-10, push=0.35), vfx=PETS_TOWN(8), crowds=SIDES(1, n=26, z0=-20, z1=-8, x0=4, x1=18), sound="whoosh", sfx=[P("whoosh_air", at=0), P("bell_pop", 6, gain=-6)])
S("excepto", C(8), "day", [A("tono", 0, -2, 0, "blank", faces=[(10, "worried")], clips=[("presentPlate", -990)], talk=[8, 11])], close(0, -2, side=-1.4, push=0.12), vfx=[props(*EGGH(0, -2))], crowds=SIDES(2, n=12), sfx=[P("pop_soft", 10)])
S("regalan", C(11), "day", [A("maestra", 0, -2, 0, "bigHappy", clips=[("presentPlate", 13)], talk=[11, 18])], med(0, -2, side=3, push=0.3),
  vfx=[props(*egg(0.9, 3.0, -1.0, s=1.0), **{"from": L(15)}), props(dict(shape="box", pos=[0.9, 2.9, -1.0], size=[1.1, 0.3, 1.1], color="#f4e8d0"), **{"from": L(15)})], crowds=SIDES(3, n=14), sound="whoosh", sfx=[P("pop_soft_in", 15)])
S("abre", C(18), "day", [], cam([0, 1.4, -2], [1.5, 2.6, 4.5], push=0.15, shake=IMPACT(L(23), 0.3)),
  vfx=[props(dict(shape="cyl", pos=[0, 0.35, -2], size=[1.6, 0.7], color="#8a6a4a")), props(*EGGBIG(0, 0.7, -2), until=L(23)),
       props(*[dict(shape="box", pos=[dx, 1.0, -2 + dz], size=[0.5, 0.5, 0.06], color="#8a8a90", rotZ=dx * 60) for dx, dz in ((-0.6, 0.5), (0.6, 0.5), (0, -0.6))], **{"from": L(23)}),
       props(*dragon(0, 0.7, -2, 1, s=1.2), keys=[{"f": L(23), "pos": [0, -0.6, 0]}, {"f": L(24) + 6, "pos": [0, 0.2, 0], "ease": "easeOutCubic"}], **{"from": L(23)}),
       EMBERS([0, 1.6, -2], 80, (3, 2, 3), 0.15, **{"from": L(23)})], sfx=[P("pop", 23), P("bell_pop", 25)])
S("vida", C(24), "day", [A("nino", 0, -2, 0, "bigHappy", faces=[(28, "laugh")], clips=[("castUpBoth", 26)])], med(0, -2, side=-3, push=0.3), vfx=[props(*dragon(1.8, 0, -0.6, -1))], crowds=SIDES(4, "cheer", 14, 0.4), sfx=[P("crowd_cheer", 27, dur=1.2, gain=-12)])
# ================================================================ B. Sofi and Memo (31-65)
S("sofi", C(31), "day", [A("sofi", 0, -2, 10, "bigHappy", clips=[("wave", 32)])], med(0, -2, side=3, push=0.3, whip=8), vfx=[props(*fox(-1.6, 0, -0.4, 1))], crowds=SIDES(5, n=14), sound="whoosh", sfx=[P("pop_soft_in", 36)])
S("oscuridad", C(37), "night", [A("sofi", 0, -4, 0, "dotSmile", clips=[("walk", -900)], path=[{"u": 0, "pos": [-3, 2]}, {"u": 1, "pos": [2, -6]}])],
  track([-1, 3.4, 0], [3, 4.2, 11], [3, 0, -6]), vfx=[props(*fox(-1.6, 0, 1.2, 1, glow=0.7), keys=[{"f": 0, "pos": [0, 0, 0]}, {"f": 80, "pos": [5, 0, -8], "ease": "linear"}])], sfx=[P("bell_pop", 38, gain=-6)])
S("memo", C(49), "day", [A("memo", 0, -2, -10, "smug", faces=[(53, "laugh")])], med(0, -2, side=-3, push=0.3, whip=-8), vfx=[props(*dragon(1.0, 5.6, -2.2, -1, s=1.2), keys=BOB(0, 8, 7) if False else None)] if False else [props(*dragon(1.2, 5.4, -2.4, -1, s=1.2))], crowds=SIDES(6, n=14), sound="whoosh", sfx=[P("pop_soft_in", 54)])
S("fuego", C(55), "day", [A("memo", -1.4, -2, 20, "bigHappy")], med(0.4, -2, side=3, push=0.3), vfx=[props(*dragon(1.6, 0, -1.4, 1, s=1.5)), {"type": "jet", "from": [3.4, 1.4, -1.4], "dir": [1, 0.15, 0.3], "length": 6, "start": L(56) + 2}], crowds=SIDES(7, n=12), sfx=[P("fire", 56)])
S("presumir", C(58), "day", [A("memo", 0, -2, 0, "smug", faces=[(64, "laugh")], clips=[("presentPlate", 59)])], close(0, -2, side=1.4, push=0.12),
  vfx=[props(*BREADSTICK(0.9, 3.0, -0.6)), FLAME([0.9, 3.4, 0.4], 0.5, 4, **{"from": L(61)}), props(*dragon(-1.6, 4.6, -2.6, 1, s=1.0))], sfx=[P("fire", 61, gain=-8), P("pop_c", 65)])
# ================================================================ C. Toño and the egg (66-150)
S("tono", C(66), "day", [A("tono", 0, -2, 10, "dotSmile", clips=[("wave", 66)])], med(0, -2, side=-3, push=0.3, whip=8), crowds=SIDES(8, n=14), sound="whoosh", sfx=[P("pop_soft_in", 68)])
S("gris", C(69), "day", [], cam([0, 1.3, -2], [0.6, 2.2, 3.2], push=0.15), vfx=[props(dict(shape="cyl", pos=[0, 0.35, -2], size=[1.6, 0.7], color="#8a6a4a")), props(*EGGBIG(0, 0.7, -2))], sfx=[P("pop_soft", 72), P("pop_soft", 77, gain=-4)])
S("once", C(78), "day", [A("tono", 0, -2, 0, "worried", faces=[(85, "blank")], clips=[("presentPlate", -990)], look=[0, -0.05])], close(0, -2, side=1.4, push=0.12), vfx=[props(*EGGH(0, -2))], sfx=[P("clock_tick", 82, gain=-8)])
S("mochila", C(86), "day", [A("tono", 0, -2, 0, "dotSmile", clips=[("walk", -900), ("presentPlate", -990)], path=[{"u": 0, "pos": [-5, 2]}, {"u": 1, "pos": [3, -4]}])],
  track([-3, 3.6, 2], [0, 4.6, 13], [6, 0, -5]), vfx=[props(*EGGH(-5, 2), keys=[{"f": 0, "pos": [0, 0, 0]}, {"f": L(94), "pos": [8, 0, -6], "ease": "linear"}])], crowds=SIDES(9, n=12), sfx=[P("pop_soft", 93)])
S("hablo", C(94), "day", [A("tono", 0, -2, 0, "happyArcs", faces=[(97, "dotSmile")], clips=[("presentPlate", -990)], talk=[94, 96])], cam([0.6, 3.6, -1.2], [-0.6, 4.6, 5], push=0.12), vfx=[props(*EGGH(0, -2))],
  sfx=[P("pop_soft", 97, gain=-6)])
S("rie", C(104), "day", [A("memo", 0, -2, -15, "laugh", faces=[(107, "smug")], talk=[107, 114], clips=[("reachForward", 108)]), A("tono", 3.4, -1.6, -40, "worried", clips=[("presentPlate", -990)], talk=False)],
  med(1.6, -2, side=-2, dist=12, push=0.3), vfx=[props(*EGGH(3.4, -1.6)), props(*dragon(-1.4, 5.2, -2.6, 1))], crowds=SIDES(10, n=12), sfx=[P("pop_c", 105), P("pop_b", 113)])
S("tiralo", C(110), "day", [A("memo", 0, -2, 0, "angryTalk", faces=[(113, "smug")], talk=[110, 114], clips=[("castForward", 113)])], close(0, -2, side=-1.4, push=0.12), sfx=[P("whoosh_quick", 113)])
S("escuela", C(114), "late", [A("tono", -10, -18.5, 20, "worried", clips=[("presentPlate", -990)]), A("nino", -3, -19, -30, "laugh", clips=[("reachForward", 118)]), A("nina", -1.2, -18.4, -50, "laugh"), A("memo", -4.8, -18, 20, "laugh")],
  cam([-6, 3.6, -19], [-9, 4.6, -6], push=0.3), vfx=[props(*SCHOOL), props(*EGGH(-10, -18.5))], sound="whoosh", sfx=[P("transition", at=0), P("pop_c", 120)])
S("maestra", C(123), "late", [A("maestra", -1.4, -2, 30, "neutralTalk", faces=[(127, "eyesClosedTalk")], clips=[("reachForward", 127)]), A("tono", 1.4, -2.2, -30, "worried", clips=[("presentPlate", -990)], talk=False)],
  med(0, -2, side=2, dist=11.5, push=0.3), vfx=[props(*SCHOOL), props(*EGGH(1.4, -2.2))], sfx=[P("pop_soft", 130)])
PARADE = [props(*(fox(x, 0, z, 1, s=1.3) if k % 2 else dragon(x, 0, z, 1, s=1.3)), keys=[{"f": 0, "pos": [0, 0, 0]}, {"f": 80, "pos": [9, 0, 0], "ease": "linear"}]) for k, (x, z) in enumerate(((-16, -6), (-10, -4), (-4, -7), (2, -5), (-20, -3)))]
S("fiesta", C(133), "late", [], wide(-2, -6, side=-6, dist=24, h=8, ty=3.5, push=0.35), vfx=PARADE + [EMBERS([0, 8, -8], 150, (30, 10, 16), 0.2)],
  crowds=[crowd([-22, -12, 14, -2], 30, 90, 11, "cheer", 0.6, walk=0.4, walkDir=90), crowd([-18, -26, 18, -18], 30, 0, 12, "cheer", 0.6)], sound="whoosh", sfx=[P("crowd_cheer", at=0, dur="shot", gain=-12), P("transition", at=0)])
S("desfilo", C(146), "late", [A("tono", 0, -4, 90, "blank", clips=[("walk", -900), ("presentPlate", -990)], path=[{"u": 0, "pos": [-4, -4]}, {"u": 1, "pos": [2, -4]}])], track([-3, 3.8, -4], [-2, 4.4, 7], [6, 0, 0]),
  vfx=[props(*egg(-3.0, 3.0, -4.9), keys=[{"f": 0, "pos": [0, 0, 0]}, {"f": 60, "pos": [6, 0, 0], "ease": "linear"}])], crowds=[crowd([-14, -16, 14, -10], 30, 0, 13, "deadpan")], sfx=[P("pop_soft", 150, gain=-6)])
# ================================================================ D. grandfather (151-174), dusk and night
S("abuelo", C(151), "late", [A("abuelo", -1.4, -2, 30, "dotSmile", talk=[151, 156]), A("tono", 1.4, -2.2, -30, "worried", clips=[("presentPlate", -990)], talk=False)], med(0, -2, side=2, dist=11, push=0.3), vfx=[props(*EGGH(1.4, -2.2))], sound="whoosh")
S("tardan", C(156), "late", [A("abuelo", 0, -2, 0, "neutralTalk", faces=[(160, "dotSmile"), (163, "happyArcs")], talk=[156, 165])], close(0, -2, side=-1.4, push=0.12), sfx=[P("bell_pop", 164, gain=-8)])
S("revisaba", C(165), "night", [A("tono", 0, -2, 0, "dotSmile", faces=[(168, "worried"), (173, "blank")], clips=[("presentPlate", -990)], look=[0, -0.05])], close(0, -2, side=1.4, push=0.12), vfx=[props(*EGGH(0, -2))],
  sfx=[P("clock_tick", 170, gain=-6), P("clock_tick", 173, gain=-6), P("riser_fear", at=L(175), lead=2.0, gain=-8)])
# ================================================================ E. the great frost (175-236)
S("helada", C(175), "ice", [], wide(0, -10, side=-8, dist=34, h=12, ty=6, push=0.35), vfx=PETS_TOWN(6, frost=True), sound="whoosh", sfx=[P("whoosh_air", at=0), P("hiss", 180, gain=-4)])
S("hielo", C(182), "ice", [], cam([0, 2.5, -6], [6, 4.5, 6], push=0.3), vfx=PETS_TOWN(8, 1, frost=True) + [STEAM([0, 0.5, -4], 10, 4, "#f2f6fb", 0.35)], crowds=[crowd([-16, -22, 16, -14], 24, 0, 14, "worried")], sfx=[P("hiss", 188, gain=-6)])
S("dormidas", C(190), "ice", [], cam([0, 1.4, -2], [2.0, 2.6, 4.2], push=0.15), vfx=[props(*fox(-1.2, 0, -2.4, 1, **FROSTFOX)), props(*dragon(1.6, 0, -1.6, -1, **FROSTDRAGON)), STEAM([0, 1, -2], 6, 1.4, "#ffffff", 0.25)], sfx=[P("pop_soft", 196, gain=-6)])
S("zorro", C(197), "ice", [A("sofi", 0, -2, 0, "worried", faces=[(201, "nervous")])], med(0, -2, side=-3, push=0.3, h=3.6, ty=3.0), vfx=[props(*fox(-1.6, 0, 0.2, 1, glow=0.6), until=L(201) + 4), props(*fox(-1.6, 0, 0.2, 1, **FROSTFOX), **{"from": L(201) + 4})], sfx=[P("hiss", 202, gain=-6)])
S("chispa", C(204), "ice", [A("memo", 0, -2, 0, "worried", faces=[(211, "hollowShock")])], med(0, -2, side=3, push=0.3, h=3.6, ty=3.0), vfx=[props(*dragon(1.8, 0, 0.0, -1, **FROSTDRAGON)), STEAM([0.6, 1.6, 0.2], 6, 1, "#9a9aa0", 0.45, **{"from": L(210)})], sfx=[P("hiss", 211, gain=-6)])
S("despertar", C(214), "ice", [A("nino", -2, -3, 30, "worried", clips=[("reachForward", 215)]), A("nina", 2.4, -3.4, -30, "nervous", clips=[("reachForward", 216)])], med(0, -3, side=2, dist=12, push=0.3),
  vfx=[props(*fox(-0.6, 0, -2.0, 1, **FROSTFOX)), props(*dragon(1.6, 0, -2.4, -1, **FROSTDRAGON))], crowds=SAD(15, 30))
S("enfriaron", C(218), "ice", [], cam([10, 5, -16], [2, 3, 0], push=0.3), vfx=[STEAM([12, 8, -20], 10, 4, "#e8eef6", 0.3)], crowds=[crowd([-6, -24, 14, -18], 20, 0, 16, "worried")], sfx=[P("whoosh_air", at=0, gain=-6)])
S("negras", C(224), "icen", [], wide(0, -10, side=8, dist=30, h=10, ty=5, push=0.35), vfx=PETS_TOWN(6, 1, frost=True), crowds=SAD(17, 30), sfx=[P("riser_fear", 230, gain=-12)])
S("lloraba", C(231), "icen", [A("sofi", -1.6, -2, 20, "worried", faces=[(233, "nervous")]), A("memo", 1.6, -2.2, -20, "nervous")], med(0, -2, side=2, dist=12, push=0.3), vfx=[props(*fox(-3.2, 0, -0.6, 1, **FROSTFOX)), props(*dragon(3.4, 0, -0.6, -1, **FROSTDRAGON))], crowds=SAD(18, 30))
# ================================================================ F. the egg wakes (237-286)
S("senti", C(237), "icen", [A("tono", 0, -2, 0, "worried", faces=[(238, "hollowShock")], look=[0.15, -0.1])], close(0, -2, side=-1.4, push=0.12), sound="hit", sfx=[P("pop_b", 239)])
S("caliente", C(243), "icen", [], cam([0, 1.3, -2], [0.6, 2.2, 3.2], push=0.15), vfx=[props(dict(shape="cyl", pos=[0, 0.35, -2], size=[1.6, 0.7], color="#5a4a3a")), props(*EGGBIG(0, 0.7, -2, warm=0.4)), STEAM([0, 2.6, -2], 10, 1.2, "#ffffff", 0.4)], sfx=[P("hiss", 246, gain=-8)])
S("chocolate", C(249), "icen", [A("tono", 0, -2, 0, "hollowShock", faces=[(252, "dotSmile")], clips=[("presentPlate", -990)])], close(0, -2, side=1.4, push=0.12), vfx=[props(*EGGH(0, -2, warm=0.5)), STEAM([0.9, 4.0, -1.0], 8, 0.6, "#ffffff", 0.4)], sfx=[P("pop_soft", 252)])
S("naranja", C(254), "icen", [A("tono", 0, -2, 0, "hollowShock", clips=[("castUpBoth", 255)])], cam([0, 6, -2], [2.5, 3.4, 9], push=0.3),
  vfx=[props(*egg(0, 7.0, -2, s=1.2, warm=0.5), until=L(260)), props(*egg(0, 7.0, -2, s=1.2, warm=1.8), **{"from": L(260)}), EMBERS([0, 7.6, -2], 80, (3, 3, 3), 0.15, **{"from": L(261)})], crowds=SAD(19, 24), sfx=[P("riser", 260, gain=-6)])
S("rompiendo", C(264), "icen", [A("sofi", 0, -2, 0, "scream", faces=[(268, "bigHappy")], clips=[("castUpBoth", 265)], talk=[264, 270])], close(0, -2, side=-1.4, push=0.12, shake=IMPACT(L(266), 0.3)), sfx=[P("pop_b", 266)])
S("crac", C(270), "fire", [], cam([0, 1.4, -2], [1.2, 2.4, 3.6], push=0.15, shake=IMPACT(L(270), 0.5)),
  vfx=[props(dict(shape="cyl", pos=[0, 0.35, -2], size=[1.6, 0.7], color="#5a4a3a")), props(*EGGBIG(0, 0.7, -2, warm=0.7), until=L(271)), props(*EGGBIG(0, 0.7, -2, warm=0.7, crack=True), **{"from": L(271)}), EMBERS([0, 2.4, -2], 30, (3, 2, 3), 0.08, **{"from": L(271)})],
  sound="hit", sfx=[P("anvil", 270, gain=-6), P("anvil", 271, gain=-3), P("pop", 271)])
S("pajarito", C(272), "fire", [], cam([0, 1.8, -2], [1.6, 2.8, 4.4], push=0.15),
  vfx=[props(dict(shape="cyl", pos=[0, 0.35, -2], size=[1.6, 0.7], color="#5a4a3a")), props(*[dict(shape="box", pos=[dx, 1.0, -2 + dz], size=[0.7, 0.7, 0.08], color="#8a8a90", rotZ=dx * 60) for dx, dz in ((-0.9, 0.6), (0.9, 0.6), (0, -0.8))]),
       props(*phoenix(0, 1.6, -2, 1, s=2.2), keys=[{"f": 0, "pos": [0, -1.0, 0]}, {"f": L(275) + 8, "pos": [0, 0.2, 0], "ease": "easeOutCubic"}]), EMBERS([0, 3, -2], 30, (3, 2, 3), 0.08)],
  sfx=[P("riser_burst", 275, gain=-4), P("bell_pop", 277)])
S("fenix", C(280), "fire", [A("tono", 0, -2, 0, "bigHappy", faces=[(284, "laugh")], clips=[("presentPlate", -990)])], close(0, -2, side=1.4, push=0.12), vfx=[props(*phoenix(0.9, 3.5, -0.9, 1, s=1.0)), EMBERS([0.9, 4.4, -1], 14, (2, 1.5, 2), 0.06)], sfx=[P("bell_pop", 281)])
# ================================================================ G. the thaw (287-327)
S("alas", C(287), "fire", [A("tono", 0, -2, 0, "bigHappy", clips=[("castUpBoth", 287)])], cam([0, 6, -2], [3, 3.2, 9], push=0.3),
  vfx=FLY([[0.9, 3.6, -1], [0, 7, -2], [-2, 11, -4]], 0, L(291) + 6, 1.3) + [EMBERS([0, 7, -2], 40, (4, 6, 4), 0.1)], crowds=SAD(20, 24), sfx=[P("whoosh_air", 288), P("riser_burst", 290, gain=-8)])
S("plaza", C(291), "fire", [], wide(0, -8, side=-8, dist=30, h=10, ty=6, push=0.35),
  vfx=FLY([[-14, 9, -4], [-4, 10, -10], [6, 9, -12], [14, 10, -4]], 0, 110, 2.2) + [EMBERS([0, 8, -8], 120, (30, 8, 14), 0.15)] + PETS_TOWN(6, frost=True), crowds=SAD(21, 30), sound="whoosh", sfx=[P("whoosh_air", at=0)])
MELT = props(*[dict(shape="box", pos=[x, 0.04, z], size=[w, 0.06, d], color="#e4f0fa") for x, z, w, d in ((-8, -6, 14, 10), (9, -14, 12, 9), (2, 6, 16, 8))])
S("derretia", C(295), "fire", [], cam([0, 2.6, -6], [-6, 4.6, 6], push=0.3), vfx=[props(*MELT["items"], until=L(299)), STEAM([0, 0.6, -8], 8, 2.5, "#f2f6fb", 0.25, **{"from": L(298)}), STEAM([-6, 0.6, -4], 6, 2, "#f2f6fb", 0.22, **{"from": L(299)})] +
  FLY([[10, 6, -14], [0, 5, -8], [-10, 6, -2]], 0, 60, 1.6), crowds=[crowd([-16, -22, 16, -14], 24, 0, 22, "stunned")], sfx=[P("hiss", 298), P("drip", 300)])
S("brillar", C(301), "fire", [A("sofi", 0, -2, 0, "worried", faces=[(305, "bigHappy")])], med(0, -2, side=-3, push=0.3, h=3.6, ty=3.0),
  vfx=[props(*fox(-1.6, 0, 0.2, 1, **FROSTFOX), until=L(305)), props(*fox(-1.6, 0, 0.2, 1, glow=0.55), **{"from": L(305)}), EMBERS([-1.6, 2.0, 0.2], 20, (2, 2, 2), 0.08, **{"from": L(305)})], sfx=[P("bell_pop", 306)])
S("llamita", C(308), "fire", [A("memo", 0, -2, 0, "worried", faces=[(312, "laugh")])], med(0, -2, side=3, push=0.3, h=3.6, ty=3.0),
  vfx=[props(*dragon(1.8, 0, 0.0, -1, **FROSTDRAGON), until=L(311)), props(*dragon(1.8, 0, 0.0, -1), **{"from": L(311)}), FLAME([0.1, 1.5, 0.0], 0.5, 4, **{"from": L(312), "until": L(312) + 14})], sfx=[P("pop_b", 312), P("fire", 312, gain=-8)])
S("despertaron", C(315), "fire", [], wide(0, -8, side=8, dist=26, h=8, ty=3, push=0.35), vfx=PETS_TOWN(8, 1) + [EMBERS([0, 6, -8], 100, (30, 8, 14), 0.15)], crowds=CHEER(23, 30), sfx=[P("bell_pop", 318), P("pop_c", 319), P("pop_b", 320)])
S("aplaudio", C(322), "fire", [], cam([0, 4, -4], [-4, 6, 14], push=0.35), vfx=PETS_TOWN(6) + [FLY([[-6, 9, -10], [6, 10, -12]], 0, 60, 1.6)[0]], crowds=CHEER(24, 50), sfx=[P("crowd_cheer", at=0, dur="shot", gain=-6)])
S("memo2", C(326), "fire", [A("memo", 0, -2, 0, "deadpan", faces=[(327, "dotSmile")], clips=[("cheerLoop", 327)])], close(0, -2, side=-1.4, push=0.12), vfx=[props(*dragon(-1.6, 4.8, -2.6, 1))], sfx=[P("pop_soft", 327)])
# ================================================================ H. grandfather (328-347)
S("hombro", C(328), "fire", [A("abuelo", -1.2, -2, 30, "dotSmile", clips=[("reachForward", 331)]), A("tono", 1.2, -2.2, -30, "bigHappy", talk=False)], med(0, -2, side=2, dist=11, push=0.3), vfx=[props(*phoenix(1.6, 5.8, -2.6, -1, s=1.0))])
S("dije", C(337), "fire", [A("abuelo", 0, -2, 0, "dotSmile", faces=[(340, "neutralTalk"), (345, "happyArcs")], talk=[337, 348])], close(0, -2, side=1.4, push=0.12), sfx=[P("bell_pop", 347, gain=-6)])
# ================================================================ I. coda (348-381), sunny winter morning
S("invierno", C(348), "morn", [], wide(0, -10, side=-6, dist=30, h=12, ty=8, push=0.35, whip=-8), vfx=FLY([[-14, 11, -16], [0, 12, -22], [14, 11, -16]], 0, 90, 2.0) + [EMBERS([0, 10, -18], 120, (30, 6, 10), 0.2)] + PETS_TOWN(6),
  crowds=SIDES(25, n=18), sound="whoosh", sfx=[P("transition", at=0), P("whoosh_air", 352, gain=-6)])
S("piedra", C(356), "morn", [A("tono", 0, -2, 0, "bigHappy"), A("nino", -2.8, -2.8, 40, "bigHappy", clips=[("wave", 357)]), A("nina", 3, -3, -40, "bigHappy", clips=[("wave", 358)]), A("sofi", -5.6, -4.4, 40, "happyArcs")],
  med(0.5, -3, side=2, dist=13, push=0.3), vfx=[props(*phoenix(0.4, 6.0, -2.4, 1, s=1.0)), props(*fox(-7, 0, -3, 1))], crowds=SIDES(26, "cheer", 12, 0.3), sfx=[P("pop_c", 362)])
S("magica", C(363), "morn", [], wide(0, -6, side=6, dist=22, h=7, ty=4, push=0.35), vfx=PETS_TOWN(8) + FLY([[-8, 8, -10], [8, 9, -6]], 0, 80, 1.6), crowds=SIDES(27, "cheer", 14, 0.3, x0=10, x1=20), sfx=[P("whoosh_air", at=0, gain=-8)])
S("rindiera", C(371), "morn", [A("tono", 0, -2, 0, "dotSmile", faces=[(377, "happyArcs")])], close(0, -2, side=-1.4, push=0.12), vfx=[props(*phoenix(-1.3, 5.9, -2.3, 1, s=0.9)), EMBERS([-1.2, 6.2, -2.2], 40, (1.5, 1.5, 1.5), 0.1)], sound="hit", sfx=[P("bell_pop", 381)])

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

story = {"audio": "audio/mascota.wav", "names": ["Toño", "Sofi", "Memo"], "sfx": [], "endHoldFrames": 32, "cast": json.load(open(os.path.join(HERE, "cast.json"))), "shots": shots}
json.dump(story, open(os.path.join(HERE, "story.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print(f"{len(shots)} shots")
