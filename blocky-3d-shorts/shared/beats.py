"""Shared spec + timing for blocky-3d-shorts. Pure Python, no dependencies.

Imported by blender/build_scene.py (inside Blender) and by tools/*.py (system Python),
so the picture, the overlays and the sound effects always agree on every beat.

A video is a list of tiers. Each tier runs one ROUTINE (a fixed, measured sequence of beats)
on one armor kind with one gun. Times inside a routine are seconds from the tier's start.
The default spec reproduces the measured reference: leather fails, iron passes, diamond twists.
"""
import copy
import json
import math
import os

DEFAULT_SPEC = {
    "name": "armor-test",
    "fps": 30,                      # 60 matches the reference; 30 halves the render time
    "resolution": [1080, 1920],
    "engine": "EEVEE",              # EEVEE (fast) or CYCLES
    "samples": 24,
    "exposure": 0.0,
    "motion_blur": True,
    "seed": 7,
    "hero": {
        "skin": "#C68A62", "hair": "#3B2416", "shirt": "#2F86C8", "pants": "#2B2F45",
        "shoes": "#3A3A3A", "eyes": "#3A5BD0", "brow": "#2A190F", "mouth": "#6B3A2A", "nose": "#A86E4C"
    },
    "enemy": {
        "skin": "#6E9A47", "skin_dark": "#4C7231", "robe": "#6B4A33", "pants": "#3E2C20",
        "eyes": "#E3241B", "mouth": "#2E3B1E"
    },
    "backdrop": {"floor": "#E06F96", "wall": "#D3758E", "wall_top": "#BA5370", "glow": 0.35,
                 "floor_albedo": 0.32, "rim": "#6FD3FF", "accent": "#FFE15A"},
    # colour grade (see LESSONS.md, "Materials and look"): AgX look, a compositor saturation lift, and how strong
    # the world light, fill and coloured rim are. Lower world/fill = deeper shadows = more contrast.
    "grade": {"look": "AgX - Medium High Contrast", "saturation": 1.1, "world": 0.45, "fill": 0.75, "rim": 1.0},
    "tiers": [
        {"routine": "fail_shotgun", "armor": "leather", "title": "LEATHER ARMOR"},
        {"routine": "pass_smg", "armor": "iron", "title": "IRON ARMOR"},
        {"routine": "twist_sniper", "armor": "diamond", "title": "DIAMOND ARMOR"}
    ],
    "end_poll": True,
    # 2D layer styles, measured across the reference shorts (references/format-study.md):
    #   title:  "one_line" (white, as videos 01/03) or "two_line" (material word in its colour above
    #           ARMOR, as video 02); title_typeon types each new title on over 0.2 s (video 02)
    #   pop:    "big" (icon swells 0.3 -> 1.6 -> 1.0 over 0.33 s, videos 02/03) or "snap" (video 01)
    #   poll:   "icon_or" (X, icon with "or", check: video 01), "x_or_check" (X OR? check, no icon:
    #           video 02) or "check_or_x" (check OR? X over the dimmed icon: video 03)
    "overlay": {"title": "one_line", "title_typeon": False, "pop": "big", "poll": "icon_or"},
    "reference_video": None,
    "blender": None
}

# Beat times measured frame by frame from the reference (see references/breakdown.md).
ROUTINES = {
    # Shotgun blast tears the chest piece off, smoke, a red pool, then a red X.
    "fail_shotgun": {
        "length": 6.017, "gun": "shotgun",
        "stamp": ("fail", 4.98),
        "sfx": [
            ("equip", 0.04, -0.3, 0.8), ("equip", 0.40, -0.3, 0.45), ("pump", 1.30, 0.35, 0.9),
            ("shotgun", 1.70, 0.1, 1.0), ("rip", 1.86, -0.3, 0.55), ("splat", 2.45, -0.4, 0.55),
            ("drip", 3.55, -0.4, 0.3), ("drip", 4.25, -0.4, 0.25), ("buzzer", 4.96, 0.0, 0.7),
            ("dizzy", 2.35, -0.3, 0.6, {"when": {"gore": False}}),
        ],
    },
    # Full-auto burst bounces off, sparks and ricochets, then a green check.
    "pass_smg": {
        "length": 4.183, "gun": "smg",
        "stamp": ("pass", 3.143),
        "burst": {"start": 1.783, "rounds": 16, "gap": 0.081},
        "sfx": [
            ("clank", 0.18, -0.3, 0.8), ("cock", 0.90, 0.35, 0.6), ("cock", 1.28, 0.35, 0.7),
            ("burst", 1.783, 0.15, 0.85), ("chime", 3.143, 0.0, 0.6), ("clatter", 3.45, 0.35, 0.45),
        ],
    },
    # Sniper round in slow motion, it comes out of his mouth at the camera, then the armor
    # shatters late, a fart joke, and an "X or check?" poll for the comments.
    "twist_sniper": {
        "length": 9.54, "gun": "sniper",
        "stamp": None, "poll": 8.45,
        "sfx": [
            ("shimmer", 0.0, -0.2, 0.55), ("clank", 0.55, -0.3, 0.8), ("bolt", 1.10, 0.35, 0.6),
            ("bolt", 1.50, 0.35, 0.6), ("build", 2.20, 0.0, 0.6), ("sniper", 2.75, 0.1, 1.0),
            ("drone", 2.80, 0.0, 0.5), ("grind", 3.35, -0.2, 0.45), ("pop", 4.95, -0.2, 0.7),
            ("whoosh", 5.00, 0.2, 0.8), ("boing", 6.35, -0.3, 0.45), ("shatter", 6.47, -0.3, 0.8),
            ("fart", 8.05, -0.3, 0.75),
        ],
    },
    # Reference 02 round 1. Three shotgun blasts: each opens a bigger hole and sprays flecks out
    # of his back, blood runs into a huge glossy pool, the third blows him apart. Red X at 7.30.
    "fail_shred": {
        "length": 7.95, "gun": "shotgun",
        "stamp": ("fail", 7.30),
        "shots": [2.70, 4.38, 6.32],
        "endings": ("apart", "launch"),          # tier "ending": blown apart, or launched whole off screen
        "sfx": [
            ("jingle", 0.04, -0.3, 0.7), ("clank", 0.19, -0.3, 0.5), ("pump", 1.95, 0.35, 0.8),
            ("shotgun", 2.70, 0.1, 1.0), ("shred", 2.74, -0.35, 0.7), ("splat", 3.15, -0.4, 0.5),
            ("drip", 3.55, -0.4, 0.3), ("pump", 3.85, 0.35, 0.7),
            ("shotgun", 4.38, 0.1, 1.0), ("shred", 4.42, -0.35, 0.75), ("gush", 4.50, -0.4, 0.6),
            ("dizzy", 4.62, -0.3, 0.55, {"when": {"gore": False}}),
            ("pump", 5.75, 0.35, 0.7), ("drip", 5.30, -0.4, 0.25),
            ("shotgun", 6.32, 0.1, 1.0), ("shotgun", 6.45, 0.1, 0.75), ("gore", 6.35, -0.4, 0.8, {"when": {"ending": "apart"}}),
            ("whoosh", 6.55, -0.5, 0.8, {"when": {"ending": "launch"}}),
            ("whoosh", 6.40, -0.6, 0.6), ("clatter", 6.95, -0.6, 0.35), ("buzzer", 7.28, 0.0, 0.7),
        ],
    },
    # Reference 02 round 2. A crown drops on, the minigun spins up and fires, white chips bounce
    # everywhere while the camera slides over to the hero, the recoil throws the enemy away, a stray
    # stream blackens the hero's face, he blinks it off, green check at 8.25.
    "pass_minigun": {
        "length": 9.15, "gun": "minigun",
        "stamp": ("pass", 8.25),
        "spin": [2.69, 4.13],           # spin-up start, full speed (fire starts)
        "fire": [4.13, 5.46],           # at the hero's chest
        "blowback": [5.46, 6.60],       # recoil throws him back, still firing; the stream sweeps to the face
        "soot": [6.00, 7.30],           # the gag window: soot face then crumble, shades slide on, or a sparkle polish
        "gags": ("soot", "shades", "sparkle"),   # tier "gag" picks one; the first is the default
        "sfx": [
            ("shimmer", 0.0, -0.2, 0.5), ("clank", 0.26, -0.3, 0.8), ("clank", 1.45, 0.4, 0.35),
            ("spinup", 2.69, 0.35, 0.75), ("cock", 3.44, 0.35, 0.6),
            ("minigun", 4.13, 0.25, 0.9, {"dur": 1.33}), ("spindown", 5.40, 0.4, 0.4),
            ("whoosh", 5.50, 0.5, 0.7), ("minigun", 5.55, 0.55, 0.45, {"dur": 1.05}),
            ("puff", 6.00, -0.2, 0.7, {"when": {"gag": "soot"}}), ("spindown", 6.55, 0.7, 0.3),
            ("clatter", 7.30, -0.2, 0.4, {"when": {"gag": "soot"}}),
            ("whoosh", 6.10, -0.2, 0.45, {"when": {"gag": "shades"}}), ("clank", 6.45, -0.2, 0.35, {"when": {"gag": "shades"}}),
            ("shimmer", 6.70, -0.2, 0.6, {"when": {"gag": "shades"}}),
            ("shimmer", 6.05, -0.3, 0.7, {"when": {"gag": "sparkle"}}), ("jingle", 6.60, -0.2, 0.4, {"when": {"gag": "sparkle"}}),
            ("chime", 8.25, 0.0, 0.6),
        ],
    },
    # Upgrade ladder ("upgrading his armour until he survives"; market scan 2026-12-09: 5-30M on several channels).
    # Quick rounds with ONE gun for the whole short: shotgun (default) or sniper, set by the tier's "gun". Each
    # fail is less bad than the last (tier "ending": launch, knockdown, shatter), then rung_pass: the top armour
    # holds. "suit" / "ready" / "shot" cues resolve per armour and gun in sfx_cues(). No blood in any of them.
    "rung_fail": {
        "length": 3.6, "gun": "shotgun",
        "stamp": ("fail", 2.55),
        "fire": 1.15,
        "endings": ("launch", "knockdown", "shatter"),
        "sfx": [
            ("suit", 0.08, -0.3, 0.7), ("ready", 0.70, 0.35, 0.8),
            ("button", 0.44, 0.35, 0.8, {"when": {"gun": "anvil"}}),
            ("whoosh", 0.56, -0.2, 0.5, {"when": {"gun": "anvil"}}),
            ("shot", 1.15, 0.1, 1.0),
            ("heart", 1.18, 0.0, 0.55, {"when": {"gun": "anvil"}}),
            ("clatter", 1.60, -0.3, 0.45, {"when": {"gun": "anvil"}}),
            ("rip", 1.18, -0.3, 0.5, {"when": {"ending": "launch"}}),
            ("whoosh", 1.22, -0.5, 0.8, {"when": {"ending": "launch"}}),
            ("rip", 1.18, -0.3, 0.55, {"when": {"ending": "knockdown"}}),
            ("clatter", 1.55, -0.3, 0.4, {"when": {"ending": "knockdown"}}),
            ("thud", 1.52, -0.3, 0.9, {"when": {"ending": "knockdown"}}),
            ("dizzy", 1.60, -0.3, 0.55, {"when": {"ending": "knockdown"}}),
            ("shatter", 1.18, -0.3, 0.8, {"when": {"ending": "shatter"}}),
            ("clatter", 1.60, -0.3, 0.45, {"when": {"ending": "shatter"}}),
            ("buzzer", 2.53, 0.0, 0.7),
        ],
    },
    "rung_pass": {
        "length": 4.4, "gun": "shotgun",
        "stamp": ("pass", 2.60),
        "fire": 1.15,
        "sfx": [
            ("suit", 0.08, -0.3, 0.7), ("shimmer", 0.05, -0.2, 0.5), ("ready", 0.70, 0.35, 0.8),
            ("button", 0.44, 0.35, 0.8, {"when": {"gun": "anvil"}}),
            ("whoosh", 0.56, -0.2, 0.5, {"when": {"gun": "anvil"}}),
            ("shot", 1.15, 0.1, 1.0),
            ("heart", 1.18, 0.0, 0.45, {"when": {"gun": "anvil"}}),
            ("whoosh", 1.32, 0.0, 0.55, {"when": {"gun": "anvil"}}),
            ("anvil", 1.88, 0.35, 0.85, {"when": {"gun": "anvil"}}),
            ("dizzy", 1.98, 0.35, 0.55, {"when": {"gun": "anvil"}}),
            ("clank", 1.17, -0.3, 0.9), ("clatter", 1.50, 0.3, 0.4),
            ("chime", 2.58, 0.0, 0.6), ("shimmer", 3.00, -0.2, 0.6),
        ],
    },
}

# Physics drop ("1 vs 1,000 blocks"; slate #1, the counter format from the 10M+ scan). The enemy presses a big red
# button and the tier's "count" blocks fall on the hero with real baked rigid-body physics. drop_plan() says when
# they land, so the picture (build_scene.py), the counter (overlay) and the sound agree. No armour, no gun.
ROUTINES["drop"] = {
    "length": 3.4, "gun": "remote", "stamp": None, "release": 0.75,
    "sfx": [("button", 0.63, 0.35, 0.8), ("whoosh", 0.95, -0.2, 0.35)],
}
DROP_BLOCK = 0.2            # block edge, metres (the hero is 1.8 m: 9 blocks tall)
DROP_SPAWN_Z = 4.3          # the lowest spawn height, just above the top of the frame
DROP_HEAD_Z = 1.9
DROP_GAP = 0.28             # spawn grid spacing for 0.2 m blocks (rotations stay within 20 degrees so they never touch)
DROP_DAMP = 0.3             # rigid-body linear damping (air drag): slower, tidier falls that heap up instead of scattering


def fall_time(h, damp=DROP_DAMP, g=9.81, dt=1 / 300):
    """Seconds to fall h metres from rest with Bullet's linear damping (v *= (1 - damp) ** dt each step)."""
    z = v = t = 0.0
    k = (1 - damp) ** dt
    while z < h:
        v = (v + g * dt) * k
        z += v * dt
        t += dt
    return t


def drop_plan(T):
    """Seconds from the tier start: release, first landing, last landing, settled; plus the spawn layout."""
    n = int(T.get("count", 1))
    rel = ROUTINES["drop"]["release"]
    s = float(T.get("block", DROP_BLOCK))
    spread = 0.0 if n <= 1 else 0.2 + 0.2 * math.log10(n)      # half-width of the spawn area (x); y is 0.8 of it
    # blocks spawn on a jittered grid, never overlapping: overlapping rigid bodies explode apart on release
    # (first try: random spawns flung blocks off the set and through the floor)
    gap = DROP_GAP * s / DROP_BLOCK
    nx, ny = max(1, int(2 * spread / gap)), max(1, int(1.6 * spread / gap))
    layers = math.ceil(n / (nx * ny))
    column = 0.0 if n <= 1 else layers * gap
    t1 = fall_time(DROP_SPAWN_Z - DROP_HEAD_Z)
    t2 = t1 if n <= 1 else fall_time(DROP_SPAWN_Z + column - 1.2)
    return {"n": n, "release": rel, "first": rel + t1, "last": rel + t2, "settled": rel + t2 + 0.6,
            "spread": spread, "column": column, "block": s, "gap": gap, "nx": nx, "ny": ny}


KARMA_BLOCK = 0.42          # the last round's twist: one big gold block lands on the enemy's head


def karma_times(T):
    """The twist after the last pile settles: release and landing of the gold block on the enemy (tier seconds)."""
    p = drop_plan(T)
    rel = p["settled"] + 0.35
    return rel, rel + fall_time(DROP_SPAWN_Z - (1.84 + KARMA_BLOCK / 2))


def drop_length(T, final=False):
    p = drop_plan(T)
    return round(p["settled"] + (3.0 if final else (1.2 if p["n"] <= 10 else 1.5)), 2)


def count_text(n):
    return f"{int(n):,}"


ARMOR_KINDS = ("leather", "chainmail", "copper", "iron", "gold", "phone", "glass",
               "diamond", "emerald", "dragon", "netherite")
GUN_KINDS = ("shotgun", "smg", "sniper", "minigun")


def _merge(base, over):
    for k, v in over.items():
        if isinstance(v, dict) and isinstance(base.get(k), dict):
            _merge(base[k], v)
        else:
            base[k] = v
    return base


def load_spec(path=None):
    spec = copy.deepcopy(DEFAULT_SPEC)
    if path and path is not True and os.path.exists(path):
        with open(path, encoding="utf-8") as fh:
            _merge(spec, json.load(fh))
    return spec


def tiers(spec):
    """Tiers with absolute start/end seconds and everything a builder needs."""
    out, t = [], 0.0
    for i, tier in enumerate(spec["tiers"]):
        r = ROUTINES[tier["routine"]]
        d = dict(tier)
        if tier["routine"] == "drop":
            d.setdefault("armor", "none")
            d.setdefault("length", drop_length(d, final=i == len(spec["tiers"]) - 1))
        length = float(d.get("length", r["length"]))
        gore = spec.get("gore", True) is not False
        if not gore and d.get("ending", (r.get("endings") or (None,))[0]) == "apart" and "launch" in (r.get("endings") or ()):
            d["ending"] = "launch"                 # no dismemberment in the cartoon (no-blood) cut
        d.update(index=i, start=t, end=t + length, length=length, gore=gore,
                 gun=tier.get("gun", r["gun"]), icon=tier.get("icon", d["armor"]),
                 stamp=r.get("stamp"), poll=r.get("poll") if spec.get("end_poll", True) else None)
        out.append(d)
        t += length
    return out


def total(spec):
    ts = tiers(spec)
    return ts[-1]["end"] if ts else 0.0


def overlay_events(spec):
    """Everything the 2D overlay draws, in absolute seconds."""
    ev = []
    ts = tiers(spec)
    for T in ts:
        ev.append({"kind": "title", "text": T["title"], "start": T["start"], "end": T["end"],
                   "armor": T["icon"], "color": T.get("title_color")})
        if T["routine"] == "drop":                     # a big number counts the blocks as they land
            p = drop_plan(T)
            ev.append({"kind": "counter", "n": p["n"], "start": T["start"], "end": T["end"],
                       "t0": T["start"] + p["first"], "t1": T["start"] + p["last"] + 0.15})
            if T["index"] == len(ts) - 1 and T.get("tease"):
                ev.append({"kind": "tease", "text": T["tease"], "start": T["start"] + karma_times(T)[1] + 0.55,
                           "end": T["end"]})
            continue
        ev.append({"kind": "icon", "armor": T["icon"], "label": T.get("icon_label"), "start": T["start"],
                   "end": T["end"], "pop": T["start"] + 1.0 / 60.0})
        if T.get("hearts") is not None:
            hit_t = T["start"] + ROUTINES[T["routine"]].get("fire", 1.15)
            ev.append({"kind": "hearts", "vals": list(T["hearts"]), "start": T["start"], "end": T["end"],
                       "t0": hit_t, "t1": hit_t + 0.30, "pop": T["start"] + 1.0 / 60.0})
        if T["stamp"]:
            kind, rel = T["stamp"]
            ev.append({"kind": "stamp", "stamp": kind, "start": T["start"] + rel, "end": T["end"]})
        if T["routine"].startswith("rung_"):            # ladder: "TRY 1", "TRY 2" ... under the icon
            ev.append({"kind": "attempt", "n": T["index"] + 1, "start": T["start"], "end": T["end"],
                       "pop": T["start"] + 1.0 / 60.0})
        if T["poll"] is not None:
            ev.append({"kind": "poll", "armor": T["icon"], "label": T.get("icon_label"),
                       "start": T["start"] + T["poll"], "end": T["end"]})
    return ev


def choice(T, k):
    """A tier's pick for a routine variant ("gag", "ending"): the tier's own, else the routine's first option."""
    opts = ROUTINES[T["routine"]].get(k + "s") or (None,)
    return T.get(k) or opts[0]


GORE_SFX = {"splat", "drip", "gush", "gore"}     # dropped from the cartoon (spec "gore": false) cut
SUIT_SFX = {"leather": "equip", "chainmail": "jingle"}       # "suit": the armour going on; the rest clank
GUN_SFX = {"ready": {"shotgun": "pump", "sniper": "bolt", "smg": "cock", "minigun": "spinup", "anvil": "button"},
           "shot": {"shotgun": "shotgun", "sniper": "sniper", "smg": "burst", "minigun": "minigun", "anvil": "anvil"}}


def is_ladder(spec):
    """An upgrade-ladder short: its rounds are rung_ routines (one gun, armour climbing until it holds)."""
    return any(T["routine"].startswith("rung_") for T in spec["tiers"])


def sfx_cues(spec):
    """(name, absolute seconds, pan -1..1, gain, extra dict) for tools/sfx.py."""
    cues = []
    for T in tiers(spec):
        r = ROUTINES[T["routine"]]
        for c in r["sfx"]:
            name, rel, pan, gain = c[:4]
            extra = dict(c[4]) if len(c) > 4 else {}
            when = extra.pop("when", None)        # a cue that belongs to one variant (gag, ending, gore, gun)
            if when and any((T["gore"] if k == "gore" else T.get(k) if k == "gun" else choice(T, k)) != v
                            for k, v in when.items()):
                continue
            if name in GORE_SFX and not T["gore"]:
                continue
            if name == "ready" and T["gun"] == "anvil":
                continue                          # anvil tiers play button + whoosh at 0.44 / 0.56 instead
            if name == "suit":
                name = SUIT_SFX.get(T["armor"], "clank")
            elif name in GUN_SFX:
                name = GUN_SFX[name].get(T["gun"], name)
            if name == "burst":
                extra.update(r["burst"])
            cues.append((name, T["start"] + rel, pan, gain, extra))
        if T["routine"] == "drop":
            cues += drop_cues(T, final=T["index"] == len(tiers(spec)) - 1)
    return cues


def drop_cues(T, final=False):
    """Landing sounds for a drop round, from drop_plan (deterministic per round)."""
    import random
    p, t0 = drop_plan(T), T["start"]
    rnd = random.Random(1000 + T["index"])
    out = []
    if p["n"] <= 1:
        out += [("bonk", p["first"], -0.3, 1.0, {}), ("dizzy", p["first"] + 0.15, -0.3, 0.5, {})]
    elif p["n"] <= 30:
        for k in range(p["n"]):
            at = p["first"] + (p["last"] - p["first"] + 0.25) * rnd.random() ** 0.8
            out.append(("block", at, rnd.uniform(-0.6, 0.2), rnd.uniform(0.45, 0.8), {}))
    else:
        out.append(("pour", p["first"], -0.2, 0.75 if p["n"] < 500 else 0.95, {}))
        if p["n"] >= 500:
            out.append(("pour", p["first"] + 0.55, 0.1, 0.8, {}))
            out.append(("thud", p["last"], -0.2, 0.8, {}))
        for k in range(8):
            out.append(("block", p["last"] + 0.05 + 0.08 * k * rnd.random(), rnd.uniform(-0.6, 0.4), 0.3, {}))
    if final:                                       # karma: the gold block on the enemy's head
        kr, kl = karma_times(T)
        out += [("whoosh", kr + 0.2, 0.3, 0.4, {}), ("bonk", kl, 0.35, 1.0, {}), ("dizzy", kl + 0.15, 0.35, 0.55, {}),
                ("chime", kl + 0.5, 0.0, 0.35, {})]
    return [(nm, t0 + at, pan, g, ex) for nm, at, pan, g, ex in out]
