"""Kenney (CC0) derived roles. Each spec: role, src (str or callable returning float32 array Nx2), start, end, stereo."""
import numpy as np, sys
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from sfxlib import decode, SR

R = "/tmp/sfx_raw/"
PAGES = {
    "rpg-audio": "https://kenney.nl/assets/rpg-audio",
    "impact-sounds": "https://kenney.nl/assets/impact-sounds",
    "interface-sounds": "https://kenney.nl/assets/interface-sounds",
    "ui-audio": "https://kenney.nl/assets/ui-audio",
    "digital-audio": "https://kenney.nl/assets/digital-audio",
    "sci-fi-sounds": "https://kenney.nl/assets/sci-fi-sounds",
}
LIC = "Creative Commons Zero, CC0 (Kenney License.txt: http://creativecommons.org/publicdomain/zero/1.0/)"


def k(role, pack, fname, title=None, conf="medium", notes="", **kw):
    d = dict(role=role, src=f"{R}k_{pack}/Audio/{fname}", title=title or f"{pack}/{fname}",
             source_page=PAGES[pack], download_url=PAGES[pack] + " (Download button -> zip, file Audio/" + fname + ")",
             author="Kenney Vleugels (Kenney.nl)", license=LIC, confidence=conf, notes=notes)
    d.update(kw)
    return d


def assemble(files, times, gains=None, tail=0.3):
    """Place single-hit samples at given times (s) on a mono/stereo timeline."""
    parts = [decode(f) for f in files]
    total = int((max(times) + tail) * SR) + max(len(p) for p in parts)
    out = np.zeros((total, 2), np.float32)
    for i, (p, t) in enumerate(zip(parts, times)):
        g = gains[i] if gains else 1.0
        s = int(t * SR)
        out[s:s + len(p)] += p * g
    return out


def footsteps_hard():
    fs = [f"{R}k_impact-sounds/Audio/footstep_concrete_00{i}.ogg" for i in (0, 1, 2, 3, 4)]
    order = [0, 2, 1, 3, 4, 2, 0, 3, 1, 4]
    jit = [0, .02, -.015, .01, -.02, .015, 0, -.01, .02, -.01]
    times = [0.1 + 0.56 * i + jit[i] for i in range(10)]
    gains = [1.0, 0.85, 1.0, 0.9, 1.0, 0.85, 1.0, 0.9, 1.0, 0.85]
    return assemble([fs[o] for o in order], times, gains)


def footsteps_stairs():
    fs = [f"{R}k_impact-sounds/Audio/footstep_concrete_00{i}.ogg" for i in (0, 1, 2, 3, 4)]
    rp = [f"{R}k_rpg-audio/Audio/footstep0{i}.ogg" for i in (0, 1, 3, 7)]
    order = [fs[0], fs[3], fs[1], fs[4], fs[2], fs[0], fs[3], fs[1], fs[4], fs[2], fs[0], fs[3]]
    times = [0.1 + 0.36 * i + (0.015 if i % 2 else -0.01) for i in range(12)]
    gains = [1.0 - 0.02 * i for i in range(12)]
    return assemble(order, times, gains)


SPECS = [
    k("door_open", "rpg-audio", "doorOpen_2.ogg", conf="medium", notes="Wooden door latch + open with slight creak, 1.4 s."),
    k("door_close", "rpg-audio", "doorClose_3.ogg", conf="high", notes="Wooden door closing thud."),
    k("lock_turn_3", "rpg-audio", "metalLatch.ogg", conf="medium", notes="Metal latch click; used as key/lock turn."),
    k("light_switch_alt", "ui-audio", "switch22.ogg", conf="medium", notes="Short mechanical switch click (UI Audio pack)."),
    k("cloth_rustle", "rpg-audio", "cloth1.ogg", conf="high", notes="Cloth handling/rustle, 0.66 s."),
    k("cloth_rustle_2", "rpg-audio", "cloth3.ogg", conf="high", notes="Cloth rustle variant."),
    k("swing_creak", "rpg-audio", "creak2.ogg", conf="low", notes="Wooden/leather creak. Not a real swing; closest metal/wood squeak in CC0 set."),
    k("impact_low_1", "sci-fi-sounds", "lowFrequency_explosion_000.ogg", conf="high", notes="Deep low-frequency boom, 2 s, centroid ~90 Hz."),
    k("impact_low_2", "sci-fi-sounds", "lowFrequency_explosion_001.ogg", conf="high", notes="Deep low-frequency boom, 1 s."),
    k("impact_low_3", "impact-sounds", "impactSoft_heavy_003.ogg", conf="medium", notes="Heavy soft-body thud, very low centroid (~65 Hz)."),
    k("stamp_thud", "impact-sounds", "impactWood_heavy_002.ogg", conf="high", notes="Dull heavy wood thump, 0.31 s, centroid ~70 Hz."),
    k("mouse_click_alt", "ui-audio", "mouseclick1.ogg", conf="medium", notes="Mouse button down click."),
    k("ui_blip_1", "interface-sounds", "bong_001.ogg", conf="high", notes="Soft low blip, 0.12 s."),
    k("ui_blip_2", "interface-sounds", "pluck_001.ogg", conf="high", notes="Soft pluck blip."),
    k("ui_blip_3", "interface-sounds", "pluck_002.ogg", conf="high", notes="Soft pluck blip, slightly longer."),
    k("ui_blip_4", "interface-sounds", "drop_002.ogg", conf="high", notes="Soft low drop blip."),
    k("ui_blip_5", "interface-sounds", "select_004.ogg", conf="high", notes="Soft select chirp 0.38 s."),
    k("ui_blip_6", "interface-sounds", "tick_004.ogg", conf="high", notes="Tiny tick."),
    dict(role="footsteps_hard_2", src=footsteps_hard, title="Kenney Impact Sounds footstep_concrete_000-004 assembled",
         source_page=PAGES["impact-sounds"], download_url=PAGES["impact-sounds"] + " (zip, Audio/footstep_concrete_00[0-4].ogg)",
         author="Kenney Vleugels (Kenney.nl)", license=LIC, confidence="medium",
         notes="10 single concrete footstep samples placed on a ~0.56 s grid with +-20 ms jitter and slight gain variation (assembled, not one continuous recording)."),
    dict(role="footsteps_stairs", src=footsteps_stairs, title="Kenney Impact Sounds footstep_concrete_000-004 assembled (stairs cadence)",
         source_page=PAGES["impact-sounds"], download_url=PAGES["impact-sounds"] + " (zip, Audio/footstep_concrete_00[0-4].ogg)",
         author="Kenney Vleugels (Kenney.nl)", license=LIC, confidence="low",
         notes="12 concrete footstep samples at ~0.36 s cadence with slowly falling gain; no stair-specific reverb. Real stairwell recording not found in CC0 sources."),
]
