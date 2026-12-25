#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Play N clips at once in mpv (real display), report per-stream drops and CPU.

usage: [CLIPS=dir] mpv-multi.py N [seconds]
Plays CLIPS/clip01.mp4 .. clip24.mp4 (default dir ~/videos).
"""
import json, os, socket, subprocess, sys, time

N = int(sys.argv[1])
SECS = int(sys.argv[2]) if len(sys.argv) > 2 else 30
SRC = os.path.join(os.environ.get("CLIPS", os.path.expanduser("~/videos")), "clip%02d.mp4")
env = dict(os.environ)
env.setdefault("XDG_RUNTIME_DIR", f"/run/user/{os.getuid()}")
env.setdefault("WAYLAND_DISPLAY", "wayland-0")
env.setdefault("DISPLAY", ":0")

cols = 4 if N > 4 else N
w = 100 // cols
procs = []
for i in range(N):
    sock = f"/tmp/mpvm{i}"
    geo = f"{w}%x{w}%+{(i % cols) * w}%+{(i // cols) * w}%"
    procs.append(subprocess.Popen(
        ["mpv", "--no-config", f"--log-file=/tmp/mpvlog{i}.txt", "--profile=fast", "--hwdec=v4l2m2m-copy",
         "--mute=yes", "--no-osc", "--osd-level=0", "--no-border",
         f"--geometry={geo}", f"--input-ipc-server={sock}",
         f"--start=60", SRC % (i % 24 + 1)],
        env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL))


def get(i, prop):
    try:
        s = socket.socket(socket.AF_UNIX)
        s.settimeout(2)
        s.connect(f"/tmp/mpvm{i}")
        s.sendall(json.dumps({"command": ["get_property", prop]}).encode() + b"\n")
        buf = b""
        while b"\n" not in buf:
            buf += s.recv(4096)
        s.close()
        for line in buf.split(b"\n"):
            if line:
                r = json.loads(line)
                if "error" in r:
                    return r.get("data")
    except OSError:
        return None


def cpu_ticks():
    with open("/proc/stat") as f:
        v = list(map(int, f.readline().split()[1:]))
    return sum(v), v[3] + v[4]


time.sleep(8)  # warm-up
start = [(get(i, "frame-drop-count") or 0, get(i, "estimated-frame-number") or 0)
         for i in range(N)]
t0, i0 = cpu_ticks()
time.sleep(SECS)
t1, i1 = cpu_ticks()
busy = 100.0 * (1 - (i1 - i0) / (t1 - t0))
tot_drop = 0
for i in range(N):
    d = (get(i, "frame-drop-count") or 0) - start[i][0]
    f = (get(i, "estimated-frame-number") or 0) - start[i][1]
    hw = get(i, "hwdec-current")
    fmt = get(i, "video-params/pixelformat")
    tot_drop += d
    print(f"s{i}: frames={f} dropped={d} hwdec={hw} fmt={fmt}")
print(f"N={N} {SECS}s total_dropped={tot_drop} cpu_busy={busy:.0f}% (of 8 cores)")
for p in procs:
    p.terminate()
for p in procs:
    p.wait()
