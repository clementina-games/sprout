#!/usr/bin/env python3
"""Generates every audio asset of SPROUT from code.

Run from anywhere:  python3 tools/gen_music.py

Writes the instruments, the songs and the sound effects as Clementina JSON
assets, and src/gen/music.inc (jingle lengths and the largest compiled song).
All music is original to this project.

Voices in every song: 0 lead, 1 harmony / arpeggio / counter-line, 2 bass,
3 percussion. Sound effects borrow voice 3 during play, so voice 3 only
carries rhythm and uses pan 0.

The compiled sizes come from a port of compileSong in the SDK's
@clementina/assets package (packages/assets/src/audio.ts); sound sizes follow
encodeSoundFile.
"""
import json
import math
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BAR = 16          # every song: 4/4, 4 steps a beat
SPB = 4
SLOT_BYTES = 6144
SOUND_MAX_BYTES = 1024


def write(path, obj):
    full = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w") as f:
        json.dump(obj, f, separators=(",", ":"))
        f.write("\n")


# ---------------------------------------------------------------------------
# Pitches: semitones from C0 (A4 = 57), as the song format counts them.
# ---------------------------------------------------------------------------
NAMES = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}


def n(s):
    base = NAMES[s[0]]
    i = 1
    while s[i] in "#b":
        base += 1 if s[i] == "#" else -1
        i += 1
    return base + 12 * int(s[i:])


def pc_of(s):
    base = NAMES[s[0]]
    for ch in s[1:]:
        base += 1 if ch == "#" else -1
    return base % 12


# ---------------------------------------------------------------------------
# Instruments. wave: WAVEFORM bits, combinable.
# Rates (MIA): attack 0 = 2 ms, 1 = 8, 2 = 16, 3 = 24, 4 = 38 ... ms;
# decay/release 1 = 24 ms, 2 = 48, 3 = 72, 4 = 114, 5 = 168, 6 = 204,
# 7 = 240, 8 = 300 ms. Sustain is a level 0..15.
# ---------------------------------------------------------------------------
# WAVEFORM bits.
SINE, TRI, SAW, PULSE, NOISE = 0x08, 0x10, 0x20, 0x40, 0x80

INSTR = {
    "lead":   dict(wave=PULSE, pulse=96, attack=1, decay=5, sustain=9, release=3, volume=120),
    "chip":   dict(wave=PULSE, pulse=40, attack=0, decay=4, sustain=8, release=2, volume=104),
    "whistle": dict(wave=TRI, pulse=128, attack=2, decay=6, sustain=10, release=4, volume=215),
    "brass":  dict(wave=PULSE, pulse=110, attack=1, decay=5, sustain=10, release=3, volume=150),
    "pluck":  dict(wave=PULSE, pulse=64, attack=0, decay=3, sustain=0, release=2, volume=100),
    "arp":    dict(wave=PULSE, pulse=48, attack=0, decay=3, sustain=4, release=2, volume=78),
    "bell":   dict(wave=SINE, pulse=128, attack=0, decay=6, sustain=2, release=5, volume=150),
    "pad":    dict(wave=TRI, pulse=128, attack=6, decay=8, sustain=10, release=7, volume=140),
    "bass":   dict(wave=TRI, pulse=128, attack=0, decay=4, sustain=10, release=2, volume=240),
    "bassp":  dict(wave=TRI, pulse=128, attack=0, decay=3, sustain=5, release=2, volume=245),
    "kick":   dict(wave=TRI, pulse=128, attack=0, decay=3, sustain=0, release=1, volume=255),
    "snare":  dict(wave=NOISE, pulse=128, attack=0, decay=2, sustain=0, release=2, volume=120),
    "ghost":  dict(wave=NOISE, pulse=128, attack=0, decay=2, sustain=0, release=2, volume=70),
    "hat":    dict(wave=NOISE, pulse=128, attack=0, decay=2, sustain=0, release=2, volume=48),
    "ohat":   dict(wave=NOISE, pulse=128, attack=0, decay=4, sustain=0, release=3, volume=48),
}
for name, v in INSTR.items():
    write("assets/instruments/%s.instrument.json" % name,
          dict(format="clementina-instrument", version=2, id="instrument:" + name,
               name=name.capitalize(), **v))

RELEASE_MS = [6, 24, 48, 72, 114, 168, 204, 240, 300, 750, 1500, 2400, 3000, 9000, 15000, 24000]


# ---------------------------------------------------------------------------
# Notation. A part is text: tokens "C5:4" (pitch : steps), "r:2" (rest);
# the duration may be left out to repeat the previous one; "^" before a note
# makes it legato (a TIE: new pitch, no new attack); "|" checks a bar line.
# ---------------------------------------------------------------------------
def parse(text):
    out, dur, total = [], None, 0
    for tok in text.split():
        if tok == "|":
            assert total % BAR == 0, "bar line at step %d in: %s" % (total, text[:70])
            continue
        legato = tok.startswith("^")
        tok = tok.lstrip("^")
        if ":" in tok:
            name, d = tok.split(":")
            dur = int(d)
        else:
            name = tok
        out.append((None if name == "r" else n(name), dur, legato))
        total += dur
    return out


class Voice:
    def __init__(self, pan=0):
        self.pan = pan
        self.notes = []
        self.step = 0

    def note(self, pitch, length, instr, legato=False):
        if pitch is not None:
            assert 0 <= pitch <= 95, pitch
            nt = {"step": self.step, "length": length, "pitch": pitch, "instrumentId": "instrument:" + instr}
            if legato:
                nt["legato"] = True
            self.notes.append(nt)
        self.step += length

    def add(self, text, instr, tr=0):
        for p, d, leg in parse(text):
            self.note(None if p is None else p + tr, d, instr, leg)

    def rest(self, steps):
        self.step += steps

    def asset(self):
        return {"pan": self.pan, "notes": self.notes}


QUALITIES = [("maj7", [0, 4, 7, 11]), ("m7b5", [0, 3, 6, 10]), ("m7", [0, 3, 7, 10]), ("dim", [0, 3, 6]),
             ("sus4", [0, 5, 7]), ("sus2", [0, 2, 7]), ("m", [0, 3, 7]),
             ("7", [0, 4, 7, 10]), ("5", [0, 7]), ("", [0, 4, 7])]


def chord(name):
    bass = None
    if "/" in name:
        name, bass = name.split("/")
    i = 1
    while i < len(name) and name[i] in "#b":
        i += 1
    root = pc_of(name[:i])
    rest = name[i:]
    for q, iv in QUALITIES:
        if rest == q:
            pcs = [(root + x) % 12 for x in iv]
            return root, pcs, (pc_of(bass) if bass else root), iv
    raise ValueError(name)


def near(pc, center):
    return center - 6 + ((pc - (center - 6)) % 12)


def voiced(name, center):
    _, pcs, _, _ = chord(name)
    return sorted(near(pc, center) for pc in pcs)


def prog(text, tr=0):
    """'C:16 G/B:8 Am:8' -> [(name, steps)]; '|' checks bars."""
    out, total = [], 0
    for tok in text.split():
        if tok == "|":
            assert total % BAR == 0, "progression bar line at %d" % total
            continue
        name, d = tok.split(":")
        out.append((name, int(d)))
        total += int(d)
    return out


def arp(voice, chords, pattern, rate, instr, center, hold=False):
    """Chord tones near center, one per `rate` steps, picked by pattern
    (index k >= tones wraps up an octave; None is silence, or with hold the
    previous note carries on). The pattern runs on the song's clock."""
    for name, steps in chords:
        tones = voiced(name, center)
        end = voice.step + steps
        while voice.step < end:
            k = pattern[(voice.step // rate) % len(pattern)]
            ln = min(rate, end - voice.step)
            if k is None:
                voice.rest(ln)
                continue
            if hold:
                while voice.step + ln < end and pattern[((voice.step + ln) // rate) % len(pattern)] is None:
                    ln += min(rate, end - voice.step - ln)
            pitch = tones[k % len(tones)] + 12 * (k // len(tones))
            voice.note(pitch, ln, instr)


def guide(voice, chords, rate, instr, start):
    """A counter-line of held chord tones: at each chord the tone nearest the
    one before (a common tone stays), struck again every `rate` steps."""
    prev = start
    for name, steps in chords:
        _, pcs, _, _ = chord(name)
        cands = [near(pc, prev) for pc in pcs]
        prev = min(cands, key=lambda p: (abs(p - prev), p))
        left = steps
        while left > 0:
            ln = min(rate, left)
            voice.note(prev, ln, instr)
            left -= ln


def bassline(voice, chords, pattern, instr, low=28):
    """pattern: [(degree, steps)], restarting at each chord. Degrees: R root,
    O octave, 5 fifth, 3 third, 7 seventh, L5 fifth below, r rest. The root
    sits in [low, low+11]; a slash chord's bass replaces R."""
    for name, steps in chords:
        root, pcs, bass_pc, iv = chord(name)
        r = low + ((bass_pc - low) % 12)
        rr = low + ((root - low) % 12)
        third = rr + (iv[1] if len(iv) > 2 else 4)
        fifth = rr + (6 if iv[:3] == [0, 3, 6] else 7)
        seventh = rr + (iv[3] if len(iv) > 3 and iv[3] > 7 else 10)
        deg = {"R": r, "O": r + 12, "5": fifth, "3": third, "7": seventh, "L5": fifth - 12, "O5": fifth + 12}
        used = 0
        while used < steps:
            for d, ln in pattern:
                if used >= steps:
                    break
                ln = min(ln, steps - used)
                if d == "r":
                    voice.rest(ln)
                else:
                    voice.note(deg[d], ln, instr)
                used += ln


# Drum kit: char -> (instrument, pitch).
KIT = {
    "k": ("kick", 31), "t": ("kick", 43), "T": ("kick", 36),
    "s": ("snare", 40), "g": ("ghost", 38), "h": ("hat", 47), "x": ("hat", 34), "o": ("ohat", 47),
}


def drums(voice, bars):
    """bars: 16-char strings, one char a step: a hit, or '.' to let the last
    hit ring (the kit's sustain is 0, so the track needs no rests)."""
    for b in bars:
        assert len(b) % BAR == 0 or len(bars) == 1, b
    text = "".join(bars)
    start = voice.step
    hits = [(i, c) for i, c in enumerate(text) if c != "."]
    if hits[0][0] > 0:
        voice.rest(hits[0][0])
    for j, (i, c) in enumerate(hits):
        end = hits[j + 1][0] if j + 1 < len(hits) else len(text)
        instr, pitch = KIT[c]
        voice.step = start + i
        voice.note(pitch, end - i, instr)
    voice.step = start + len(text)


# ---------------------------------------------------------------------------
# Song compiler size: a port of compileSong (SDK packages/assets/src/audio.ts).
# ---------------------------------------------------------------------------
TICKS = 24000
OP_END, OP_NOTE, OP_REST, OP_WAVE, OP_ADSR, OP_PAN, OP_VOL, OP_PULSE, OP_JUMP, OP_TIE = range(10)


def js_round(x):
    return int(math.floor(x + 0.5))


def note_freq(p):
    return min(65535, max(0, js_round(440 * 2 ** ((p - 57) / 12) * 16)))


def compile_song(s):
    at = lambda step: js_round(step * TICKS * 60 / (s["bpm"] * s["stepsPerBeat"]))
    length, loop = s["length"], s.get("loopStart")
    tracks = []
    for v in s["voices"]:
        if not v["notes"]:
            tracks.append(b"")
            continue
        segs, cur = [], 0
        for nt in v["notes"]:
            if nt["step"] > cur:
                segs.append([cur, nt["step"], None, False])
            segs.append([nt["step"], nt["step"] + nt["length"], nt, False])
            cur = nt["step"] + nt["length"]
        if cur < length:
            segs.append([cur, length, None, False])
        loop_seg = 0
        if loop is not None:
            for k, sg in enumerate(segs):
                if sg[0] < loop < sg[1]:
                    segs[k:k + 1] = [[sg[0], loop, sg[2], sg[3]], [loop, sg[1], sg[2], True]]
                    break
            loop_seg = next(k for k, sg in enumerate(segs) if sg[0] >= loop)
        out = [OP_PAN, v["pan"] & 255]
        state, gate, loop_off = {}, False, None

        def timed(op, samples, freq=0):
            while samples > 0:
                out.append(op)
                if op != OP_REST:
                    out.extend([freq & 255, freq >> 8])
                d = min(samples, 0xFFFFFF)
                out.extend([d & 255, (d >> 8) & 255, (d >> 16) & 255])
                samples -= 0xFFFFFF
                if op == OP_NOTE:
                    op = OP_TIE

        for k, (a, b, nt, cont) in enumerate(segs):
            if loop is not None and k == loop_seg:
                loop_off = len(out)
                state, gate = {}, None
            samples = at(b) - at(a)
            if nt is None:
                timed(OP_REST, samples)
                gate = False
                continue
            ins = INSTR[nt["instrumentId"].split(":")[1]]
            tie = (cont or nt.get("legato", False)) and gate is not False
            for key, op, vals in (("wave", OP_WAVE, [ins["wave"]]),
                                  ("adsr", OP_ADSR, [ins["attack"] << 4 | ins["decay"], ins["sustain"] << 4 | ins["release"]]),
                                  ("pulse", OP_PULSE, [ins["pulse"]]), ("volume", OP_VOL, [ins["volume"]])):
                val = tuple(vals)
                if state.get(key) == val:
                    continue
                state[key] = val
                out.append(op)
                out.extend(vals)
            timed(OP_TIE if tie else OP_NOTE, samples, note_freq(nt["pitch"]))
            gate = True
        if loop_off is not None:
            out.append(OP_JUMP)
            rel = (loop_off - (len(out) + 3)) & 0xFFFFFF
            out.extend([rel & 255, (rel >> 8) & 255, (rel >> 16) & 255])
        else:
            out.append(OP_END)
        tracks.append(bytes(out))
    return tracks


# ---------------------------------------------------------------------------
# A check of the note lists: lead and harmony notes on a beat that last a
# beat or more should be chord tones (or a 9th); lead against harmony should
# not hold a minor 2nd / major 7th / tritone together on a beat.
# ---------------------------------------------------------------------------
WARNINGS = []


def check(ident, voices, chords):
    timeline = []
    for name, steps in chords:
        timeline += [chord(name)[1]] * steps
    for vi in (0, 1):
        for nt in voices[vi].notes:
            st = nt["step"]
            if st >= len(timeline) or st % 4 or nt["length"] < 4:
                continue
            pcs = timeline[st]
            pc = nt["pitch"] % 12
            ok = pc in pcs or (pc - pcs[0]) % 12 == 2
            if not ok:
                WARNINGS.append("%s v%d step %d (bar %d): pitch %d not in chord %s" % (
                    ident, vi, st, st // BAR, nt["pitch"], pcs))

    def sounding(v, step):
        for nt in v.notes:
            if nt["step"] <= step < nt["step"] + nt["length"]:
                return nt["pitch"]
        return None
    for step in range(0, voices[0].step, 4):
        a, b = sounding(voices[0], step), sounding(voices[1], step)
        if a is not None and b is not None and abs(a - b) % 12 in (1, 11, 6):
            WARNINGS.append("%s step %d (bar %d): lead %d vs harmony %d" % (ident, step, step // BAR, a, b))


SONGS = {}


def song(ident, name, bpm, voices, chords, loop=None):
    length = voices[0].step
    for i, v in enumerate(voices):
        assert v.step == length, (ident, i, v.step, length)
    assert len(voices) == 4 and all(v.notes for v in voices), ident
    assert sum(s for _, s in chords) == length, (ident, sum(s for _, s in chords), length)
    assert voices[3].pan == 0
    assert all(nt["instrumentId"].split(":")[1] in ("kick", "snare", "ghost", "hat", "ohat")
               for nt in voices[3].notes), ident
    check(ident, voices, chords)
    s = {"format": "clementina-song", "version": 1, "id": "song:" + ident, "name": name, "bpm": bpm,
         "stepsPerBeat": SPB, "beatsPerBar": 4, "length": length,
         "voices": [v.asset() for v in voices]}
    if loop is not None:
        s["loopStart"] = loop
    write("assets/songs/%s.song.json" % ident, s)
    tracks = compile_song(s)
    size = sum(len(t) for t in tracks)
    seconds = length * 60.0 / (bpm * SPB)
    rel = max(RELEASE_MS[INSTR[nt["instrumentId"].split(":")[1]]["release"]]
              for v in s["voices"] for nt in v["notes"])
    SONGS[ident] = dict(name=name, bpm=bpm, steps=length, seconds=seconds, loop=loop,
                        loop_seconds=(length - loop) * 60.0 / (bpm * SPB) if loop is not None else None,
                        bytes=size, tracks=[len(t) for t in tracks], release_ms=rel)


def four():
    """lead (left), harmony (right), bass (centre), percussion (centre)."""
    return Voice(-16), Voice(20), Voice(0), Voice(0)


def J(*bars):
    return " | ".join(bars) + " |"


# ===========================================================================
# TITLE - C major, 132 bpm. Intro 2, A 8, B 8; loops to A.
# ===========================================================================
TITLE_A = J("E5:2 G5:2 C6:3 B5:1 A5:2 G5:2 E5:4", "A5:2 C6:2 E6:4 D6:2 C6:2 A5:4",
            "F5:2 A5:2 C6:3 A5:1 F5:2 A5:2 C6:4", "B5:3 A5:1 G5:2 F5:2 D5:8",
            "E5:2 G5:2 C6:3 D6:1 E6:2 D6:2 C6:4", "C6:2 B5:2 A5:3 G5:1 A5:2 C6:2 E6:4",
            "F6:3 E6:1 D6:2 C6:2 B5:3 C6:1 D6:4", "C6:12 r:4")
TITLE_PA = "C:16 | Am:16 | F:16 | G:16 | C:16 | Am:16 | Dm7:8 G:8 | C:16"
TITLE_B = J("A5:4 C6:4 F6:6 E6:2", "D6:4 B5:4 G5:6 A5:2", "B5:4 E6:4 G6:6 E6:2", "A5:4 C6:4 E6:8",
            "F6:3 E6:1 D6:2 A5:2 F5:4 A5:4", "G5:3 A5:1 B5:2 D6:2 G6:8", "G#5:4 B5:4 D6:4 E6:4",
            "F6:4 D6:4 B5:4 G5:4")
TITLE_PB = "F:16 | G:16 | Em:16 | Am:16 | Dm:16 | G:16 | E7:16 | G7:16"


def title():
    m, h, b, d = four()
    I = "C:16 | G:16"
    m.add("r:16 | G5:2 G5:2 G5:2 A5:2 B5:2 D6:2 G5:4 |", "brass")
    m.add(TITLE_A, "brass")
    m.add(TITLE_B, "brass")
    arp(h, prog(I), [0, None, 2, None], 2, "pluck", 60)
    arp(h, prog(TITLE_PA), [None, 0, 1, 2], 2, "pluck", 62)
    arp(h, prog(TITLE_PB), [0, 1, 2, 3, 2, 1, 2, 1], 2, "arp", 62)
    bassline(b, prog(I), [("R", 4)], "bass", low=24)
    bassline(b, prog(TITLE_PA), [("R", 4), ("5", 2), ("O", 2)], "bassp", low=24)
    bassline(b, prog(TITLE_PB), [("R", 6), ("R", 2), ("5", 4), ("O", 4)], "bass", low=24)
    bounce, fill = "k.h.s.h.k.hks.h.", "k.h.s.h.k.s.ssss"
    drums(d, ["k...k...k...ssss", "k.k.s.k.k.s.ssss"])
    drums(d, [bounce] * 7 + [fill])
    drums(d, ["k...s...k.k.s..."] * 3 + ["k...s...k.s.ssss"] + ["k...s...k.k.s..."] * 3 + ["s.s.s.s.ssssssss"])
    song("title", "Title", 132, [m, h, b, d], prog(I + " | " + TITLE_PA + " | " + TITLE_PB), loop=2 * BAR)


# ===========================================================================
# WORLD 1 MEADOW - F major skipping tune, 144 bpm. A 8, B 8, A 8; loops.
# ===========================================================================
def world1():
    m, h, b, d = four()
    A = "F:16 | Bb:16 | F:16 | C:16 | F:16 | Bb:16 | Gm:8 C:8 | F:16"
    B = "Dm:16 | Bb:16 | F:16 | C:16 | Dm:16 | Bb:16 | Gm:16 | C:16"
    melA = J("C5:3 F5:1 A5:3 F5:1 C6:4 A5:4", "D6:3 C6:1 Bb5:3 A5:1 Bb5:4 F5:4",
             "A5:3 G5:1 F5:3 A5:1 C6:3 F6:1 C6:4", "G5:3 A5:1 Bb5:3 A5:1 G5:8",
             "C5:3 F5:1 A5:3 F5:1 C6:4 F6:4", "D6:3 F6:1 D6:3 Bb5:1 F5:4 D6:4",
             "Bb5:3 A5:1 G5:3 F5:1 E5:3 F5:1 G5:4", "F5:12 r:4")
    melB = J("A5:4 D6:4 F6:4 E6:2 D6:2", "D6:4 Bb5:4 F5:6 G5:2", "A5:4 C6:4 F6:6 E6:2", "E6:4 C6:4 G5:8",
             "F5:2 A5:2 D6:2 F6:2 E6:2 D6:2 A5:4", "Bb5:2 D6:2 F6:4 D6:4 Bb5:4",
             "G5:3 A5:1 Bb5:3 C6:1 D6:4 G6:4", "E6:4 C6:4 G5:4 E5:4")
    m.add(melA, "lead")
    m.add(melB, "lead")
    m.add(melA, "lead")
    arp(h, prog(A), [None, 1, None, 2], 2, "pluck", 62)
    guide(h, prog(B), 8, "pad", 65)
    arp(h, prog(A), [0, 1, 2, 1], 2, "pluck", 62)
    for P in (A, B, A):
        bassline(b, prog(P), [("R", 4), ("5", 4)], "bassp", low=29)
    skip, fill = "k.h.s.hhk.h.s.h.", "k.h.s.hhk.s.ssss"
    for _ in range(3):
        drums(d, [skip] * 7 + [fill])
    song("world1", "World1", 144, [m, h, b, d], prog(A + " | " + B + " | " + A), loop=0)


# ===========================================================================
# WORLD 2 ORCHARD - G major folk lilt (3+3+2), 120 bpm. A 8, B 8, A 8.
# ===========================================================================
def world2():
    m, h, b, d = four()
    A = "G:16 | C:16 | D:16 | G:16 | Em:16 | C:16 | D:16 | G:16"
    B = "Am:16 | D:16 | G:16 | Em:16 | Am:16 | D:16 | C:16 | D:16"
    melA = J("D5:3 G5:3 B5:2 D6:3 B5:3 G5:2", "E6:3 D6:3 C6:2 G5:8", "F#5:3 A5:3 D6:2 C6:3 B5:3 A5:2",
             "B5:3 A5:3 G5:2 D5:8", "E5:3 G5:3 B5:2 E6:3 D6:3 B5:2", "C6:3 E6:3 G6:2 E6:8",
             "D6:3 C6:3 A5:2 F#5:3 G5:3 A5:2", "G5:16")
    melB = J("A5:4 C6:4 E6:4 C6:4", "D6:6 C6:2 A5:8", "B5:4 D6:4 G6:4 D6:4", "E6:6 D6:2 B5:8",
             "C6:3 B5:3 A5:2 E5:3 A5:3 C6:2", "D6:3 E6:3 F#6:2 A6:8", "G6:3 E6:3 C6:2 E6:3 D6:3 C6:2",
             "A5:8 F#5:4 D5:4")
    m.add(melA, "whistle")
    m.add(melB, "whistle")
    m.add(melA, "whistle")
    arp(h, prog(A), [0, None, None, 1, None, None, 2, None], 2, "pluck", 60)
    arp(h, prog(B), [0, 1, 2, 0, 1, 2, 3, 2], 2, "arp", 62)
    arp(h, prog(A), [0, None, None, 1, None, None, 2, None], 2, "pluck", 60)
    for P in (A, B, A):
        bassline(b, prog(P), [("R", 6), ("5", 6), ("O", 4)], "bass", low=26)
    lilt, fill = "k..h.hs.k..h.hs.", "k..h.hs.k.s.ssss"
    for _ in range(3):
        drums(d, [lilt] * 7 + [fill])
    song("world2", "World2", 120, [m, h, b, d], prog(A + " | " + B + " | " + A), loop=0)


# ===========================================================================
# WORLD 3 BURROW - D minor sneak, 112 bpm. A 8, B 8, A 8.
# ===========================================================================
def world3():
    m, h, b, d = four()
    A = "Dm:16 | Dm:16 | C:16 | Dm:16 | Bb:16 | C:16 | Am:16 | Dm:16"
    B = "Gm:16 | Dm:16 | Gm:16 | A:16 | Gm:16 | Dm:16 | Bb:16 | A7:16"
    melA = J("D5:2 r:2 F5:2 r:2 A5:2 G5:2 F5:2 E5:2", "D5:2 r:2 A4:2 r:2 D5:6 r:2",
             "E5:2 r:2 G5:2 r:2 C6:2 Bb5:2 A5:2 G5:2", "A5:6 r:2 F5:2 E5:2 D5:4",
             "F5:2 r:2 Bb5:2 r:2 D6:2 C6:2 Bb5:2 A5:2", "G5:2 r:2 C6:2 r:2 E6:6 r:2",
             "E6:2 D6:2 C6:2 A5:2 E5:4 C6:4", "D6:8 r:8")
    melB = J("G5:4 Bb5:4 D6:6 C6:2", "A5:4 F5:4 D5:8", "G5:4 Bb5:4 D6:4 G6:4", "E6:8 C#6:4 A5:4",
             "Bb5:4 D6:4 G6:6 F6:2", "F6:4 D6:4 A5:8", "Bb5:4 D6:4 F6:4 D6:4", "C#6:4 E6:4 G6:4 E6:4")
    m.add(melA, "chip")
    m.add(melB, "lead")
    m.add(melA, "chip")
    guide(h, prog(A), 4, "pluck", 57)
    guide(h, prog(B), 8, "pad", 62)
    guide(h, prog(A), 4, "pluck", 57)
    for P in (A, B, A):
        bassline(b, prog(P), [("R", 2), ("r", 2), ("R", 2), ("O", 2), ("r", 2), ("5", 2), ("3", 2), ("5", 2)],
                 "bassp", low=26)
    sneak, fill = "k..gs..gk.k.s..g", "k..gs..gk.s.s.ss"
    for _ in range(3):
        drums(d, [sneak] * 7 + [fill])
    song("world3", "World3", 112, [m, h, b, d], prog(A + " | " + B + " | " + A), loop=0)


# ===========================================================================
# WORLD 4 CANOPY - A minor night, 100 bpm, bell arpeggios. A 8, B 8, A 8.
# ===========================================================================
def world4():
    m, h, b, d = four()
    A = "Am:16 | F:16 | C:16 | G:16 | Am:16 | F:16 | Dm:16 | E:16"
    B = "F:16 | G:16 | Em:16 | Am:16 | F:16 | G:16 | E:16 | E7:16"
    melA = J("E5:6 A5:2 C6:8", "A5:6 G5:2 F5:8", "G5:6 C6:2 E6:8", "D6:6 C6:2 B5:8",
             "C6:6 B5:2 A5:4 E5:4", "F5:6 A5:2 C6:4 F6:4", "F6:4 E6:4 D6:4 A5:4", "G#5:8 B5:4 E5:4")
    melB = J("C6:4 F6:4 A6:8", "G6:4 D6:4 B5:8", "B5:4 E6:4 G6:8", "E6:4 C6:4 A5:8",
             "A5:4 C6:4 F6:4 C6:4", "B5:4 D6:4 G6:4 D6:4", "E6:8 G#6:8", "D6:8 B5:8")
    m.add(melA, "whistle")
    m.add(melB, "whistle")
    m.add(melA, "whistle")
    for P in (A, B, A):
        arp(h, prog(P), [0, 1, 2, 3, 4, 3, 2, 1], 2, "bell", 60)
    for P in (A, B, A):
        bassline(b, prog(P), [("R", 8), ("5", 4), ("O", 4)], "bass", low=28)
    soft, fill = "k...h...k.h.h...", "k...h...k.h.s.s."
    for _ in range(3):
        drums(d, [soft] * 7 + [fill])
    song("world4", "World4", 100, [m, h, b, d], prog(A + " | " + B + " | " + A), loop=0)


# ===========================================================================
# WORLD 5 FROST - E minor, crisp, 128 bpm. A 8, B 8, A 8.
# ===========================================================================
def world5():
    m, h, b, d = four()
    A = "Em:16 | C:16 | G:16 | D:16 | Em:16 | C:16 | Am:8 B7:8 | Em:16"
    B = "C:16 | D:16 | Bm:16 | Em:16 | C:16 | D:16 | B7:16 | B7:16"
    melA = J("B5:2 E6:2 G6:2 E6:2 B5:4 G5:4", "C6:2 E6:2 G6:2 E6:2 C6:4 G5:4", "D6:2 G6:2 B6:2 G6:2 D6:4 B5:4",
             "A5:2 D6:2 F#6:2 D6:2 A5:8", "G5:4 B5:4 E6:6 D6:2", "E6:4 C6:4 G5:6 A5:2",
             "C6:4 A5:4 B5:4 D#6:4", "E6:12 r:4")
    melB = J("G6:6 E6:2 C6:8", "F#6:6 D6:2 A5:8", "B5:4 D6:4 F#6:8", "G6:4 E6:4 B5:8",
             "C6:4 E6:4 G6:4 E6:4", "D6:4 F#6:4 A6:4 F#6:4", "D#6:4 F#6:4 A6:4 F#6:4", "B6:8 F#6:4 D#6:4")
    m.add(melA, "chip")
    m.add(melB, "chip")
    m.add(melA, "chip")
    guide(h, prog(A), 8, "pad", 64)
    arp(h, prog(B), [0, 1, 2, 1], 2, "bell", 62)
    guide(h, prog(A), 8, "pad", 64)
    for P in (A, B, A):
        bassline(b, prog(P), [("R", 2), ("O", 2)], "bassp", low=28)
    crisp, fill = "k.hhs.hhk.hhs.hh", "k.hhs.hhk.s.ssss"
    for _ in range(3):
        drums(d, [crisp] * 7 + [fill])
    song("world5", "World5", 128, [m, h, b, d], prog(A + " | " + B + " | " + A), loop=0)


# ===========================================================================
# ENDING - the title theme as a hymn, then a bright coda. 112 bpm, loops.
# ===========================================================================
def ending():
    m, h, b, d = four()
    B2 = "F:16 | C:16 | Am:16 | Em:16 | F:16 | C:16 | Dm:8 G:8 | C:16"
    m.add(TITLE_A, "brass")
    m.add(J("A5:4 C6:4 F6:8", "G6:4 E6:4 C6:8", "C6:4 E6:4 A6:8", "G6:4 E6:4 B5:8",
            "A5:4 C6:4 F6:4 A6:4", "G6:4 E6:4 C6:4 E6:4", "F6:4 D6:4 B5:4 D6:4", "C6:12 r:4"), "brass")
    arp(h, prog(TITLE_PA), [0, 1, 2, 3, 2, 1, 2, 1], 2, "arp", 60)
    guide(h, prog(B2), 4, "pad", 64)
    bassline(b, prog(TITLE_PA), [("R", 4), ("O", 2), ("R", 2)], "bass", low=24)
    bassline(b, prog(B2), [("R", 8), ("5", 4), ("O", 4)], "bass", low=24)
    main, fill = "k.h.s.h.k.hks.h.", "k.h.s.h.k.s.ssss"
    hymn = "k...h...s...h.h."
    drums(d, [main] * 7 + [fill])
    drums(d, [hymn] * 7 + ["k.s.s.s.ssssssss"])
    song("ending", "Ending", 112, [m, h, b, d], prog(TITLE_PA + " | " + B2), loop=0)


# ===========================================================================
# Jingles (no loop)
# ===========================================================================
def jingles():
    # START: 140 bpm, 2 bars
    m, h, b, d = four()
    m.add("G5:2 C6:2 E6:2 G6:2 E6:2 C6:2 D6:4 | E6:2 G6:2 C7:12", "brass")
    h.add("E5:4 G5:4 B5:4 B5:4 | C6:16", "pluck")
    b.add("C3:4 E3:4 G2:4 B2:4 | C3:16", "bass")
    drums(d, ["k...s...k.k.s.ss", "k.s.s.s.k......."])
    song("start", "Start", 140, [m, h, b, d], prog("C:8 G:8 | C:16"))

    # CLEAR: 150 bpm, 2 bars
    m, h, b, d = four()
    m.add("C6:2 A5:2 F5:2 A5:2 C6:2 F6:2 A6:4 | G6:2 A6:2 Bb6:2 G6:2 A6:8", "brass")
    h.add("F5:4 A5:4 C6:4 F6:4 | E6:4 E6:4 F6:8", "pluck")
    b.add("F2:4 C3:4 A2:4 F2:4 | C3:4 C2:4 F2:8", "bassp")
    drums(d, ["k.h.s.h.k.h.s.h.", "k.s.k.s.k......."])
    song("clear", "Clear", 150, [m, h, b, d], prog("F:16 | C:8 F:8"))

    # MISS: 110 bpm, 24 steps, falling
    m, h, b, d = four()
    m.add("B5:2 A#5:2 A5:2 G#5:2 G5:4 r:2 D5:2 G4:8", "chip")
    h.add("D5:8 Bb4:8 G4:8", "pad")
    b.add("G2:8 G2:8 G1:8", "bass")
    drums(d, ["k...k...T...k..."[:16] + "........"])
    song("miss", "Miss", 110, [m, h, b, d], prog("G:8 Gm:8 Gm:8"))

    # GAMEOVER: 80 bpm, 2 bars
    m, h, b, d = four()
    m.add("E5:4 C5:4 A4:4 B4:2 C5:2 | B4:4 G#4:4 A4:8", "lead")
    h.add("C5:8 A4:8 | G#4:8 E4:8", "pad")
    b.add("A2:8 F2:8 | E2:8 A1:8", "bass")
    drums(d, ["k.......T...T...", "k.......k......."])
    song("gameover", "GameOver", 80, [m, h, b, d], prog("Am:8 F:8 | E:8 Am:8"))


title()
world1()
world2()
world3()
world4()
world5()
ending()
jingles()


# ---------------------------------------------------------------------------
# Sound effects (60 frames a second). freq is Hz x 16. They play on voice 3,
# with sustain 15 so each frame's volume is the level.
# ---------------------------------------------------------------------------
def hz(f):
    return min(65535, max(1, int(round(f * 16))))


def fr(f, vol=160, wave=PULSE, pulse=128, gate=True):
    # Noise takes 16 new values a cycle; its f is how many it takes a second.
    freq = round(hz(f) / 16) if wave & NOISE else hz(f)
    return {"freq": freq, "volume": max(0, min(255, int(vol))), "pulse": pulse, "wave": wave, "gate": gate}


def note_hz(name):
    return 440 * 2 ** ((n(name) - 57) / 12)


def jump():
    return [fr(300 * 1.17 ** i, 150 - 10 * i, PULSE, 64) for i in range(8)]


def spring():
    out = []
    for i in range(18):
        f = 180 * 1.09 ** i * (1.0 + 0.18 * math.sin(i * 1.9))
        out.append(fr(f, 170 - 7 * i, TRI))
    return out


def stomp():
    return [fr(220, 220, NOISE), fr(160, 190, NOISE), fr(520, 160, PULSE, 96), fr(780, 140, PULSE, 96), fr(1040, 110, PULSE, 96),
            fr(1040, 60, PULSE, 96)]


def berry():
    return [fr(note_hz("E6"), 150, PULSE, 48)] * 3 + [fr(note_hz("B6"), 150 - 15 * i, PULSE, 48) for i in range(7)]


def gem():
    out = []
    for p in ["C6", "E6", "G6", "C7", "E7", "G7"]:
        out += [fr(note_hz(p), 140, SINE)] * 3
    out += [fr(note_hz("C7"), 140 - 14 * i, SINE) for i in range(10)]
    return out


def door():
    out = []
    for p in ["G5", "C6", "E6", "G6", "C7"]:
        out += [fr(note_hz(p), 150, PULSE, 96)] * 5
    out += [fr(note_hz("G6") * (1.0 if i % 2 == 0 else 1.335), 140 - 9 * i, PULSE, 96) for i in range(14)]
    return out


def crumble():
    fs = [900, 400, 700, 300, 560, 240, 420, 200]
    return [fr(f, 200 * (1 - i / len(fs)) + 20, NOISE) for i, f in enumerate(fs)]


def life():
    out = []
    for p in ["C6", "E6", "G6", "C7", "E7", "G7"]:
        out += [fr(note_hz(p), 155, PULSE, 96)] * 4
    for i in range(10):
        out.append(fr(note_hz("C8" if i % 2 == 0 else "G7"), 150 - 11 * i, PULSE, 96))
    return out


SFX = {
    "jump": jump(),
    "spring": spring(),
    "stomp": stomp(),
    "berry": berry(),
    "gem": gem(),
    "door": door(),
    "crumble": crumble(),
    "life": life(),
    "pause": [fr(note_hz("A5"), 140, PULSE, 64)] * 5 + [fr(note_hz("A5"), 0, PULSE, 64, False)] * 3
             + [fr(note_hz("E6"), 140, PULSE, 64)] * 8,
    "select": [fr(1175, 120, PULSE, 64)] * 3 + [fr(1568, 110, PULSE, 64)] * 3,
    "tick": [fr(2093, 130, PULSE, 48), fr(2093, 70, PULSE, 48)],
}
SFX_INFO = {}
for name, frames in SFX.items():
    snd = {"format": "clementina-sound", "version": 2, "id": "sound:" + name,
           "name": name.capitalize(),
           "attack": 0, "decay": 0, "sustain": 15, "release": 1, "pan": 0, "frames": frames}
    write("assets/sounds/%s.sound.json" % name, snd)
    size, prev = 0, None
    for f in frames:
        w = 0
        if prev is None or prev["freq"] != f["freq"]:
            w += 2
        if prev is None or prev["pulse"] != f["pulse"]:
            w += 1
        if prev is None:
            w += 3
        if prev is None or prev["wave"] != f["wave"]:
            w += 1
        if prev is None or prev["volume"] != f["volume"]:
            w += 1
        if prev is None or prev["gate"] != f["gate"]:
            w += 1
        size += 1 + 2 * w
        prev = f
    size += 3 if prev["gate"] else 1
    assert size < SOUND_MAX_BYTES, (name, size)
    SFX_INFO[name] = (size, len(frames) + 1)


def jingle_frames(ident):
    s = SONGS[ident]
    return int(math.ceil(s["seconds"] * 60 + s["release_ms"] * 60 / 1000.0 - 1e-9))


lines = ["; Generated by tools/gen_music.py. Do not edit.",
         "",
         "; Jingle lengths in 60 Hz frames: the song plus its release tail.",
         "JINGLE_START_FRAMES = %d" % jingle_frames("start"),
         "JINGLE_CLEAR_FRAMES = %d" % jingle_frames("clear"),
         "JINGLE_MISS_FRAMES = %d" % jingle_frames("miss"),
         "JINGLE_GAMEOVER_FRAMES = %d" % jingle_frames("gameover"),
         "",
         "; Sound effect lengths in frames (the entry that releases the gate included).",
         ]
for name, (size, entries) in SFX_INFO.items():
    lines.append("SFX_LEN_%s = %d" % (name.upper(), entries))
lines += ["",
          "; Largest compiled song (all four voice tracks), bytes; each fits a %d-byte slot." % SLOT_BYTES,
          "SONG_MAX_BYTES = %d" % max(s["bytes"] for s in SONGS.values()),
          ""]
for ident, s in SONGS.items():
    lines.append("; %-8s %5d bytes (voices %s), %.1f s" % (s["name"], s["bytes"], "/".join(map(str, s["tracks"])),
                                                         s["seconds"]))
os.makedirs(os.path.join(ROOT, "src/gen"), exist_ok=True)
with open(os.path.join(ROOT, "src/gen/music.inc"), "w") as f:
    f.write("\n".join(lines) + "\n")

for ident, s in SONGS.items():
    print("%-9s %3d bpm %5d steps %5.1f s loop=%-4s %5d bytes %s" % (
        ident, s["bpm"], s["steps"], s["seconds"], s["loop"], s["bytes"], s["tracks"]))
for name, (size, entries) in SFX_INFO.items():
    print("sfx %-8s %4d bytes %3d frames (%.3f s)" % (name, size, entries, entries / 60.0))
for w in WARNINGS:
    print("warning:", w, file=sys.stderr)
for ident, s in SONGS.items():
    assert s["bytes"] <= SLOT_BYTES, "%s compiles to %d bytes, over the %d-byte slot" % (ident, s["bytes"], SLOT_BYTES)
