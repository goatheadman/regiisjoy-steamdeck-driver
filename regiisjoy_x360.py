#!/usr/bin/env python3
import sys, time, threading, evdev
from evdev import UInput, ecodes as e, AbsInfo

BTN_A, BTN_B, BTN_C, BTN_D = 308, 305, 304, 307
BTN_E, BTN_F, BTN_G, BTN_H = 312, 310, 311, 313
BTN_COIN, BTN_PLAY = 315, 314
CHORD_WINDOW = 0.080

NORMAL_PAD = {
    BTN_A: e.BTN_SOUTH, BTN_B: e.BTN_EAST, BTN_C: e.BTN_NORTH, BTN_D: e.BTN_WEST,
    BTN_E: e.BTN_TL, BTN_F: e.BTN_TR, BTN_G: e.BTN_TL2, BTN_H: e.BTN_TR2,
    BTN_COIN: e.BTN_SELECT, BTN_PLAY: e.BTN_START,
}

# Two-button chords -> Xbox L3, R3, and Right Stick directions
CHORD_COMBOS = {
    frozenset({BTN_A, BTN_B}): ("pad", e.BTN_THUMBL),
    frozenset({BTN_B, BTN_C}): ("pad", e.BTN_THUMBR),
    frozenset({BTN_C, BTN_G}): ("rstick", (e.ABS_RY, -32768)),
    frozenset({BTN_D, BTN_E}): ("rstick", (e.ABS_RY, 32767)),
    frozenset({BTN_E, BTN_F}): ("rstick", (e.ABS_RX, -32768)),
    frozenset({BTN_F, BTN_H}): ("rstick", (e.ABS_RX, 32767)),
}

# Shift combos (Play/Pause + button) -> Xbox Guide + Extra Gamepad Buttons (all seen by Steam Input)
SHIFT_COMBOS = {
    BTN_COIN: ("pad", e.BTN_MODE),
    BTN_A:    ("pad", e.BTN_TRIGGER_HAPPY1),
    BTN_B:    ("pad", e.BTN_TRIGGER_HAPPY2),
    BTN_C:    ("pad", e.BTN_TRIGGER_HAPPY3),
    BTN_D:    ("pad", e.BTN_TRIGGER_HAPPY4),
    BTN_E:    ("pad", e.BTN_TRIGGER_HAPPY5),
    BTN_F:    ("pad", e.BTN_TRIGGER_HAPPY6),
    BTN_G:    ("pad", e.BTN_TRIGGER_HAPPY7),
    BTN_H:    ("pad", e.BTN_TRIGGER_HAPPY8),
}

CHORD_MEMBERS = set().union(*CHORD_COMBOS.keys())
ALL_PAD_KEYS = list({*NORMAL_PAD.values(), *[c for k, c in SHIFT_COMBOS.values() if k == "pad"], *[c for k, c in CHORD_COMBOS.values() if k == "pad"]})
X_AXES, Y_AXES = {e.ABS_X, e.ABS_Z, e.ABS_HAT0X}, {e.ABS_Y, e.ABS_RZ, e.ABS_HAT0Y}

def find_active_stick():
    for path in sorted(evdev.list_devices()):
        try:
            dev = evdev.InputDevice(path)
            if any(x in dev.name.lower() for x in ("twin", "shanwan", "joystick")):
                caps = dev.capabilities()
                if len(caps.get(e.EV_KEY, [])) >= 6 and len(caps.get(e.EV_ABS, [])) >= 2 and dev.phys and dev.phys.endswith("/input0"):
                    return dev
        except Exception:
            continue
    return None

def main():
    src = find_active_stick()
    if not src:
        sys.exit(1)
    src_abs = {c: i for c, i in src.capabilities().get(e.EV_ABS, [])}
    ui_pad = UInput({
        e.EV_KEY: ALL_PAD_KEYS,
        e.EV_ABS: [
            (e.ABS_X, AbsInfo(0, -32768, 32767, 16, 128, 0)), (e.ABS_Y, AbsInfo(0, -32768, 32767, 16, 128, 0)),
            (e.ABS_RX, AbsInfo(0, -32768, 32767, 16, 128, 0)), (e.ABS_RY, AbsInfo(0, -32768, 32767, 16, 128, 0)),
            (e.ABS_Z, AbsInfo(0, 0, 255, 0, 0, 0)), (e.ABS_RZ, AbsInfo(0, 0, 255, 0, 0, 0)),
            (e.ABS_HAT0X, AbsInfo(0, -1, 1, 0, 0, 0)), (e.ABS_HAT0Y, AbsInfo(0, -1, 1, 0, 0, 0)),
        ],
    }, name="Microsoft X-Box 360 pad", vendor=0x045E, product=0x028E, version=0x0110)
    try:
        src.grab()
    except Exception:
        pass

    lock = threading.Lock()
    held, active, timers = set(), {}, {}
    play_held = play_shifted = False

    def emit(tid, act, val):
        kind, pay = act
        if val == 1 and tid not in active:
            if kind == "pad": ui_pad.write(e.EV_KEY, pay, 1); ui_pad.syn()
            elif kind == "rstick": ui_pad.write(e.EV_ABS, pay[0], pay[1]); ui_pad.syn()
            active[tid] = act
        elif val == 0 and tid in active:
            ok, op = active.pop(tid)
            if ok == "pad": ui_pad.write(e.EV_KEY, op, 0); ui_pad.syn()
            elif ok == "rstick": ui_pad.write(e.EV_ABS, op[0], 0); ui_pad.syn()

    def flush(code):
        with lock:
            timers.pop(code, None)
            if code in held and code in NORMAL_PAD:
                emit(("norm", code), ("pad", NORMAL_PAD[code]), 1)

    def scale(v, i):
        return 0 if i.max == i.min else max(-32768, min(32767, int(((v - i.min) / (i.max - i.min)) * 65535 - 32768)))

    def hat(v, i):
        mid, span = (i.min + i.max) / 2.0, (i.max - i.min) * 0.25
        return -1 if v < mid - span else (1 if v > mid + span else 0)

    try:
        for ev in src.read_loop():
            if ev.type == e.EV_KEY:
                c = ev.code
                with lock:
                    if ev.value == 1:
                        held.add(c)
                        if c == BTN_PLAY:
                            play_held, play_shifted = True, False; continue
                        if play_held and c in SHIFT_COMBOS:
                            play_shifted = True; emit(("shift", c), SHIFT_COMBOS[c], 1); continue
                        chord = next(((cs, a) for cs, a in CHORD_COMBOS.items() if c in cs and cs.issubset(held)), None)
                        if chord:
                            cs, a = chord
                            for m in cs:
                                t = timers.pop(m, None)
                                if t: t.cancel()
                                if ("norm", m) in active: emit(("norm", m), active[("norm", m)], 0)
                            emit(("chord", cs), a, 1); continue
                        if c in CHORD_MEMBERS:
                            t = threading.Timer(CHORD_WINDOW, flush, args=(c,)); timers[c] = t; t.start()
                        elif c in NORMAL_PAD:
                            emit(("norm", c), ("pad", NORMAL_PAD[c]), 1)
                    elif ev.value == 0:
                        held.discard(c)
                        if c == BTN_PLAY:
                            play_held = False
                            for k in [k for k in active if isinstance(k, tuple) and k[0] == "shift"]:
                                emit(k, active[k], 0)
                            if not play_shifted:
                                ui_pad.write(e.EV_KEY, NORMAL_PAD[BTN_PLAY], 1); ui_pad.syn()
                                time.sleep(0.10)
                                ui_pad.write(e.EV_KEY, NORMAL_PAD[BTN_PLAY], 0); ui_pad.syn()
                            play_shifted = False; continue
                        t = timers.pop(c, None)
                        if t:
                            t.cancel()
                            if c in NORMAL_PAD:
                                ui_pad.write(e.EV_KEY, NORMAL_PAD[c], 1); ui_pad.syn()
                                time.sleep(0.08)
                                ui_pad.write(e.EV_KEY, NORMAL_PAD[c], 0); ui_pad.syn()
                        for k in [k for k in active if isinstance(k, tuple) and k[0] == "chord" and c in k[1]]:
                            emit(k, active[k], 0)
                        for kind in ("shift", "norm"):
                            if (kind, c) in active: emit((kind, c), active[(kind, c)], 0)
            elif ev.type == e.EV_ABS and ev.code in src_abs:
                inf = src_abs[ev.code]
                if ev.code in X_AXES:
                    ui_pad.write(e.EV_ABS, e.ABS_X, scale(ev.value, inf))
                    ui_pad.write(e.EV_ABS, e.ABS_HAT0X, hat(ev.value, inf)); ui_pad.syn()
                elif ev.code in Y_AXES:
                    ui_pad.write(e.EV_ABS, e.ABS_Y, scale(ev.value, inf))
                    ui_pad.write(e.EV_ABS, e.ABS_HAT0Y, hat(ev.value, inf)); ui_pad.syn()
    except (KeyboardInterrupt, OSError):
        pass
    finally:
        for t in timers.values(): t.cancel()
        try: src.ungrab()
        except Exception: pass
        ui_pad.close(); src.close()

if __name__ == "__main__":
    main()