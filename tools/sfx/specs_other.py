"""OpenGameArt + Wikimedia Commons derived roles (all CC0 / public domain as stated by the source page)."""
import json, os, sys, urllib.parse
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sfxlib import decode, SR

R = "/tmp/sfx_raw/"
OGA = json.load(open(R + "oga_meta.json")) if os.path.exists(R + "oga_meta.json") else {}
COM = {}
if os.path.exists(R + "cands.tsv"):
    for l in open(R + "cands.tsv", encoding="utf8"):
        p = l.rstrip("\n").split("\t")
        if len(p) >= 5 and p[2].startswith("http"):
            COM[p[0]] = p


def oga(role, slug, path, conf="medium", notes="", file=None, **kw):
    m = OGA[slug]
    d = dict(role=role, src=R + "oga/" + path, title=f"{m['title']} ({file or os.path.basename(path)})",
             source_page=m["url"], download_url="https://opengameart.org/sites/default/files/" + urllib.parse.quote(file or os.path.basename(path)),
             author=m["author"], license=m["license"], confidence=conf, notes=notes)
    d.update(kw)
    return d


def com(role, title, path, conf="medium", notes="", **kw):
    p = COM["File:" + title]
    d = dict(role=role, src=R + "dl/" + path, title=title,
             source_page="https://commons.wikimedia.org/wiki/" + urllib.parse.quote(p[0].replace(" ", "_")),
             download_url=p[2].split("?")[0], author=p[4], license=p[1], confidence=conf, notes=notes)
    d.update(kw)
    return d


def xfade_cat(a, b, xf):
    n = int(xf * SR)
    t = np.linspace(0, np.pi / 2, n)[:, None]
    mid = a[-n:] * np.cos(t) + b[:n] * np.sin(t)
    return np.concatenate([a[:-n], mid, b[n:]])


def seg(path, s, e):
    return decode(path)[int(s * SR):int(e * SR)]


def siren_wail():
    a = decode(R + "dl/Whelen.ogg")
    c1 = a[int(0.12 * SR):int(4.70 * SR)]
    c2 = a[int(8.86 * SR):int(13.95 * SR)]
    out = xfade_cat(c1, c2, 0.05)
    return xfade_cat(out, c1, 0.05)


def siren_twotone():
    a = decode(R + "dl/Whelen.ogg")
    return a[int(4.85 * SR):int(8.45 * SR)]


def fridge_loop(name, n=2):
    a = decode(R + f"oga/the-shop/wavx/{name}")
    out = a
    for _ in range(n - 1):
        out = xfade_cat(out, a, 1.0)
    return out


def gasp():
    a = decode(R + "dl/Breathing_into_the_feed.ogg")
    return a[int(18.0 * SR):int(18.7 * SR)]


TS = "fantasy-sound-effects-tinysized-sfx/tinysized_x/sfx-cc0/"
KP = "keyboard-soundpack-1-typing-and-single-keystrokes/unicae_games_keyboard_soundpack_1_0_x/"
DL = "door-lock-sounds/DoorLockSounds_x/DoorLockSounds/"
QW = "wind-hit-time-morph/qubodup-timehitwind_x/"

SPECS = [
    oga("amb_night_city", "high-traffic-road-sounds", "gatve_Varniu_2.ogg", conf="medium", file="gatve Varniu_2.ogg", start=10, end=40, loop=True, stereo=True,
        notes="Road/street traffic recording (Varniu gatve), steady -22 dB RMS section 10-40 s used; page says 'High traffic road sounds' so it is busier than a quiet night street; time of day not stated. Loop-crossfaded."),
    oga("amb_office_2", "the-shop", "the-shop/wavx/TheShopCollection_convenience_store_drinks_fridge_drone_2.wav", conf="low", start=0, end=13.5, loop=True, stereo=True,
        src_fn=lambda: fridge_loop("TheShopCollection_convenience_store_drinks_fridge_drone_2.wav"),
        notes="'convenience store drinks fridge drone 2': steady ~100 Hz electrical/refrigeration hum plus light noise. Used as AC/computer-room hum; no keyboard or murmur in it. 13.5 s source crossfaded x2 and loop-closed."),
    oga("amb_room_quiet", "the-shop", "the-shop/wavx/TheShopCollection_convenience_store_drinks_fridge_drone.wav", conf="low", start=0, end=11.4, loop=True, stereo=True,
        src_fn=lambda: fridge_loop("TheShopCollection_convenience_store_drinks_fridge_drone.wav", 3),
        notes="'convenience store drinks fridge drone': refrigerator room hum (100 Hz) with a few compressor clicks. Closest CC0 match to quiet-room tone. 11.4 s source crossfaded x3, loop-closed."),
    oga("amb_wind_night", "windy-ambient-noise", "windy-ambient-noise/windy_ambiance.ogg", conf="medium", start=20, end=48, loop=True, stereo=True,
        notes="Extra: steady wide-stereo wind bed (170 s source, flat ~-16 dB RMS); usable for a night exterior / swing scene."),
    oga("keyboard_typing", "keyboard-soundpack-1-typing-and-single-keystrokes", KP + "Human Typing/human_vel-001.wav", conf="high", file="unicae_games_keyboard_soundpack_1_0.zip",
        notes="Pack folder 'Human Typing', file human_vel-001.wav, 9 s of human typing on a mechanical-sounding keyboard (39 onsets)."),
    oga("keyboard_typing_2", "keyboard-soundpack-1-typing-and-single-keystrokes", KP + "Generated Typing/generated-004_medium.wav", conf="high", file="unicae_games_keyboard_soundpack_1_0.zip",
        notes="Pack folder 'Generated Typing' (typing assembled from the pack's recorded keystrokes), medium speed, 5.9 s."),
    oga("mouse_click", "mouse-click", "mouse-click/mouseclick.wav", conf="high", notes="Single mouse click, 0.11 s."),
    oga("clock_tick_alt", "ticking-clock", "ticking-clock/ticking_clock.wav", conf="low", start=0, end=8,
        notes="Page 'Ticking clock.' 8 s but onsets irregular (~5/s) - likely fast/mechanical; kept only as an alternative."),
    oga("light_switch", "light-switch-turn-on-and-off-sfx-0", "light-switch-turn-on-and-off-sfx-0/lightswitch_1_x/light_switch_turn_on.mp3", conf="high", file="lightswitch_1.zip", notes="Wall switch click (on)."),
    oga("light_switch_off", "light-switch-turn-on-and-off-sfx-0", "light-switch-turn-on-and-off-sfx-0/lightswitch_1_x/light_switch_turn_off.mp3", conf="high", file="lightswitch_1.zip", notes="Wall switch click (off)."),
    oga("lock_turn", "door-lock-sounds", DL + "UnlockDoor.ogg", conf="high", file="DoorLockSounds.zip", notes="Key turning in a door lock / unlock, 0.57 s."),
    oga("lock_turn_2", "fantasy-sound-effects-tinysized-sfx", TS + "keyhole-lockbox-turn-01.wav", conf="medium", file="tinysized.zip", notes="Key turning in a lockbox keyhole, 0.9 s; credited author on page: Jean Liu (uploader 'Vehicle')."),
    oga("door_open_2", "door-lock-sounds", DL + "DoorOpen.ogg", conf="medium", file="DoorLockSounds.zip", notes="Door opening, 0.6 s."),
    oga("door_creak", "creaky-door-hinge-spooky", "creaky-door-hinge-spooky/creaky_door_hinge.wav", conf="medium", start=0, end=4.3, notes="Slow creaking door hinge, 4.3 s; usable as door_open with creak or swing squeak."),
    oga("door_close_2", "4-door-closes", "4-door-closes/door_close_-_starninjas_x/door.1.ogg", conf="high", file="door_close_-_starninjas.zip", notes="Door slam/close 1 of 4."),
    oga("door_close_3", "4-door-closes", "4-door-closes/door_close_-_starninjas_x/door.3.ogg", conf="high", file="door_close_-_starninjas.zip", notes="Door close 3 of 4."),
    oga("footsteps_hard", "metal-footsteps-on-concrete", "metal_steps.ogg", conf="high", file="metal_steps.ogg",
        notes="Real recording: brisk walking steps with hard/metal-tipped shoes on concrete, 24 steps at ~0.33 s spacing (onsets 0.33, 0.62, 0.91, ...)."),
    oga("elevator_ding", "elevator-ding", "elevatording.ogg", conf="high", file="elevatording.ogg", notes="Elevator arrival ding, 0.88 s."),
    oga("elevator_door", "elevatordoor", "elevator_door.wav", conf="medium", file="elevator_door.wav", notes="Elevator door sliding open (3.6 s, 2 onsets)."),
    oga("elevator_door_2", "old-elevator-door", "old_elevator_door.mp3", conf="medium", file="old_elevator_door.mp3", notes="Old elevator door, 3.2 s (mp3 source)."),
    oga("doorbell_1", "doorbell", "doorbell.ogg", conf="high", file="doorbell.ogg", notes="Doorbell press, 1.2 s."),
    oga("doorbell_2", "doorbell-ring", "doorbell-old-tring.ogg", conf="high", file="doorbell-old-tring.ogg", notes="Old 'tring' mechanical doorbell, 4.3 s ringing."),
    oga("heartbeat_fast", "heartbeat-sounds", "heartbeat_fast_0.wav", conf="medium", file="heartbeat_fast_0.wav", notes="Short fast heartbeat sample (1.1 s, lub-dub); intended for looping."),
    oga("car_pass", "car-1-1", "car-1-1/car1.wav", conf="medium", file="car1.wav", notes="14.8 s car that swells from -31 dB to peak and back to -31 dB (pass-by shape); page title only says 'Car 1'."),
    oga("car_idle", "car-sound-effects-pack-low-quality", "car-sound-effects-pack-low-quality/car_engine_loop_1.ogg", conf="medium", file="car_engine_loop_1.ogg", notes="Car engine idle loop, 3 s."),
    oga("radio_static", "frequency-static-sound-effects", "frequency-static-sound-effects/static1.wav", conf="medium", start=12.0, end=14.2, file="static1.wav", notes="Radio-style static: 2.2 s cut from a steady 120 s static recording (broadband, centroid ~2.7 kHz)."),
    oga("radio_static_2", "frequency-static-sound-effects", "frequency-static-sound-effects/static12.wav", conf="low", start=12.0, end=14.5, file="static12.wav", notes="Crackly static, 2.5 s cut (139 onsets/120 s)."),
    oga("whoosh_1", "wind-hit-time-morph", QW + "qubodup-megaswosh1.wav", conf="medium", file="qubodup-timehitwind.zip", stereo=False, notes="Swosh with fast attack and long fade, 0.53 s."),
    oga("whoosh_2", "wind-hit-time-morph", QW + "qubodup-megaswosh2.wav", conf="medium", file="qubodup-timehitwind.zip", notes="Swosh with immediate attack, 0.59 s."),
    oga("whoosh_3", "wind-hit-time-morph", QW + "qubodup-slomo1.wav", conf="medium", file="qubodup-timehitwind.zip", notes="'slomo' swell: slowly rising air sweep peaking at the end, 0.97 s (reverse-whoosh character)."),
    oga("whoosh_4", "fantasy-sound-effects-tinysized-sfx", TS + "tube-plastic-whoosh-02.wav", conf="medium", file="tinysized.zip", notes="Whoosh of a plastic tube swung through air, 0.4 s; credited author Jean Liu (uploader 'Vehicle')."),
    oga("whoosh_5", "wind-hit-time-morph", QW + "60009__qubodup__swosh_22.flac", conf="medium", file="qubodup-timehitwind.zip", notes="Short swosh, 0.32 s."),
    oga("footstep_single_leather", "fantasy-sound-effects-tinysized-sfx", TS + "boots-leather-step-01.wav", conf="high", file="tinysized.zip", notes="Single leather boot step (extra)."),
    oga("cloth_rustle_3", "fantasy-sound-effects-tinysized-sfx", TS + "floor-creak-01.wav", conf="medium", file="tinysized.zip", notes="Floor creak, 0.65 s (extra; usable as quiet-room board creak)."),
    dict(role="siren_police", src=siren_wail, title="Whelen.ogg (wail cycles spliced)", source_page="", download_url="", author="", license="", confidence="high",
         notes="Whelen emergency siren tones. Source contains Wail (0-4.7 s), a fast two-tone (4.8-8.5 s), then Wail again (8.9-14 s). Two wail cycles taken and spliced with 50 ms crossfades + first cycle repeated -> ~14 s of clean wail (freq 855->1660->855 Hz per ~4.6 s cycle)."),
    dict(role="siren_police_2", src=siren_twotone, title="Whelen.ogg (two-tone segment)", source_page="", download_url="", author="", license="", confidence="medium",
         notes="Fast alternating 860/1620 Hz two-tone (~0.2 s per tone) from Whelen.ogg 4.85-8.45 s; this is the 'piercer/hi-lo' style, not a classic yelp. Only 3.6 s long."),
    dict(role="breath_gasp", src=gasp, title="Breathing into the feed (single inhale cut)", source_page="", download_url="", author="", license="", confidence="low",
         notes="One 0.7 s breath cycle (18.0-18.7 s) cut from the breathing-into-microphone recording; not a true sharp gasp."),
]


SPECS += [
    com("clock_tick", "Clock (tic tac).ogg", "Clock_tic_tac_.ogg", conf="high", start=7.0, end=18.1,
        notes="Wall/analog clock, one tick per second (onsets every 1.00 s, tic-tac alternation); 11 s cut from 18 s file, skipping a disturbance at 5.3 s."),
    com("heartbeat", "Human heart rate.flac", "Human_heart_rate.flac", conf="high", start=10.0, end=22.0,
        notes="Recorded human heartbeat (lub-dub), ~61 bpm, very regular (envelope autocorr 0.79 at 0.98 s); 12 s cut from 72 s file."),
    com("breath_fast", "Breathing into the feed.ogg", "Breathing_into_the_feed.ogg", conf="medium", start=18.0, end=30.0,
        notes="Close-mic breathing 'into the feed' (phone/mic-like, bright hiss ~5-7 kHz), very regular 0.70 s cycle (~86/min); 12 s cut from 166 s file."),
    com("breath_fast_2", "Heavy breathing 3.ogg", "Heavy_breathing_3.ogg", conf="medium", start=20.5, end=31.5,
        notes="'Heavy breathing 3': breaths every ~0.85 s in 20.5-31.5 s; very low-level source (-50 dB RMS) with 50 Hz mains hum present, so peak-normalising lifts the noise floor."),
    com("keyboard_typing_3", "Typing medium speed.ogg", "Typing_medium_speed.ogg", conf="medium", start=8.0, end=20.0,
        notes="Typing at medium speed, 12 s cut; low-level source with 120 Hz hum."),
]


def _patch():
    for sp in SPECS:
        if sp["role"].startswith("siren_police"):
            p = COM["File:Whelen.ogg"]
            sp.update(title="Whelen.ogg", source_page="https://commons.wikimedia.org/wiki/File:Whelen.ogg", download_url=p[2].split("?")[0], author=p[4], license=p[1])
        if sp["role"] == "breath_gasp":
            p = COM["File:Breathing into the feed.ogg"]
            sp.update(title="Breathing into the feed.ogg", source_page="https://commons.wikimedia.org/wiki/File:Breathing_into_the_feed.ogg", download_url=p[2].split("?")[0], author=p[4], license=p[1])


_patch()


def riser(s, e):
    return decode(R + "dl/Phonk_Riser_1_Sample.wav")[int(s * SR):int(e * SR)][::-1].copy()


SPECS += [
    com("elevator_hum", "Hydraulic elevator ride.ogg", "Hydraulic_elevator_ride.ogg", conf="medium", start=15.0, end=30.0, stereo=True,
        notes="'Hydraulic elevator ride': 15-30 s is the steadiest stretch (~95/198 Hz motor/pump hum, 0-2 onsets, -38 dB RMS source level)."),
    com("elevator_hum_2", "Elevator ride.ogg", "Elevator_ride.ogg", conf="low", start=8.0, end=16.0, stereo=True,
        notes="'Elevator ride': low rumble (~35 Hz) with frequent small clanks (6-7 onsets per 2 s) - a moving cabin; 8 s cut."),
    com("amb_office", "Resident air-conditioned out door unit.ogg", "Resident_air-conditioned_out_door_unit.ogg", conf="medium", start=0, end=24, loop=True, stereo=True,
        notes="Outdoor air-conditioner unit recording: steady ~43/86 Hz hum with fan noise (centroid 3 -> 5 kHz drift). 24 s loop-closed."),
    com("amb_stairwell", "Alien machine room air ducts.ogg", "Alien_machine_room_air_ducts.ogg", conf="low", start=0, end=12.4, loop=True, stereo=True,
        src_fn=lambda: xfade_cat(decode(R + "dl/Alien_machine_room_air_ducts.ogg"), decode(R + "dl/Alien_machine_room_air_ducts.ogg"), 1.0),
        notes="Hollow, wide-stereo (corr 0.01) low hum (centroid ~120 Hz) with soft rumbles from a duct/machine room - a reverberant 'big empty space' tone, not a real stairwell. 12.5 s crossfaded x2 and loop-closed."),
    com("amb_night_city_2", "Sunday in the city street noise3.ogg", "Sunday_in_the_city_street_noise3.ogg", conf="low", start=88, end=118, loop=True, stereo=True,
        notes="Sunday city street noise; 88-118 s picked as the section with fewest transients (9-14 onsets/15 s). Daytime city, may contain distant voices/horns."),
    com("car_pass_2", "Cars passing over bridge.ogg", "Cars_passing_over_bridge.ogg", conf="medium", start=2.0, end=13.5,
        notes="Car(s) passing over a bridge: level swells from -28 to -10.7 dB RMS at 8 s and falls back by 12 s; heavy low rumble (~157 Hz)."),
    com("riser_1", "Phonk Riser (1) Sample.wav", "Phonk_Riser_1_Sample.wav", conf="medium", notes="Source is a falling noise/tone sweep (5.6 kHz -> 230 Hz, decaying). Time-reversed 0-3.5 s to make a rising ~3.5 s tension riser ending at its loudest point.",
        src_fn=lambda: riser(0.0, 3.5)),
    com("riser_2", "Phonk Riser (1) Sample.wav", "Phonk_Riser_1_Sample.wav", conf="medium", notes="Same source, time-reversed 1.0-4.0 s (3 s riser, starts mid-sweep).",
        src_fn=lambda: riser(1.0, 4.0)),
]


def _opt(role, title, path, **kw):
    if ("File:" + title) in COM:
        SPECS.append(com(role, title, path, **kw))


_opt("doorbell_3", "Electronic doorbell.ogg", "Electronic_doorbell.ogg", conf="medium", start=0.7, end=5.3, notes="Electronic (buzzer/chime-type) doorbell press.")
_opt("doorbell_4", "Mechanical doorbel.ogg", "Mechanical_doorbel.ogg", conf="medium", start=1.6, end=4.6, notes="Mechanical doorbell (title on Commons: 'Mechanical doorbel').")
_opt("doorbell_5", "Doorbell-classic-dingdong.ogg", "Doorbell-classic-dingdong.ogg", conf="high", start=0.0, end=3.5, notes="Classic ding-dong doorbell.")
_opt("mouse_click_2", "Computer Mouse Click.wav", "Computer_Mouse_Click.wav", conf="high", notes="Computer mouse click.")


_opt("amb_night_city_3", "Two Lane Road in Kelowna at Midnight.flac", "Two_Lane_Road_in_Kelowna_at_Midnight.flac", conf="medium", start=20, end=50, loop=True, stereo=True,
     notes="Commons description: dry two-lane arterial road in Kelowna at midnight, a vehicle passes about once a minute with Doppler, no pedestrians; 26.5 min file. Source is extremely quiet (-77 dB RMS floor, mic-hiss dominated, centroid 6-8 kHz) so after peak-normalising to the car pass the floor sits near -27 dB RMS. 20-50 s window contains one distant pass at ~30-40 s.")
