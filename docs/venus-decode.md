# Venus hardware video decode

Venus is the SoC's video codec block. Limoncello decodes eleven concurrent 1080p 10-bit HEVC streams with no dropped frames, and 4K60 VP9. The userspace patches are in `tools/userland/`.

```
mpv -> ffmpeg hevc_v4l2m2m -> V4L2 -> venus_core / venus_dec -> firmware venus.mbn -> hardware
```

## Results

Linux 7.3.9, `hwdec=v4l2m2m-copy`, P010. Each stream is a 1080p 10-bit HEVC clip at 23.976 fps (Big Buck Bunny, re-encoded; credits in the README). The Venus clock sits at 444 MHz under load.

| Streams | Display | Dropped | CPU (8 cores) | GPU |
|---|---|---|---|---|
| 4 | 4K | 0 | 23-28 % | - |
| 8 | 4K | 0 | 36 % | - |
| 11 | 4K60Hz | 0 | 28 % | 43 % (mpv 24 %, gnome-shell 18 %) |
| 11 | 4K160Hz | 0 | 34 % | 59 % (mpv 27 %, gnome-shell 32 %) |

VP9: `ffmpeg -c:v vp9_v4l2m2m` on a 4K60Hz clip runs at 117 fps, 1.95 times real time, and matches software decoding frame by frame.

`mpv-multi.py N SECONDS` runs N mpv windows and counts dropped frames. `venus-run.sh N` runs N concurrent real-time ffmpeg hardware decodes and counts the ones that keep up.

[![mpv-multi.py, 11 streams](images/venus-multi-decode.png)](images/venus-multi-decode.png)

[![11 streams at 4K160Hz, nvtop and btop](images/hero-4k160-11streams.webp)](images/hero-4k160-11streams-full.webp)

## P010 in ffmpeg

Venus outputs 10-bit HEVC as P010, which the kernel driver and `hfi_platform_v6.c` already support. `libavcodec/v4l2_fmt.c` gains a P010 entry in its V4L2-format-to-`AVPixelFormat` table (`v4l2-add-p010.patch`). The first frame matches software decoding byte for byte.

## IOVA and DPB

Venus has a `dma_mask` of `0xe0000000`, 3.5 GB of IOVA. IOVA allocations are aligned to a power of two, so one 1080p 10-bit HEVC stream that needs about 312 MB takes 464 MB.

- "media: venus: size the DPB by the firmware count in split mode" uses the firmware's buffer count for the DPB (`helpers.c`, `hfi_plat_bufs_v6.c`, `vdec.c`) and reduces the IOVA per stream.
- The revert of `c2ffe9ae9db1` opens the full 3.5 GB IOVA range to eleven streams.

## Load model

`decide_core()` estimates the load of a stream as `fps * macroblocks per frame (about 8160 for 1080p) * 200 cycles per macroblock` against 444 MHz. The ffmpeg patch sets the frame rate with `VIDIOC_S_PARM` on the OUTPUT queue and the mpv patch passes the container frame rate to `avctx->framerate`, after `mp_set_avctx_codec_headers()`.

At 23.976 fps the model admits about 11.3 streams: the capacity is eleven streams.

## Cached capture buffers

Cached capture buffers let the CPU read decoded frames at cache speed.

```c
dst_vq->allow_cache_hints = 1;
```

The ffmpeg patch sets `V4L2_MEMORY_FLAG_NON_COHERENT` in the capture queue's `REQBUFS`. For 1000 P010 1080p frames, total CPU time falls from 19.7 s to 5.6 s, and mpv uses under 0.3 core per stream instead of about 48 %.

## Pending packet at start

While the firmware parses the stream header, `v4l2_receive_frame()` (`libavcodec/v4l2_m2m_dec.c`) holds the packets it has not sent yet. `v4l2-dec-keep-pending-packet.patch` keeps the pending packet, polls for `POLLPRI` (source change) and retries for up to about 5 seconds.

Result: 0 dropped frames at full speed, in real time and with 4 streams in parallel. Frame counts and per-frame md5 match software decoding.

## VP9 and firmware

VP9 decode uses `venus.mbn` version `VIDEO.VPU.1.0-00113-PROD-1`.

The firmware returns the hidden frame of a VP9 superframe with `hfi_flags=0x20000400` (`DROP_FRAME | ENDOFSUBFRAME`). The ffmpeg patch hands such ERROR, 0-byte capture buffers straight back to the driver, so 600 packets give 600 frames, all matching software decoding.

## OPP clock

The OPP table (240, 338, 366, 444 MHz) describes the `vcodec0_core` clock (MVS0, parent divided by 3). The patch "media: venus: use the MVS0 clock for the OPP table when available" makes `core_clks_set_rate()` in `pm_helpers.c` scale `vcodec0_core` when the node has it. The clock reaches 444 MHz under load.
