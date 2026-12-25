#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
# Turn the phone touchscreen into a landscape touchpad: grab the touchscreen exclusively,
# rotate its coordinates by 90 degrees and re-emit them through a uinput multitouch touchpad,
# so that libinput does pointer motion, tap, two-finger scroll and so on.
# /etc/9r-trackpad.conf:  rotate=ccw (phone top on the left, default) | cw (phone top on the right)
import time
import evdev
from evdev import UInput, AbsInfo, ecodes as e

NAME = "Synaptics TCM Oncell Touchscreen"
conf = {}
try:
    for line in open("/etc/9r-trackpad.conf"):
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            conf[k.strip()] = v.strip()
except FileNotFoundError:
    pass
ROT = conf.get("rotate", "ccw")


def find():
    for p in evdev.list_devices():
        d = evdev.InputDevice(p)
        if d.name == NAME:
            return d
    return None


def run(dev):
    W = dev.absinfo(e.ABS_MT_POSITION_X).max + 1   # 1080
    H = dev.absinfo(e.ABS_MT_POSITION_Y).max + 1   # 2400
    nslots = dev.absinfo(e.ABS_MT_SLOT).max + 1
    res = 16  # units/mm, the phone is about 68 mm wide

    def tr(x, y):
        if ROT == "cw":
            return (H - 1) - y, x
        return y, (W - 1) - x

    cap = {
        e.EV_KEY: [e.BTN_LEFT, e.BTN_TOUCH, e.BTN_TOOL_FINGER, e.BTN_TOOL_DOUBLETAP,
                   e.BTN_TOOL_TRIPLETAP, e.BTN_TOOL_QUADTAP],
        e.EV_ABS: [
            (e.ABS_X, AbsInfo(0, 0, H - 1, 0, 0, res)),
            (e.ABS_Y, AbsInfo(0, 0, W - 1, 0, 0, res)),
            (e.ABS_MT_SLOT, AbsInfo(0, 0, nslots - 1, 0, 0, 0)),
            (e.ABS_MT_POSITION_X, AbsInfo(0, 0, H - 1, 0, 0, res)),
            (e.ABS_MT_POSITION_Y, AbsInfo(0, 0, W - 1, 0, 0, res)),
            (e.ABS_MT_TRACKING_ID, AbsInfo(0, 0, 65535, 0, 0, 0)),
        ],
    }
    ui = UInput(cap, name="9R Phone Trackpad", input_props=[e.INPUT_PROP_POINTER],
                bustype=e.BUS_USB, vendor=0x9a, product=0x1)
    tools = [e.BTN_TOOL_FINGER, e.BTN_TOOL_DOUBLETAP, e.BTN_TOOL_TRIPLETAP, e.BTN_TOOL_QUADTAP]

    slots = [dict(id=-1, x=0, y=0, dirty=False, sent=-1) for _ in range(nslots)]
    cur = 0
    dev.grab()
    try:
        for ev in dev.read_loop():
            if ev.type == e.EV_ABS:
                if ev.code == e.ABS_MT_SLOT:
                    cur = min(ev.value, nslots - 1)
                elif ev.code == e.ABS_MT_TRACKING_ID:
                    slots[cur]["id"] = ev.value
                    slots[cur]["dirty"] = True
                elif ev.code == e.ABS_MT_POSITION_X:
                    slots[cur]["x"] = ev.value
                    slots[cur]["dirty"] = True
                elif ev.code == e.ABS_MT_POSITION_Y:
                    slots[cur]["y"] = ev.value
                    slots[cur]["dirty"] = True
            elif ev.type == e.EV_SYN and ev.code == e.SYN_REPORT:
                active = [i for i, s in enumerate(slots) if s["id"] >= 0]
                for i, s in enumerate(slots):
                    if not s["dirty"]:
                        continue
                    s["dirty"] = False
                    ui.write(e.EV_ABS, e.ABS_MT_SLOT, i)
                    if s["id"] != s["sent"]:
                        ui.write(e.EV_ABS, e.ABS_MT_TRACKING_ID, s["id"])
                        s["sent"] = s["id"]
                    if s["id"] >= 0:
                        px, py = tr(s["x"], s["y"])
                        ui.write(e.EV_ABS, e.ABS_MT_POSITION_X, px)
                        ui.write(e.EV_ABS, e.ABS_MT_POSITION_Y, py)
                n = len(active)
                if n:
                    px, py = tr(slots[active[0]]["x"], slots[active[0]]["y"])
                    ui.write(e.EV_ABS, e.ABS_X, px)
                    ui.write(e.EV_ABS, e.ABS_Y, py)
                ui.write(e.EV_KEY, e.BTN_TOUCH, 1 if n else 0)
                for k, t in enumerate(tools):
                    ui.write(e.EV_KEY, t, 1 if n == k + 1 else 0)
                ui.syn()
    finally:
        try:
            dev.ungrab()
        except OSError:
            pass
        ui.close()


while True:
    d = find()
    if d is None:
        time.sleep(2)
        continue
    try:
        run(d)
    except OSError:
        time.sleep(1)
