"""Writes story.json for 'En este pueblo si mientes te crece el sombrero'. One line per shot, cued on the word it starts on.
usage: python projects/sombrero-mentira/make_story.py   (run from the studio folder)"""
import json, os, math

HERE = os.path.dirname(os.path.abspath(__file__))
W = json.load(open(os.path.join(HERE, "words.json"), encoding="utf-8"))["words"]
fr = lambda i: round(W[i]["t"] * 30)
shots = []

# ---------------------------------------------------------------- looks
BLUE_SKY = {"top": "#4f86d8", "horizon": "#b4d2f4", "gradientHeight": 0.5, "haze": "#e2edf9", "hazeHeight": 0.06, "cloudLight": "#ffffff", "cloudDark": "#aebcd8", "cloudCover": 0.36, "cloudScale": 1.3, "cloudSeed": 5}
POST = lambda exp=1.0, gain=(1, 1, 1), sat=1.05, bloom=0.3, thr=0.9, vig=0: {"toneMapping": "none", "exposure": exp, "bloom": {"strength": bloom, "radius": 0.6, "threshold": thr}, "ao": {"radius": 1.2, "intensity": 1.0}, "grade": {"saturation": sat, "contrast": 1.0, "lift": [0, 0, 0], "gain": list(gain), "gamma": 1, "vignette": vig}}
DAY = {"sky": BLUE_SKY, "fog": {"color": "#cfdcf2", "density": 0.0035},
       "lights": {"hemi": {"sky": "#dfe6ff", "ground": "#9a948c", "intensity": 0.95}, "key": {"color": "#fff0d8", "intensity": 3.2, "from": [0.55, 0.62, 0.6], "shadow": True}}, "post": POST()}
SHADE = {**DAY, "lights": {"hemi": {"sky": "#b8c4dc", "ground": "#6a665e", "intensity": 0.8}, "key": {"color": "#c8d0e0", "intensity": 0.9, "from": [0.55, 0.62, 0.6], "shadow": True}}, "post": POST(0.9, (0.96, 0.98, 1.04), 0.85)}
LATE_SKY = {"top": "#5a7ab8", "horizon": "#f0c8a0", "gradientHeight": 0.55, "haze": "#f2d2b4", "hazeHeight": 0.07, "cloudLight": "#ffe8d0", "cloudDark": "#9a8aa0", "cloudCover": 0.45, "cloudScale": 1.2, "cloudSeed": 3}
LATE = {"sky": LATE_SKY, "fog": {"color": "#e8cdb8", "density": 0.004},
        "lights": {"hemi": {"sky": "#e8cdb8", "ground": "#8a6a58", "intensity": 0.9}, "key": {"color": "#ffe2c0", "intensity": 2.6, "from": [0.5, 0.42, 0.7], "shadow": True}}, "post": POST(0.88, (1.03, 0.99, 0.94))}
NIGHT_SKY = {"top": "#0c1430", "horizon": "#2a3a5e", "gradientHeight": 0.5, "haze": "#2a3452", "hazeHeight": 0.05, "cloudLight": "#4a5878", "cloudDark": "#141a2c", "cloudCover": 0.7, "cloudScale": 1.1, "cloudSeed": 9}
NIGHT = {"sky": NIGHT_SKY, "fog": {"color": "#1c2440", "density": 0.006},
         "lights": {"hemi": {"sky": "#8a9ac8", "ground": "#2a2a34", "intensity": 1.15}, "key": {"color": "#c8d4ff", "intensity": 1.9, "from": [0.4, 0.7, 0.55], "shadow": True}}, "post": POST(1.12, (1.0, 0.98, 1.0), 1.0, 0.5, 0.8, 0.12)}
DUSK = {**LATE, "lights": {"hemi": {"sky": "#e0b8a0", "ground": "#6a4a40", "intensity": 0.85}, "key": {"color": "#ffc89a", "intensity": 2.3, "from": [0.6, 0.3, 0.6], "shadow": True}}, "post": POST(0.85, (1.04, 0.97, 0.92), 1.05, 0.4)}
PZ = lambda **k: dict(set="villagePlaza", setParams={"fountain": [-9, -16], "lamps": [[-14, -8], [14, -10], [-14, 18], [14, 18]], **k}, look="DAY_COOL")
SCENES = {
    "day":   {**PZ(), "lookOverrides": DAY, "shadow": {"focus": [0, 0, -8], "extent": 50}},
    "shade": {**PZ(), "lookOverrides": SHADE, "shadow": {"focus": [0, 0, -8], "extent": 50}},
    "late":  {**PZ(), "lookOverrides": LATE, "shadow": {"focus": [0, 0, -8], "extent": 50}},
    "night": {**PZ(lit=0.6), "lookOverrides": NIGHT, "shadow": {"focus": [0, 0, -8], "extent": 50}},
    "dusk":  {**PZ(lit=0.35), "lookOverrides": DUSK, "shadow": {"focus": [0, 0, -8], "extent": 50}},
    "build": {**PZ(), "lookOverrides": DAY, "shadow": {"focus": [0, 0, 14], "extent": 40}},
}
# ---------------------------------------------------------------- actors and faces
NICOS = {"tavo"}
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

# ---------------------------------------------------------------- effects, props and crowds
CUE = [0]
def C(n): CUE[0] = n; return n                 # set the current cue while the S(...) arguments are evaluated
L = lambda w: fr(w) - fr(CUE[0])            # word index -> local frame of the current shot
IMPACT = lambda f=0, a=0.5: [{"f0": f, "f1": f + 10, "ampDeg": [a, a], "mode": "alt", "decay": 0.75}]
RUMBLE = lambda f=0, n=50, a=0.5: [{"f0": f, "f1": f + n, "ampDeg": [0.04, a], "mode": "alt", "bursts": 2}]
def track(target, frm, delta, push=0.0, shake=None):
    t1 = [target[i] + delta[i] for i in range(3)]; p1 = [frm[i] + delta[i] + (t1[i] - frm[i] - delta[i]) * push for i in range(3)]
    c = {"fov": 47, "keys": [{"u": 0, "pos": list(frm), "target": list(target)}, {"u": 1, "pos": p1, "target": t1, "ease": "linear"}]}
    if shake: c["shake"] = shake
    return c
def tilt(x, z, y0, y1, dist=11, side=2, h=None):
    """the camera stays put and tilts up from y0 to y1 (looking at a tall hat)"""
    p = [x + side, h if h is not None else 3.5, z + dist]
    return {"fov": 47, "keys": [{"u": 0, "pos": p, "target": [x, y0, z]}, {"u": 0.85, "pos": [p[0], p[1] + 1.2, p[2] - 1], "target": [x, y1, z], "ease": "easeInOutSine"}, {"u": 1, "pos": [p[0], p[1] + 1.3, p[2] - 1.1], "target": [x, y1, z], "ease": "linear"}]}
def props(*items, **kw): return {"type": "props", "items": [dict(i) for i in items], **kw}
def crowd(area, n, facing=0, seed=1, mood="calm", cheer=0.0, pal="water", **kw): return {"palette": pal, "count": n, "area": list(area), "facing": facing, "cheer": cheer, "seed": seed, "mood": mood, "hats": True, "slim": 0.72, **kw}
def TOWN(seed=1, mood="calm", walk=0.35, n=36):
    w = dict(walk=walk, walkDir=90, bothWays=True)
    return [crowd([-22, -28, 22, -16], n, 0, seed, mood, **w), crowd([-22, -6, -9, 14], n // 2, 60, seed + 3, mood, pal="fire"), crowd([9, -6, 22, 14], n // 2, -60, seed + 5, mood, pal="fire")]
def SIDES(seed=1, mood="calm", n=22, cheer=0.0, z0=-10, z1=6, x0=6, x1=16, fac=50):
    return [crowd([-x1, z0, -x0, z1], n, fac, seed, mood, cheer), crowd([x0, z0, x1, z1], n, -fac, seed + 3, mood, cheer, pal="fire")]
def FACING_HALL(seed=1, mood="calm", n=60, cheer=0.0): return [crowd([-20, -22, 20, -4], n, 180, seed, mood, cheer), crowd([-20, -22, 20, -4], n // 2, 180, seed + 1, mood, cheer, pal="fire")]
WIND = lambda centre=(0, 8, 0), n=260, leaves=70, op=0.4, speed=1.6, box=(70, 18, 50): {"type": "wind", "centre": list(centre), "count": n, "leaves": leaves, "opacity": op, "speed": speed, "box": list(box)}
STEAM = lambda pos, n=14, size=4, color="#f2f6fb", op=0.6, **kw: {"type": "steam", "pos": list(pos), "count": n, "spread": 4, "rise": 4, "size": size, "color": color, "opacity": op, **kw}
HAT_TOP = lambda n: 5.1 + 0.5 * n                # top of an n-block hat on a standing character
HALL_Z, BAL_Y = -33.6, 8.45                     # the mayor's balcony
BREAD = lambda x, y, z: [dict(shape="cyl", pos=[x, y, z], size=[0.35, 1.5, 0.35], color="#c88a4a", rotZ=90), dict(shape="cyl", pos=[x, y + 0.12, z], size=[0.28, 1.3, 0.28], color="#e0a868", rotZ=90)]
NEST = lambda x, y, z: [dict(shape="cyl", pos=[x, y + 0.2, z], size=[0.55, 0.4, 0.45], color="#6a4a2a"), dict(shape="cyl", pos=[x, y + 0.42, z], size=[0.42, 0.06], color="#3a2a1a")]
def BIRD(x, y, z, d=1, col="#5a7ab0", bob=None):
    it = [dict(shape="box", pos=[x, y + 0.2, z], size=[0.5, 0.32, 0.32], color=col), dict(shape="box", pos=[x + 0.3 * d, y + 0.42, z], size=[0.24, 0.24, 0.22], color=col),
          dict(shape="box", pos=[x + 0.46 * d, y + 0.4, z], size=[0.1, 0.06, 0.06], color="#e0a030"), dict(shape="box", pos=[x + 0.36 * d, y + 0.48, z + 0.115], size=[0.05, 0.05, 0.01], color="#111111"),
          dict(shape="box", pos=[x + 0.36 * d, y + 0.48, z - 0.115], size=[0.05, 0.05, 0.01], color="#111111")]
    return props(*it, **({"keys": bob} if bob else {}))
BOB = lambda f0, n=4, p=6: [{"f": f0 + k * p, "pos": [0, 0.14 if k % 2 else 0, 0], "rot": [0, 0, 8 if k % 2 else 0]} for k in range(n * 2 + 1)]
BALL = lambda x, y, z: dict(shape="cyl", pos=[x, y, z], size=[0.4, 0.8, 0.4], color="#e8e4dc")
GLASS = lambda x, y, z: dict(shape="box", pos=[x, y, z], size=[1.8, 2.8, 0.08], color="#a8d0e8", glow=0.15)
DOOR = lambda x, z: [dict(shape="box", pos=[x, 3.0, z - 1.7], size=[0.6, 6.0, 0.6], color="#8a6a4a"), dict(shape="box", pos=[x, 3.0, z + 1.7], size=[0.6, 6.0, 0.6], color="#8a6a4a"),
                     dict(shape="box", pos=[x, 6.3, z], size=[0.7, 0.6, 4.0], color="#6a4a30"), dict(shape="box", pos=[x + 0.4, 3.0, z], size=[0.1, 6.0, 2.8], color="#2a1a12")]
BILL = lambda x, y, z, r=0: dict(shape="box", pos=[x, y, z], size=[0.8, 0.04, 0.4], color="#5aa85a", rotY=r)
CREEK = [dict(shape="box", pos=[0, 0.04, 16], size=[80, 0.08, 6], color="#3a8ab8", glow=0.1), dict(shape="box", pos=[0, 0.02, 12.6], size=[80, 0.05, 0.8], color="#8a7a6a"), dict(shape="box", pos=[0, 0.02, 19.4], size=[80, 0.05, 0.8], color="#8a7a6a")]
PLANKS = lambda n: [dict(shape="box", pos=[-1.8 + 0.6 * k, 0.5, 16], size=[0.5, 0.2, 7.6], color="#9a7048") for k in range(n)] + [dict(shape="box", pos=[0, 0.3, 12.4 + 7.2 * s], size=[4.6, 0.6, 0.8], color="#8a8078") for s in (0, 1)]
STONE = lambda x, y, z: dict(shape="box", pos=[x, y, z], size=[1.2, 0.9, 1.0], color="#8a8a90")
SHARDS = lambda x, y, z, f0: [props(dict(shape="box", pos=[x + dx, y + dy, z + 0.2], size=[0.35, 0.5, 0.04], color="#a8d0e8", glow=0.2, rotZ=dx * 40),
                                     keys=[{"f": f0, "pos": [0, 0, 0], "rot": [0, 0, dx * 40]}, {"f": f0 + 22, "pos": [dx * 2, -y + 0.1, 2.5 + dy], "rot": [90, 30, dx * 200], "ease": "in"}], **{"from": f0})
                              for dx, dy in ((-0.6, 0.6), (0.5, 0.8), (-0.3, -0.5), (0.6, -0.3), (0.0, 0.1))]
P = lambda t, w=None, at=None, **k: {"type": t, **({"word": w} if w is not None else {}), **({"at": at} if at is not None else {}), **k}

MANUAL = {}
def S(id, cue, scene, actors, camera, vfx=(), crowds=(), sound=None, sfx=(), **over):
    CUE[0] = cue
    for a in actors:
        if a.get("talk") is None and a["character"] in NICOS: a["talk"] = True
        if a.get("talk") is False: del a["talk"]
    s = {"id": f"{len(shots) + 1:02d}_{id}", "cue": cue, **json.loads(json.dumps(SCENES[scene])), "actors": actors, "camera": camera}
    if vfx: s["vfx"] = list(vfx)
    if crowds: s["crowds"] = list(crowds)
    if sound: s["sound"] = sound
    sx = list(sfx)
    if scene == "night": sx.append({"type": "wind", "at": 0, "dur": "shot", "gain": -3})
    if sx: s["sfx"] = sx
    for k, v in over.items():
        if isinstance(v, dict) and isinstance(s.get(k), dict): s[k] = {**s[k], **v}
        else: s[k] = v
    shots.append(s)
# ================================================================ A. the rule (0-21), day
HB = lambda *k: [{"f": f, "n": n} for f, n in k]     # hat blocks over local frames
S("pueblo", C(0), "day", [], wide(0, -10, side=10, dist=40, h=14, ty=7, whip=-10, push=0.3), crowds=TOWN(1), vfx=[BIRD(-17, 11.2, -22, 1, bob=BOB(10)), BIRD(16.4, 11.2, -22, -1)], sound="whoosh", sfx=[P("whoosh_air", at=0)])
S("mientes", C(3), "day", [A("vecino", 0, -2, 0, "smug", faces=[(5, "dotSmile")], talk=[3, 5])], med(0, -2, push=0.22), crowds=SIDES(2), sfx=[P("pop_soft_in", 4)])
S("crece", C(6), "day", [A("vecino", 0, -2, 0, "smug", faces=[(7, "hollowShock")], hatBlocks=HB((0, 3), (L(7), 4)))], cam([0, 6.4, -2], [1.3, 5.2, 8], push=0.06), crowds=SIDES(3), sfx=[P("pop_b", 7), P("bell_pop", 8, gain=-4)])
S("bloque", C(9), "day", [A("vecina", 0, -2, 0, "neutralTalk", faces=[(11, "nervous")], talk=[9, 13], hatBlocks=HB((0, 2), (L(13), 3)))], med(0, -2, side=-3, push=0.22, whip=8), crowds=SIDES(4), sound="whoosh", sfx=[P("pop_c", 13)])
S("baja", C(14), "day", [A("vecina", 0, -2, 0, "worried", faces=[(18, "eyesClosedTalk"), (20, "happyArcs")], talk=[17, 21], hatBlocks=HB((0, 3), (L(19), 2)))], close(0, -2, side=1.4, push=0.06), crowds=SIDES(5), sfx=[P("pop_soft", 19, gain=-2)])
# ================================================================ B. the baker (22-45)
S("veras", C(22), "day", [A("panadero", 12, -4, -30, "smug", clips=[("presentPlate", -990)])], wide(12, -4, side=-8, dist=22, h=7, ty=5, push=0.25),
  vfx=[props(*BREAD(11.3, 3.6, -3.0))], crowds=[crowd([15, -16, 23, -9], 14, -40, 6, "deadpan"), crowd([4, -18, 10, -11], 10, 30, 7, "deadpan", pal="fire")], sfx=[P("whoosh_quick", at=0)])
S("miente", C(28), "day", [A("panadero", 12, -4, -10, "dotSmile", faces=[(30, "smug")], clips=[("presentPlate", -990)])], close(12, -4, side=-1.3, push=0.06), vfx=[props(*BREAD(11.6, 3.6, -3.1))], sfx=[P("pop_c", 30)])
S("pande", C(31), "day", [A("panadero", 12, -4, 0, "bigHappy", faces=[(34, "laugh")], clips=[("castUpBoth", 33)], talk=[33, 37], hatBlocks=HB((0, 6), (L(36), 7)))], med(12, -4, side=3, dist=13, h=5, ty=5.5, push=0.2),
  crowds=SIDES(8, "deadpan", 16, x0=16, x1=24), sfx=[P("pop_b", 36), P("horn", 34, gain=-12)])
S("puerta", C(37), "day", [A("panadero", 18, -12, 90, "bigHappy", faces=[(42, "hollowShock")], clips=[("walk", -900)], path=[{"u": 0, "pos": [15, -12]}, {"u": 0.6, "pos": [20.6, -12]}, {"u": 1, "pos": [20.6, -12]}])],
  cam([20, 6, -12], [12, 5, -3], push=0.15, shake=IMPACT(L(42), 0.5)), vfx=[props(*DOOR(22, -12))], sfx=[P("anvil", 42, gain=-6), P("pop_soft", 44)])
# ================================================================ C. Tavo (46-60)
S("tavo", C(46), "day", [A("tavo", 0, -2, 10, "bigHappy", clips=[("wave", 46)])], med(0, -2, side=-3, push=0.25, whip=8), crowds=SIDES(9), sound="whoosh", sfx=[P("pop_soft_in", 48)])
S("pequeno", C(49), "day", [A("tavo", 0, -2, 0, "smug", faces=[(52, "dotSmile")])], cam([0, 5.4, -2], [1.3, 5.0, 8], push=0.06), crowds=SIDES(10, n=16), sfx=[P("pop_c", 53, gain=-4)])
S("todos", C(53), "day", [A("tavo", 0, 0, 0, "dotSmile"), A("vecino", -2.6, -1.5, 20, "deadpan"), A("panadero", 2.8, -1.8, -20, "smug"), A("alcalde", 6.2, -4, -25, "smug")], wide(1.5, -2, side=3, dist=16, h=6, ty=6, push=0.2), crowds=SIDES(11, n=14), sfx=[P("pop_soft", 55)])
S("nunca", C(56), "day", [A("tavo", -1.2, -2, 15, "dotSmile", faces=[(60, "happyArcs")]), A("mila", 1.6, -2.2, -20, "bigHappy", faces=[(59, "laugh")])], med(0, -2, side=2, dist=11.5, push=0.2), crowds=SIDES(12), sfx=[P("bell_pop", 60, gain=-4)])
# ================================================================ D. the mayor (61-85)
S("alcalde", C(61), "day", [A("alcalde", 0, -4, 0, "smug")], tilt(0, -4, 3, HAT_TOP(10) - 1.5, dist=13, side=2), crowds=SIDES(13, "deadpan", n=16), sound="whoosh", sfx=[P("riser", at=L(67), lead=1.84, gain=-8)])
S("nido", C(68), "day", [A("alcalde", 0, -4, 0, "smug")], cam([0, HAT_TOP(10) + 0.4, -4], [1.5, HAT_TOP(10) + 1.6, 3], push=0.08),
  vfx=[props(*NEST(0.1, HAT_TOP(10), -4.1)), BIRD(-0.2, HAT_TOP(10) + 0.4, -4, 1, bob=BOB(L(73), 4, 5)), BIRD(0.5, HAT_TOP(10) + 0.4, -3.9, -1, "#c8a03a", bob=BOB(L(73) + 3, 4, 5))], sfx=[P("pop_soft", 73), P("pop_c", 75)])
S("pensar", C(77), "day", [A("alcalde", 0, -4, 0, "smug", faces=[(82, "eyesClosedTalk")], talk=[77, 86], clips=[("presentPlate", 80)])], close(0, -4, side=1.3, push=0.06), crowds=SIDES(14, "deadpan", n=14), sfx=[P("pop_soft", 84)])
# ================================================================ E. the father (86-101)
S("papa", C(86), "day", [A("papa", -0.6, -2, 20, "neutralTalk", talk=[89, 98]), A("tavo", 1.6, -1.6, -40, "blank", talk=False)], med(0.2, -2, side=2.5, push=0.2, whip=-7), vfx=[WIND((0, 6, -4), 90, 24, 0.25, 0.9)], crowds=SIDES(15, n=14), sound="whoosh")
S("viento", C(90), "day", [A("papa", -0.6, -2, 10, "eyesClosedTalk", faces=[(94, "neutralTalk")], talk=[90, 98], clips=[("shrugOut", 94)])], close(-0.6, -2, side=1.3, push=0.06), vfx=[WIND((0, 6, -4), 90, 30, 0.25, 1.0)], sfx=[P("whoosh_air", 96, gain=-6)])
S("entendia", C(98), "day", [A("tavo", 0, -2, 0, "blank", faces=[(100, "worried")])], close(0, -2, side=-1.3, push=0.06), crowds=SIDES(16, n=12), sfx=[P("pop_soft", 100, gain=-4)])
# ================================================================ F. the bridge lie (102-131)
MAYOR_BAL = lambda face="smug", faces=(), clips=(), n=10, hb=None, **kw: A("alcalde", 0, HALL_Z, 0, face, faces=faces, clips=clips, lift=[{"f": 0, "y": BAL_Y}], **({"hatBlocks": hb} if hb else {}), **kw)
S("martes", C(102), "day", [MAYOR_BAL(clips=[("wave", 104)])], wide(0, -24, side=6, dist=40, h=9, ty=10, whip=8, push=0.3), crowds=FACING_HALL(17, n=70), sound="whoosh", sfx=[P("transition", at=0), P("crowd_cheer", at=6, dur=1.5, gain=-10)])
S("puente", C(110), "day", [MAYOR_BAL("bigHappy", faces=[(114, "smug")], clips=[("castUpBoth", 111)], talk=[110, 117])], cam([0, BAL_Y + 5.2, HALL_Z], [1.6, BAL_Y + 4.8, HALL_Z + 9], push=0.06), sfx=[P("pop_b", 116)])
S("crecio", C(117), "day", [MAYOR_BAL("smug", faces=[(120, "hollowShock")], hb=HB((0, 10), (L(119), 11), (L(119) + 7, 12), (L(119) + 14, 13)))], cam([0, BAL_Y + 7.5, HALL_Z], [3, BAL_Y + 5.4, HALL_Z + 16], push=0.15),
  sfx=[P("pop_b", 119), P("pop_c", 119, at=None), P("bell_pop", 121)])
S("sol", C(122), "shade", [MAYOR_BAL("smug", hb=HB((0, 13)))], cam([0, BAL_Y + 9, HALL_Z], [-4, 2.6, 4], push=0.12), crowds=[crowd([-16, -26, 16, -10], 60, 180, 18, "worried")],
  vfx=[props(dict(shape="box", pos=[0, 0.03, -8], size=[3, 0.02, 26], color="#3a3a44"))], sound="hit", sfx=[P("riser_fear", at=L(128), lead=2.5, gain=-10)])
S("nadie", C(129), "shade", [A("tavo", -1.2, -2, 160, "worried", talk=False), A("papa", 1.4, -2.2, 190, "deadpan")], cam([0, 4.5, -2], [2.5, 4.8, -11], push=0.2), crowds=[crowd([-14, 1, 14, 10], 40, 180, 19, "worried")])
# ================================================================ G. the ball (132-216), afternoon
BALLK = lambda f0, f1: [{"f": f0, "pos": [0, 0, 0]}, {"f": f1, "pos": [-6.5 - 0.0, 10.0, HALL_Z - 0.4 - 2], "ease": "linear"}]
S("tarde", C(132), "late", [A("mila", 0, -2, 0, "bigHappy", clips=[("castUpBoth", 136)]), A("tavo", -2.6, -1.4, 30, "happyArcs")], med(-0.8, -2, side=3, push=0.25, whip=-8),
  vfx=[props(BALL(0.9, 0.4, -1.2))], crowds=SIDES(20, n=14), sound="whoosh", sfx=[P("transition", at=0)])
S("pateo", C(138), "late", [A("mila", 0, -2, 180, "angryFrown", clips=[("reachForward", 138)])], cam([0, 2.8, -4], [6, 3.4, -11], push=0.12),
  vfx=[props(BALL(0, 0.4, -3.2), keys=[{"f": 0, "pos": [0, 0, 0]}, {"f": L(139), "pos": [0, 0, 0]}, {"f": L(141) + 6, "pos": [-6.5, 9.6, HALL_Z + 3.4], "ease": "linear"}])], sfx=[P("click", 139), P("whoosh_quick", 139)])
S("ventana", C(141), "late", [], cam([-6.5, 10.6, -33.9], [-3, 8, -19], push=0.1, shake=IMPACT(L(142) + 2, 0.5)), vfx=[props(GLASS(-6.5, 10.6, -33.82), **{"until": L(142) + 2}),
  props(BALL(0, 0, 0), keys=[{"f": 0, "pos": [-3.2, 7.6, -24]}, {"f": L(142) + 2, "pos": [-6.5, 10.4, -33.6], "ease": "linear"}, {"f": L(142) + 20, "pos": [-5.5, 0.4, -29], "ease": "in"}])] + SHARDS(-6.5, 10.6, -33.82, L(142) + 2),
  sound="hit", sfx=[P("anvil", 142, gain=-2), P("pop", 142)])
S("furioso", C(147), "late", [A("alcalde", 0, -32, 0, "angryFrown", faces=[(149, "angryTalk")], clips=[("walk", -900)], path=[{"u": 0, "pos": [0, -33]}, {"u": 1, "pos": [0, -27]}])], cam([0, 6, -29], [4, 5, -14], push=0.2), sound="whoosh", sfx=[P("anvil", 148, gain=-8)])
S("quien", C(150), "late", [A("alcalde", 0, -26, 0, "angryTalk", talk=[150, 152], clips=[("castForward", 150)])], close(0, -26, side=-1.3, push=0.06, shake=IMPACT(2, 0.4)), sfx=[P("pop_b", 150)])
S("temblaba", C(152), "late", [A("mila", 0, -2, 180, "nervous", faces=[(153, "worried")])], cam([0, 4.7, -2], [-1.3, 4.8, -10], push=0.06), crowds=[crowd([-14, 2, 14, 10], 30, 180, 21, "worried")])
S("dije", C(154), "late", [A("tavo", 0, -2, 180, "nervous", faces=[(157, "deadpan")], clips=[("castForward", 157)])], cam([0, 4.7, -2], [1.3, 4.8, -10], push=0.06), sfx=[P("pop_soft", 157)])
S("crecio2", C(159), "late", [A("tavo", 0, -2, 180, "deadpan", faces=[(161, "hollowShock")], hatBlocks=HB((0, 1), (L(160) + 3, 2)))], cam([0, 5.6, -2], [1.4, 5.2, -9], push=0.06), sound="hit", sfx=[P("pop_b", 160, at=None), P("bell_pop", 161)])
S("vida", C(162), "late", [A("tavo", 0, -2, 180, "hollowShock", faces=[(165, "worried")], look=[0, -0.05], hatBlocks=HB((0, 2)))], cam([0, 5, -2], [-2.5, 4.2, -12], push=0.2), crowds=[crowd([-14, 2, 14, 10], 30, 180, 22, "stunned")])
S("callado", C(168), "late", [A("tavo", 0, -2, 180, "worried", hatBlocks=HB((0, 2))), A("mila", 2, -2.4, 200, "worried")], cam([0, 4, -2], [6, 10, -26], push=0.25), crowds=[crowd([-16, 0, 16, 12], 60, 180, 23, "stunned"), crowd([-16, -6, -6, 0], 14, 160, 24, "stunned", pal="fire"), crowd([6, -6, 16, 0], 14, 200, 25, "stunned", pal="fire")], sfx=[P("clock_tick", at=6, gain=-6)])
S("sonrio", C(174), "late", [A("alcalde", 0, -10, 0, "smug", faces=[(176, "dotSmile")], talk=[177, 180])], close(0, -10, side=1.3, push=0.06), sfx=[P("pop_soft_in", 176)])
S("perfecto", C(180), "late", [A("alcalde", 0, -10, 0, "smug", clips=[("castForward", 181)], talk=[180, 185]), A("tavo", 0, -3, 180, "worried", hatBlocks=HB((0, 2)))], cam([0, 4.5, -10], [1.6, 5.4, -0.5], push=0.15), sfx=[P("pop_c", 183)])
S("frente", C(185), "late", [A("mila", 2, -1, 190, "angryFrown", clips=[("walk", -900)], path=[{"u": 0, "pos": [2.6, 0]}, {"u": 0.7, "pos": [1, -4]}, {"u": 1, "pos": [1, -4]}]), A("tavo", -1.4, -3, 180, "worried", hatBlocks=HB((0, 2)))],
  cam([0.5, 4.2, -3], [-3, 4.6, -13], push=0.15), sfx=[P("whoosh_quick", 187)])
S("fuiyo", C(192), "late", [A("mila", 1, -4, 180, "angryTalk", faces=[(194, "worried")], talk=[192, 199])], cam([1, 4.7, -4], [0, 4.8, -12], push=0.06), sfx=[P("pop_soft", 193)])
S("bajo", C(199), "late", [A("tavo", 0, -2, 180, "worried", faces=[(203, "happyArcs")], hatBlocks=HB((0, 2), (L(202), 1)))], cam([0, 5.4, -2], [-1.3, 5.0, -9], push=0.06), sfx=[P("pop_soft", 202), P("bell_pop", 204, gain=-6)])
S("miraron", C(205), "late", [A("alcalde", 0, -10, 0, "smug", faces=[(209, "nervous")])], cam([0, 6, -10], [4, 9, 14], push=0.2), crowds=[crowd([-12, -4, 12, 6], 40, 180, 25, "angry"), crowd([-14, -22, -4, -12], 14, 90, 26, "angry", pal="fire"), crowd([4, -22, 14, -12], 14, -90, 27, "angry", pal="fire")])
S("sombrero", C(212), "late", [A("alcalde", 0, -10, 0, "nervous", faces=[(215, "hollowShock")], look=[0, -0.05])], tilt(0, -10, 4.6, HAT_TOP(13) - 1.5, dist=9, side=1.5), sfx=[P("riser_fear", at=L(217), lead=2.5, gain=-6)])
# ================================================================ H. the wind (217-276), night
S("noche", C(217), "night", [], wide(0, -12, side=-8, dist=36, h=12, ty=7, push=0.3), vfx=[WIND((0, 8, -8))], crowds=[crowd([-20, -24, 20, 8], 30, 90, 28, "worried", walk=0.6, walkDir=90, run=True, bothWays=False)], sound="whoosh", sfx=[P("whoosh_air", at=0), P("whoosh_air", at=24, gain=-4)])
S("razon", C(222), "night", [A("papa", 0, -2, 0, "worried", faces=[(223, "deadpan")])], close(0, -2, side=-1.3, push=0.06), vfx=[WIND((0, 6, 0), 140, 30)], sfx=[P("whoosh_air", at=0, gain=-6)])
S("arboles", C(225), "night", [], cam([17, 8, -22], [8, 5, -8], push=0.15, shake=RUMBLE(0, 60, 0.35)), vfx=[WIND((10, 8, -18), 300, 120, 0.5, 2.2)], sfx=[P("whoosh_air", at=0), P("whoosh_air", 231)])
S("pequenos", C(234), "night", [A("tavo", -1.2, -2, 15, "worried", faces=[(240, "dotSmile")]), A("mila", 1.4, -2.2, -15, "worried", faces=[(241, "dotSmile")]), A("vecino", 4.2, -4, -25, "nervous"), A("vecina", -4.4, -4.2, 25, "nervous")],
  med(0, -3, side=2, dist=13, push=0.2), vfx=[WIND((0, 6, -2), 200, 60, 0.4)], crowds=SIDES(29, "worried", 14))
S("vela", C(243), "night", [A("alcalde", 0, -10, 70, "nervous", faces=[(247, "hollowShock")], hatBlocks=HB((0, 13)))], cam([0, 6.5, -10], [-6, 5, 2], push=0.15, shake=RUMBLE(L(247), 40, 0.4)), vfx=[WIND((0, 8, -10), 260, 60, 0.45, 2.0)],
  sfx=[P("whoosh_air", 247)])
S("suelo", C(251), "night", [A("alcalde", 0, -10, 70, "scream", clips=[("armsUp", 251)], hatBlocks=HB((0, 13)), lift=[{"f": 0, "y": 0}, {"f": L(252), "y": 0}, {"f": L(254) + 8, "y": 5.5}], talk=False)],
  cam([0, 6.5, -10], [-5, 4.5, 4], push=0.1), vfx=[WIND((0, 6, -10), 260, 60, 0.45, 2.0)], sfx=[P("whoosh_air", 252), P("riser", at=L(255), lead=1.84, gain=-6)])
FLY = [{"u": 0, "pos": [-12, -14]}, {"u": 1, "pos": [24, -30]}]
S("tejados", C(255), "night", [A("alcalde", 0, -14, 70, "scream", clips=[("armsUp", -990)], hatBlocks=HB((0, 13)), path=FLY, lift=[{"f": 0, "y": 12}, {"f": L(263), "y": 20, "ease": "linear"}])],
  cam([4, 16, -24], [-6, 6, 26], push=0.12), vfx=[WIND((0, 14, -16), 300, 90, 0.45, 2.0)], crowds=[crowd([-16, -14, 16, 4], 50, 180, 30, "panic")], sound="whoosh", sfx=[P("crowd_panic", at=0, dur="shot", gain=-10)])
S("bajaramos", C(264), "night", [A("alcalde", 0, -14, 20, "scream", clips=[("armsUp", -990)], hatBlocks=HB((0, 13)), lift=[{"f": 0, "y": 16}, {"f": 60, "y": 16.8}], talk=[264, 268])],
  cam([0, 20.5, -14], [2, 21.5, -5.5], push=0.06), vfx=[WIND((0, 20, -14), 200, 40, 0.4, 2.0)])
S("nadiecomo", C(268), "night", [], cam([0, 14, -16], [2, 3, 12], push=0.15), crowds=[crowd([-14, -10, 14, 0], 50, 180, 31, "worried")], vfx=[WIND((0, 8, -4), 200, 40, 0.35)])
S("yosi", C(272), "night", [A("tavo", 0, -2, 180, "angryFrown", faces=[(274, "angryTalk")], clips=[("castUpBoth", 275)])], cam([0, 4.9, -2], [1.2, 4.4, -10], push=0.06), vfx=[WIND((0, 6, -4), 140, 30, 0.35)], sound="hit", sfx=[P("pop_b", 276)])
# ================================================================ I. the confessions (277-310)
AIR = lambda f0, y0, y1: [{"f": 0, "y": y0}, {"f": f0, "y": y0}, {"f": f0 + 14, "y": y1}]
S("noexiste", C(277), "night", [A("alcalde", 0, -14, 10, "scream", faces=[(281, "nervous")], clips=[("armsUp", -990)], hatBlocks=HB((0, 13), (L(283), 12)), lift=AIR(L(283), 16, 14.5), talk=[277, 281])],
  cam([0, 20, -14], [1.5, 20.5, -5], push=0.06), vfx=[WIND((0, 18, -14), 160, 30, 0.35, 1.6)], sfx=[P("pop_soft", 283), P("whoosh_quick", 283)])
S("unbloque", C(281), "night", [A("alcalde", 0, -14, 10, "nervous", clips=[("armsUp", -990)], hatBlocks=HB((0, 13), (L(283), 12)), lift=AIR(L(283), 15, 13))], cam([0, 15, -14], [5, 6, 8], push=0.12),
  crowds=[crowd([-14, -10, 14, 2], 40, 180, 32, "stunned")], vfx=[WIND((0, 12, -10), 180, 40, 0.35)], sfx=[P("pop_b", 283)])
S("dinero", C(286), "night", [A("alcalde", 0, -14, 10, "scream", faces=[(290, "nervous")], clips=[("armsUp", -990)], hatBlocks=HB((0, 12), (L(293), 11)), lift=AIR(L(293), 13, 11), talk=[286, 293])],
  cam([0, 17, -14], [1.5, 17.5, -5], push=0.06),
  vfx=[props(*[BILL(dx, 0, dz, dx * 50) for dx, dz in ((-0.8, -13.6), (0.6, -14.3), (0.1, -13.2), (-0.4, -14.6), (0.9, -13.4))], keys=[{"f": 0, "pos": [0, HAT_TOP(12) + 13, 0]}, {"f": L(290), "pos": [0, HAT_TOP(12) + 13, 0]}, {"f": L(293) + 10, "pos": [1.5, 6, 2], "rot": [40, 200, 20], "ease": "in"}], **{"from": L(290)})],
  sfx=[P("money", 290)])
S("otro", C(293), "night", [A("alcalde", 0, -14, 10, "nervous", clips=[("armsUp", -990)], hatBlocks=HB((0, 12), (L(293) + 2, 11)), lift=[{"f": 0, "y": 12}, {"f": 20, "y": 10.5}])], cam([0, 12, -14], [4, 4, 6], push=0.12),
  crowds=[crowd([-14, -10, 14, 2], 40, 180, 33, "stunned")], sfx=[P("pop_c", 294)])
S("ustedes", C(295), "night", [A("alcalde", 0, -14, 10, "scream", faces=[(298, "nervous")], clips=[("armsUp", -990)], hatBlocks=HB((0, 11)), lift=[{"f": 0, "y": 10.5}, {"f": 60, "y": 10}], talk=[295, 300])],
  cam([0, 15, -14], [1.4, 15.2, -5.5], push=0.06), sfx=[P("pop_soft", 299)])
S("cayo", C(300), "night", [A("alcalde", -6.2, -14.5, 0, "hollowShock", faces=[(305, "eyesClosedTalk")], hatBlocks=[{"f": 0, "n": 11}] + [{"f": L(300) + 4 * k, "n": 10 - k} for k in range(9)], lift=[{"f": 0, "y": 10}, {"f": L(307), "y": 2.5}], talk=False)],
  cam([-6.2, 6, -14.5], [-1, 4.5, 2], push=0.1), crowds=[crowd([2, -26, 12, -18], 20, -60, 34, "stunned")], sfx=[P("pop_soft", 301), P("pop_b", 302), P("pop_c", 303)])
S("fuente", C(307), "night", [A("alcalde", -6.2, -14.5, 0, "hollowShock", hatBlocks=HB((0, 2)), lift=[{"f": 0, "y": 3}, {"f": L(310), "y": -0.3}])], cam([-6.2, 3.2, -14.5], [-1.5, 5.2, -4], push=0.1, shake=IMPACT(L(310), 0.6)),
  vfx=[STEAM([-6.2, 1.8, -14.5], 14, 2.2, "#b8c8e0", 0.32, **{"from": L(310)})], sound="hit", sfx=[P("splash", 310), P("crowd_cheer", 310, dur=1.4, gain=-10)])
# ================================================================ J. after (311-344), the next morning
S("empapado", C(311), "day", [A("alcaldeTaza", -9, -10.4, 0, "deadpan", faces=[(313, "worried")])], med(-9, -10.4, side=3, dist=12, push=0.2, whip=-8), vfx=[STEAM([-9, 3, -10.4], 6, 2, "#ffffff", 0.3)], crowds=[crowd([-22, -28, 2, -22], 22, 0, 35, "cheer")], sound="whoosh", sfx=[P("drip", 312), P("drip", 313, gain=-4)])
S("taza", C(313), "day", [A("alcaldeTaza", -9, -10.4, 0, "worried", look=[0, -0.05])], cam([-9, 5.4, -10.4], [-7.8, 5.6, -3.8], push=0.06), sfx=[P("pop_soft", 319), P("bell_pop", 320, gain=-4)])
S("mio", C(321), "day", [A("tavo", -10.3, -10, 20, "smug", faces=[(326, "laugh")]), A("alcaldeTaza", -7.7, -10.4, -20, "worried")], med(-9, -10, side=2, dist=10.5, push=0.2), crowds=SIDES(36, "cheer", 14), sfx=[P("pop_c", 326)])
S("construimos", C(331), "build", [A("tavo", -3, 12, 160, "bigHappy", clips=[("presentPlate", -990)]), A("mila", 3, 11.5, 200, "bigHappy", clips=[("presentPlate", -990)]), A("papa", 6, 13, 220, "happyArcs")],
  cam([0, 2, 16], [4, 9, -6], push=0.15), vfx=[props(*CREEK), props(*PLANKS(4)), props(*PLANKS(8)[4:8], **{"from": L(335)})] + [props(dict(shape="box", pos=[-3 + 0.4, 3.0, 12.6], size=[0.5, 0.2, 2.4], color="#9a7048"))],
  crowds=[crowd([-20, 4, -6, 12], 20, 150, 37, "cheer", 0.4), crowd([6, 4, 20, 12], 20, 210, 38, "cheer", 0.4, pal="fire")], sound="whoosh", sfx=[P("transition", at=0), P("anvil", 335, gain=-12), P("anvil", 336, gain=-14)])
S("piedras", C(338), "build", [A("alcaldeTaza", -6, 11, 90, "grittedAngry", clips=[("walk", -900), ("presentPlate", -990)], path=[{"u": 0, "pos": [-8, 11]}, {"u": 1, "pos": [-2, 11]}])],
  cam([-5, 3.5, 11], [-3, 4.5, 2], push=0.1), vfx=[props(*CREEK), props(*PLANKS(8)), props(STONE(0, 3.6, 0), keys=[{"f": 0, "pos": [-7.4, 0, 11]}, {"f": L(345), "pos": [-1.4, 0, 11], "ease": "linear"}])],
  crowds=[crowd([-14, 21, 8, 27], 20, 180, 39, "cheer", 0.6)], sfx=[P("crowd_cheer", 342, dur=1.5, gain=-10)])
# ================================================================ K. coda (345-384), dusk
S("ahora", C(345), "dusk", [A("vecino", 0, -4, 0, "nervous", hatBlocks=HB((0, 8)), clips=[("walk", -900)], path=[{"u": 0, "pos": [-6, -8]}, {"u": 1, "pos": [0, -2]}])], cam([0, 6, -4], [4, 5, 12], push=0.15, whip=-8),
  crowds=SIDES(40, "calm", 18), sound="whoosh", sfx=[P("transition", at=0), P("pop_soft", 354)])
S("serie", C(356), "dusk", [], wide(0, -6, side=-6, dist=20, h=7, ty=4.5, push=0.22), crowds=[crowd([-14, -14, 14, -2], 50, 0, 41, "deadpan"), crowd([-14, -14, 14, -2], 24, 0, 42, "deadpan", pal="fire")])
S("escondiendo", C(359), "dusk", [A("tavo", -1.6, -2, 30, "neutralTalk", faces=[(361, "smug")]), A("mila", -3.6, -2.6, 35, "dotSmile"), A("vecino", 1.6, -2.4, -40, "nervous", faces=[(362, "worried")], hatBlocks=HB((0, 8)))],
  med(0, -2.2, side=2, dist=12.5, push=0.2), sfx=[P("pop_c", 362)])
S("casi", C(364), "dusk", [A("tavo", 0, -2, 0, "smug", faces=[(366, "dotSmile")])], close(0, -2, side=-1.3, push=0.06), sfx=[P("pop_soft", 366)])
S("jurando", C(367), "dusk", [A("panadero", 0, -4, 0, "bigHappy", faces=[(372, "laugh")], clips=[("castUpBoth", 369)], hatBlocks=HB((0, 26)), talk=[369, 377])], cam([0, 6, -4], [2, 5, 9], push=0.15), vfx=[props(*BREAD(-0.9, 6.6, -3.4), *BREAD(0.9, 6.6, -3.4), **{"from": L(369)})],
  crowds=SIDES(43, "deadpan", 16), sound="whoosh", sfx=[P("pop_b", 374)])
S("nubes", C(377), "dusk", [A("panadero", 0, -4, 0, "laugh", clips=[("castUpBoth", -990)], hatBlocks=HB((0, 26), (L(381), 34)))], tilt(0, -4, 6, HAT_TOP(34) - 1, dist=16, side=3, h=2),
  vfx=[{"type": "cloud", "pos": [0.5, HAT_TOP(34) - 1.2, -4.4], "size": 9, "dark": 0.1, "rain": 0}, {"type": "cloud", "pos": [-7, HAT_TOP(34) + 1.5, -8], "size": 7, "dark": 0.05, "rain": 0}, BIRD(1.6, HAT_TOP(34) - 0.4, -4.2, -1, bob=BOB(10, 6, 6))],
  sound="hit", sfx=[P("pop_c", 381), P("bell_pop", 383)])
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

story = {"audio": "audio/sombrero-mentira.wav", "names": ["Tavo", "Mila"], "sfx": [], "endHoldFrames": 32, "cast": json.load(open(os.path.join(HERE, "cast.json"))), "shots": shots}
json.dump(story, open(os.path.join(HERE, "story.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print(f"{len(shots)} shots")
