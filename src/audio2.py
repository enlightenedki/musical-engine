"""Soundtrack of part 2: voice edit, ambience per location, foley on the story's beats, phone and radio tones, score.

Run through `SBROS_EP=2 python src/audio.py`. Same sound library and levels as part 1 (see audio.py).
"""
from audio import *
from audio import _decode


def build():
    import scenes2
    from stage import SHOTS

    A, E = TL.at, TL.end
    L = TL.total
    N = int(L * SR)
    voice, amb, fx, mus = Bus(L), Bus(L), Bus(L), Bus(L)
    shot = {s["name"]: s for s in SHOTS}

    def where(*locs, ramp=0.12):
        g = np.zeros(N + 6 * SR, np.float32)
        for s in SHOTS:
            if (s["loc"] or "ops") in locs:
                g[int(s["t0"] * SR):int(s["t1"] * SR)] = 1
        k = int(ramp * SR)
        return np.convolve(g, np.ones(k) / k, mode="same").astype(np.float32)

    def put(x, t, level, mode="rms", pan=0.0, bus=fx):
        if x is not None and len(x):
            bus.add(at_level(x, level, mode), t, 1.0, pan)

    # ---------------- voice edit: the man is heard through the phone until he steps out of the flat
    on_phone = ("h01", "h02", "h03", "h04")
    vo = voice_edit(N, lambda it, seg: filt(seg, "bandpass", [320, 3300]) * 1.3 if it["id"] in on_phone else seg)
    voice.add(vo, 0)
    save_env(vo, L)
    for id, kind, wet in (("m01", "hall", 0.5), ("m02", "hall", 0.35), ("m04", "room", 0.3), ("h05", "hall", 0.3), ("k01", "hall", 0.35)):
        it = TL.items[id]
        fx.add(reverb(vo[int(it["t0"] * SR):int(it["t1"] * SR)], kind, wet=wet, dry=0.0), it["t0"], db(-3))
    # the storage room hears «Кричи!» from the phone's speaker, and the corridor hears it through the door
    it = TL.items["m01"]
    yell = vo[int(it["t0"] * SR):int(it["t1"] * SR)]
    put(reverb(filt(yell, "lowpass", 900), "room", wet=0.4), A("n03", "через") - 0.1, -24, pan=0.3)
    # the operator of line 3 has no recording: a muffled voice in the handset, the words are in the captions
    w = wave.open(os.path.join(BUILD, "w07.wav"))
    nar = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
    for id, off in (("o01", 1.5), ("o02", 8.6)):
        d = E(id) - A(id)
        seg = rate(nar[int(off * SR):int((off + d * 0.84) * SR)][::-1].copy(), 0.84)[:int(d * SR)]
        seg = filt(filt(seg, "bandpass", [380, 1500], 4), "lowpass", 1700)
        put(fade(reverb(seg, "room", wet=0.25)[:int((d + 0.3) * SR)], 0.04, 0.2), A(id), -27, pan=0.25)

    # ---------------- ambience per location
    g_ops, g_closet, g_street = where("ops"), where("closet"), where("street")
    g_landing, g_flat, g_split = where("landing"), where("flat"), where("split")

    def bed(role, fallback, level, g, lp=None, hp=None):
        x = loop_to(get(role, fallback), L)
        if lp:
            x = filt(x, "lowpass", lp)
        if hp:
            x = filt(x, "highpass", hp)
        x = stereo(at_level(x, level))
        x[:N] = (x[:N].T * g[:N]).T
        amb.add(x[:N], 0)

    bed("amb_office", lambda: brown(30, 500) + 0.02 * np.sin(2 * np.pi * 100 * tt(30)), -39, g_ops + 0.6 * g_split)
    bed("amb_room_quiet", lambda: brown(30, 250), -44, g_closet + g_flat + 0.6 * g_split, lp=1800)
    bed("amb_night_city", lambda: brown(30, 700), -36, g_street, lp=1500)
    bed("amb_stairwell" if LIB.names("amb_stairwell") else "amb_room_quiet", lambda: brown(30, 300), -40, g_landing, lp=2500)
    if os.path.exists(os.path.join(SFX_DIR, "amb_wind_night.wav")):
        x = stereo(at_level(loop_to(_decode(os.path.join(SFX_DIR, "amb_wind_night.wav")), L), -40))
        LIB.used.add("amb_wind_night")
        x[:N] = (x[:N].T * (g_street + 0.5 * g_landing)[:N]).T
        amb.add(x[:N], 0)
    ct = LIB.get("clock_tick")  # the wall clock in the flat
    if ct is not None:
        x = stereo(at_level(reverb(filt(loop_to(mono(ct), L), "lowpass", 4000), "room", wet=0.25), -33))
        x[:N] = (x[:N].T * g_flat[:N]).T
        amb.add(x[:N], 0)
    tk = hits(ct, 2, 0.12, 0.3) if ct is not None else [tick(), tick() * 0.8]
    br = LIB.get("breath_fast")
    if br is not None:  # with Misha in the dark: his own breathing, close
        x = stereo(at_level(filt(loop_to(mono(br), L), "highpass", 150), -31))
        x[:N] = (x[:N].T * g_closet[:N]).T
        amb.add(x[:N], 0)

    def line_breath(t0, t1, level, r=1.0):
        """Somebody breathing into the phone, as the operator hears it."""
        d = t1 - t0
        x = loop_to(rate(mono(br), r), d + 0.5)[:int(d * SR)] if br is not None else syn_breaths(d, 0.78 / r)
        x = fade(at_level(filt(x, "bandpass", [300, 3400]), level), 0.4, 0.4)
        fx.add(x * g_ops[int(t0 * SR):int(t0 * SR) + len(x)], t0)

    hb = LIB.get("heartbeat")

    def heart(t0, t1, level, bpm=66):
        d = t1 - t0
        x = filt(loop_to(rate(mono(hb), bpm / 61), d + 1.0), "lowpass", 220)[:int(d * SR)] if hb is not None else syn_heartbeat(d, bpm)
        amb.add(fade(at_level(x, level), 0.6, 0.6), t0)

    steps = LIB.get("footsteps_hard")
    step_hits = hits(steps, 8) if steps is not None else [thud(75, 0.3, 0.8)] * 8

    def walk(name, period, level, lp=None, wet=0.4):
        s = shot[name]
        k = 0
        while s["t0"] + 0.15 + k * period < s["t1"] - 0.2:
            h = mono(step_hits[(k * 3) % len(step_hits)]) * (1.0 if k % 2 else 0.8)
            if lp:
                h = filt(h, "lowpass", lp)
            put(reverb(h, "hall", wet=wet), s["t0"] + 0.15 + k * period, level, "peak", pan=-0.3)
            k += 1

    # ---------------- cuts, captions that pop, stamps
    swooshes = [n for n in LIB.names("whoosh") if n != "whoosh_3"]
    k = 0
    for s in SHOTS:
        tr, tc = s["tr"], s["t0"]
        if tr.startswith("whip"):
            x = LIB.get(swooshes[k % len(swooshes)]) if swooshes else syn_whoosh(0.45, k % 2 == 0)
            put(fade(x[:int(0.9 * SR)], 0.01, 0.2), tc - 0.14, -27, pan={"L": -0.4, "R": 0.4}.get(tr[4], 0.0))
            k += 1
        elif tr == "flash":
            put(reverb(get("impact_low", boom, 0), "big", wet=0.3), tc - 0.02, -23)
        elif tr == "glitch":
            put(zap(), tc - 0.07, -25)
            put(boom(1.6), tc, -24)
    st = lambda: get("stamp_thud", lambda: thud(110, 0.35, 0.5))
    for tb in scenes2.STAMPS:
        put(st(), tb, -22)
        put(syn_whoosh(0.16, False), tb - 0.14, -34)
    ui_n = max(len(LIB.names("ui_blip")), 1)
    for i, tb in enumerate(sorted(scenes2.POPS)):
        put(get("ui_blip", lambda: blip(1250 + 180 * (i % 3)), i % ui_n), tb, -35, "peak", pan=0.15 if i % 2 else -0.15)

    # ---------------- phone keys, radio clicks, tones
    bp, click = beep(), LIB.get("mouse_click")
    key = fade(mono(click)[:int(0.12 * SR)], 0.001, 0.03) if click is not None else tick()
    rs = lambda: fade(mono(get("radio_static", lambda: filt(noise(0.35), "bandpass", [900, 3600]) * np.exp(-tt(0.35) / 0.2)))[:int(0.4 * SR)], 0.005, 0.08)
    for id, ts in TL.beeps.items():
        for tb in ts:
            if id.startswith("k_"):  # the transmit key of the sergeant's radio
                put(key, tb, -18, "peak")
                put(rs()[:int(0.16 * SR)], tb + 0.01, -26, pan=0.2)
            else:
                fx.add(bp, tb, 0.62)
                put(key, tb - 0.035, -30, "peak")
    pip = fade(np.sin(2 * np.pi * 425 * tt(0.35)).astype(np.float32), 0.005, 0.005)
    for t0, n in ((A("busy1"), 2), (A("busy2"), 2)):
        for i in range(n):
            fx.add(pip, t0 + i * 0.7, db(-25))
    for id in ("m03", "m05", "m07", "m09", "m10"):  # Marina keys the radio
        put(rs(), A(id) - 0.18, -31, pan=0.2)
    ring = np.concatenate([trill(), np.zeros(int(0.3 * SR), np.float32)] * 2)
    for t0 in (A("n10") + 0.05, A("n40", "через") + 0.05):
        put(reverb(ring, "room", wet=0.2), t0, -30)

    # ---------------- foley, scene by scene
    sw, lk, cl = LIB.get("light_switch"), LIB.get("lock_turn"), LIB.get("cloth_rustle")
    switch = fade(mono(sw)[:int(0.3 * SR)], 0.001, 0.05) if sw is not None else tick()
    lock = fade(mono(lk)[:int(0.7 * SR)], 0.002, 0.1) if lk is not None else thud(160, 0.2, 0.9)
    rustle = mono(cl)[:int(1.2 * SR)] if cl is not None else filt(noise(0.8), "bandpass", [500, 3000]) * np.sin(np.pi * tt(0.8) / 0.8) ** 2
    metal = lambda: reverb(bell([310, 517, 830, 1210], 1.2, 0.3), "hall", wet=0.4)
    put(reverb(get("impact_low", boom, 1), "big", wet=0.35), 0.05, -24)
    put(switch, A("n02", "свет") - 0.02, -21, "peak")
    put(syn_gasp(), A("n03", "вдыхает"), -27)
    put(key, A("n03", "красную") + 0.05, -20, "peak")
    put(boom(2.2, 42), A("n04", "и"), -22)
    put(bell([2100, 3300, 4700], 0.5, 0.09), A("n07", "ключ") + 0.1, -31, "peak", pan=0.2)
    for name, per, lev, lp in (("recap_left", 0.6, -15, None), ("floors_down", 0.6, -14, None), ("turns_back", 0.3, -12, None), ("climbs", 0.75, -24, 1800)):
        walk(name, per, lev, lp)
    for w_ in ("кнопка", "два", "раза"):
        put(key, A("n09", w_) + 0.17, -22, "peak")
    put(fade(np.sin(2 * np.pi * 425 * tt(0.8)).astype(np.float32), 0.01, 0.05), A("n09", "раза") + 0.45, -31)
    t0, t1 = scenes2.T_CD, A("m02")
    k = 0
    while t0 + k * 0.5 < t1:  # the other operator's thirty seconds
        put(tk[k % len(tk)], t0 + k * 0.5, -22 - 4 * (k % 2), "peak")
        k += 1
    heart(scenes2.T_CD, A("n12", "в"), -25, 78)
    line_breath(A("n12", "в"), A("n13", "каждое"), -30)
    line_breath(A("n14", "в"), A("n14", "и"), -31)
    line_breath(A("n19", "шаги"), A("n19", "в", 2), -32)
    for w_, lev in (("шаги", -18), ("два", -16)):
        put(reverb(filt(mono(step_hits[2]), "lowpass", 1400), "room", wet=0.3), A("n14", w_), lev, "peak")
    for w_, lev in (("три", -22), ("пять", -27)):
        put(reverb(filt(mono(step_hits[4]), "lowpass", 1100), "room", wet=0.4), A("n19", w_), lev, "peak")
    put(metal(), A("n16", "стальная"), -25)
    for i in range(2):
        put(thud(70, 0.3, 0.5), A("n16", "двух") - 0.3 + i * 0.25, -24, pan=0.4)
    ci = os.path.join(SFX_DIR, "car_idle.wav")
    if os.path.exists(ci):
        LIB.used.add("car_idle")
        for name in ("waits_car", "if_believes", "door_slam"):
            d = shot[name]["t1"] - shot[name]["t0"]
            put(fade(loop_to(mono(_decode(ci)), d + 0.3)[:int(d * SR)], 0.2, 0.3), shot[name]["t0"], -33)
    slam = thud(90, 0.3, 0.9) + 0.5 * np.pad(filt(noise(0.12), "lowpass", 1800) * np.exp(-tt(0.12) / 0.03), (0, int(0.18 * SR)))[:int(0.3 * SR)]
    put(reverb(slam.astype(np.float32), "hall", wet=0.35), A("n19", "дверцей") + 0.25, -18)
    cp = LIB.get("car_pass")
    if cp is not None:
        m_ = mono(cp)
        cs = np.cumsum(np.concatenate([[0.0], m_.astype(np.float64) ** 2]))
        pk = int(np.argmax(cs[SR // 2:] - cs[:-SR // 2])) + SR // 4
        b = m_[pk:pk + int(4 * SR)]  # driving away
        put(fade(b, 0.2, 1.5), A("n19", "синие"), -29, pan=np.linspace(0.1, -0.8, len(b)).astype(np.float32))
    put(rustle, A("n19", "отодвигается") - 0.1, -30, pan=0.2)
    for w_ in ("28", "29"):
        put(tk[0], A("n23", w_), -18, "peak")
    put(switch, A("n23", "темно") - 0.02, -20, "peak")
    put(boom(2.6, 38), A("n23", "темно"), -19)
    put(filt(lock, "bandpass", [300, 3400]), A("n24", "щелчок") + 0.2, -22, "peak")
    put(filt(rustle[:int(0.7 * SR)], "bandpass", [300, 3400]), A("n24", "шорох"), -30)
    line_breath(A("n24", "дыхание"), A("busy2"), -28, 0.5)  # slower, lower: a grown man
    heart(A("n24", "так"), A("n27"), -25, 72)
    put(rustle[:int(0.8 * SR)], A("n27", "снимает"), -31)
    for i in range(2):
        put(key, A("n28", "батарею") + i * 0.22, -22, "peak")
    put(get("riser", syn_riser, 1)[-int(2.0 * SR):], A("n28", "сейчас", 2) - 2.0, -28)
    put(boom(2.4, 40), A("n28", "сейчас", 2), -20)
    heart(A("n29"), A("n32"), -24, 62)
    for w_ in ("минута", "две", "три"):
        put(reverb(tk[0], "hall", wet=0.5), A("n30", w_), -20, "peak")
    put(boom(2.0, 44), A("n31", "гаснет"), -22)
    for id, words in (("n31", ("один", "второй")), ("n36", ("один", "второй"))):
        for w_ in words:
            put(reverb(lock, "hall", wet=0.35), A(id, w_) + 0.05, -17, "peak", pan=-0.2)
    do = get("door_open", lambda: thud(80, 0.5, 0.6))
    put(reverb(fade(mono(do)[:int(2.0 * SR)], 0.002, 0.4), "hall", wet=0.3), A("n32") + 0.05, -22, pan=-0.2)
    put(switch, A("n32", "зажигается"), -21, "peak")
    heart(A("n33", "и"), A("n36", "на"), -23, 92)
    put(get("riser", syn_riser)[-int(2.6 * SR):], A("n36", "на") - 2.6, -27)
    ratchet = np.zeros(int(0.5 * SR), np.float32)
    for i in range(6):  # handcuffs: the ratchet, then the lock
        b_ = bell([2600, 4100, 5300], 0.06, 0.012) * (0.6 + 0.07 * i)
        ratchet[int(i * 0.045 * SR):int(i * 0.045 * SR) + len(b_)] += b_
    b_ = bell([1900, 3100, 4700], 0.2, 0.04)
    ratchet[int(0.3 * SR):int(0.3 * SR) + len(b_)] += b_ * 1.4
    put(reverb(ratchet, "hall", wet=0.3), A("n37", "защелкиваются"), -20, "peak")
    for t0 in (A("n37", "голос") + 0.3, A("n37", "мальчик") - 0.25, A("n37", "сержант") - 0.2):
        put(rs(), t0, -29, pan=0.2)
    put(reverb(bell([261.6, 329.6, 392.0, 523.3], 3.2, 1.0), "big", wet=0.5), A("k01") + 0.45, -27)
    put(key, A("n40", "сама") + 0.05, -19, "peak")
    put(thud(120, 0.3, 0.4), A("n40", "сама") + 0.05, -24)
    for t0 in (A("n40", "29"), A("n40", "30"), scenes2.T31):
        put(tk[0], t0, -19, "peak")
    put(reverb(get("impact_low", boom, 1), "big", wet=0.5), A("endcard") + 0.1, -19)

    # ---------------- score: the pulsing track under the danger, the flat pad under the recap and after the arrest
    def track(name, level, cut_lows):
        x = LIB.get(name)
        if x is None:
            return None
        x = filt(loop_to(stereo(x), L, xf=4.0), "highpass", 35)
        if cut_lows:
            x = x - 0.5 * filt(x, "lowpass", 150)
        return x[:N] * (db(level) / (np.sqrt((mono(x) ** 2).mean()) + 1e-9))

    tense, calm = track(MUSIC_TENSE, -29.5, True), track(MUSIC_CALM, -33.5, False)
    quiet = A("n36", "на")  # the hand on his shoulder: the score stops, and comes back gentle
    if tense is not None and calm is not None:
        w = curve(L, [(0, 1), (A("n05") - 1.5, 1), (A("n05") + 1.0, 0), (A("n07") - 1.5, 0), (A("n07") + 1.0, 1), (quiet, 1), (quiet + 0.3, 0), (L, 0)])
        m = (tense.T * np.sqrt(w[:N])).T + (calm.T * np.sqrt(1 - w[:N])).T
        src = f"{MUSIC_TENSE} + {MUSIC_CALM}"
    else:
        dr = drone(L)
        m = at_level(reverb(np.stack([dr, np.roll(dr, 480)], axis=1), "big", wet=0.25)[:len(dr)], -27)
        src = "synthesized drone"
    dark = A("n23", "темно")
    g = curve(L, [(0, 0), (0.6, 1.0), (A("m01") - 0.1, 1.1), (A("m01"), 0.0), (A("n03"), 0.7), (A("busy1") - 0.3, 0.9), (A("busy1"), 0.0), (A("n04"), 0.6),
                  (A("n05"), 0.7), (A("n07"), 0.75), (A("n10"), 0.9), (A("n11", "палец"), 1.25), (A("m02"), 0.2), (A("n12"), 0.6), (A("n13"), 0.6),
                  (A("h01") - 0.3, 0.9), (A("h01"), 0.35), (A("n15"), 0.8), (A("m04"), 0.3), (A("n16"), 0.75), (A("n17"), 0.6), (A("n19"), 0.75),
                  (A("m06"), 0.4), (A("n21"), 0.7), (dark - 0.3, 1.1), (dark, 0.0), (A("n24", "и"), 0.0), (A("n24", "так"), 0.7), (A("h02") - 0.2, 0.9),
                  (A("h02"), 0.3), (A("n26"), 0.9), (A("n27"), 0.6), (A("o01"), 0.3), (A("busy2"), 0.3), (A("n28"), 0.7), (A("n28", "сейчас", 2), 1.2),
                  (A("n29"), 0.45), (A("n31"), 0.5), (A("n32"), 0.8), (A("n34"), 0.95), (A("n35"), 1.05), (quiet - 0.4, 1.3), (quiet, 0.0),
                  (A("n37", "в"), 0.0), (A("m11"), 0.6), (A("k01") - 0.2, 0.25), (A("n39"), 0.9), (A("n40"), 1.0), (A("n40", "через"), 0.5),
                  (A("n41"), 0.6), (A("endcard"), 0.9), (A("endcard") + 0.5, 1.1), (L - 1.0, 0.8), (L, 0)])
    m = m[:N]
    mus.add((m.T * g[:len(m)]).T, 0)

    out, ve = mix(voice, amb, fx, mus, N)
    finish(out, vo, ve, (voice, amb, fx, mus), N, src)


if __name__ == "__main__":
    build()
