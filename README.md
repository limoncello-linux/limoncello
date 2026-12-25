# Limoncello

A 4K160Hz Linux desktop on the OnePlus 9R

English | [简体中文](README.zh-CN.md)

![Linux](https://img.shields.io/badge/Linux-7.3.9-informational) ![Display](https://img.shields.io/badge/display-4K160Hz-blue) ![Video](https://img.shields.io/badge/hardware%20decode-11%20x%201080p%20HEVC-green) ![License](https://img.shields.io/badge/license-GPL--2.0-lightgrey)

**Eleven 1080p video decodes at once. The touchscreen as a trackpad.** Snapdragon 870, running mainline Linux.

Limoncello is the mainline Linux port for the OnePlus 9R, codename `lemonade`.

[![4K160Hz desktop on a 9R while 11 concurrent 1080p 10-bit HEVC streams decode in hardware](docs/images/hero-4k160-11streams.webp)](docs/images/hero-4k160-11streams-full.webp)

*Linux 7.3.9, GNOME 48 on Wayland, 3840x2160 at 160 Hz over USB-C. Eleven 1080p 10-bit HEVC streams decode in hardware through Venus.*

*Video: Big Buck Bunny, (c) copyright 2008, Blender Foundation / www.bigbuckbunny.org, [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/). Re-encoded to 1080p 10-bit HEVC.*

## Features

| | |
|---|---|
| **Display** | 3840x2160 at 160 Hz over USB-C DisplayPort. 4-lane HBR3 with DSC, 8 bits per color, 9 refresh rates from 50 to 160 Hz |
| **Video** | Eleven 1080p 10-bit HEVC streams in parallel with 0 dropped frames. 4K60 VP9 at 117 fps, 1.95 times real time |
| **Input** | The touchscreen as a multi-touch touchpad |
| **Power** | MP2762 charger driver. Stops charging at 80%, resumes at 75% |
| **Compute** | Prime core at 3.19 GHz. Adreno 650 with a hardware-accelerated GNOME 48 Wayland desktop |
| **Server** | 1.2 W idle, 5.9 W under `stress-ng --cpu 8`, measured at the battery. Clocks stay at maximum, hottest sensor 72 to 76 °C |

## 4K160Hz over USB-C DisplayPort

Full 4K at 160 Hz on a single USB-C cable. DSC at 12 bpp over 2 slices fits the 33.5 Gbps stream into a 25.92 Gbps 4-lane HBR3 link, with 8 bits per color in RGB. The desktop offers 160, 150, 144, 130, 120, 110, 100, 60 and 50 Hz.

[![GNOME Displays: 3840x2160 at 160 Hz](docs/images/display-settings-160hz.png)](docs/images/display-settings-160hz.png)

[![Monitor EDID, DP link state with HBR3, 4 lanes and a 1394550 kHz pixel clock, DSC on with 2 slices at 12 bpp, and the 3840x2160 mode list](docs/images/display-link.png)](docs/images/display-link.png)

## Eleven hardware decodes

The Venus video block decodes eleven 1080p 10-bit HEVC streams at 23.976 fps with 0 dropped frames (mpv, `--hwdec=v4l2m2m-copy`) on a 4K desktop. Linux 7.3.9:

| Streams | Display | CPU, 8 cores | GPU |
|---|---|---|---|
| 11 | 4K60Hz | 28% | 43% (mpv 24%, gnome-shell 18%) |
| 11 | 4K160Hz | 34% | 59% (mpv 27%, gnome-shell 32%) |

Venus scales up to 444 MHz under load, with P010 output, cacheable capture buffers and firmware-sized DPBs.

[![mpv-multi.py output: 11 streams, 0 dropped, Venus clock 444 MHz](docs/images/venus-multi-decode.png)](docs/images/venus-multi-decode.png)

The same layout at 60 Hz:

[![Same layout at 60 Hz: CPU 28%, GPU 43%](docs/images/hero-4k60-11streams.webp)](docs/images/hero-4k60-11streams-full.webp)

## The phone touchscreen as a trackpad

With a monitor attached the phone screen is off, and the 6.55-inch touch panel becomes a multi-touch touchpad in landscape orientation: pointer motion, scrolling and gestures through libinput. GNOME lists it as a 150x67 mm touchpad with the usual touchpad settings. The service is `tools/trackpad/9r-trackpad.py`, evdev in and `uinput` out.

[![The 9R Phone Trackpad service and the libinput device](docs/images/trackpad.png)](docs/images/trackpad.png)

## Charger (MP2762)

A new driver for the MP2762, the 9R's charger for two cells in series. It registers a `power_supply`, stops charging at 80% and resumes at 75%, follows the Type-C power contract for the input current, and provides the OTG boost as a regulator for Type-C VBUS. The thresholds live in the kernel.

## Kernel work

Patches in `kernel/patches/`, indexed in `kernel/README.md`:

| Area | Work |
|---|---|
| Display | DisplayPort DSC for the SM8250 DSC 1.1 block, HBR3 pixel source divided by 4, DPU core clock steps at 552, 690 and 920 MHz, extra refresh rates from 100 to 150 Hz, EDID read with retries at hotplug, DSC state cleared when leaving a DSC mode |
| USB-C | USB/DP combo PHY: orientation and mode switches deferred while DP is on, PIPE clock from UTMI while DP holds all lanes, 5 V sink contract |
| Charger | MP2762 driver and its device tree node |
| Video | Venus: cached capture buffers, firmware DPB count, OPP clock scaling, full IOVA range |
| Board | `lemonade` device tree, cpu7 3.19 GHz, firmware paths |

## Test setup

| | |
|---|---|
| Phone | OnePlus 9R (`lemonade`), Snapdragon 870, 12 GB RAM |
| Kernel | Linux 7.3.9-limoncello, built with clang 22 |
| System | Debian 13, GNOME 48 on Wayland, mpv with the patches in `tools/userland/` |
| Monitor | SKG H27P6S, 27 inch 3840x2160, up to 160 Hz, DisplayPort 1.4 with DSC |
| Connection | One USB-C cable: DisplayPort with all 4 lanes (pin assignment C), the monitor's USB 2.0 hub, 5 V power |

[![GNOME System Details: Snapdragon 870 x 8, FD650 (Adreno 650), Debian 13, GNOME 48 on Wayland, Linux 7.3.9-limoncello](docs/images/system-details.png)](docs/images/system-details.png)

## Source

The kernel tree: [limoncello-linux/linux, branch `limoncello-7.3.9`](https://github.com/limoncello-linux/linux/tree/limoncello-7.3.9).

Base: the SM8250 community tree, branch `7.3.0-dev`, commit `d984cb33081a`, with stable v7.3.9 merged. Device tree: `arch/arm64/boot/dts/qcom/sm8250-oneplus-lemonade.dts`.

## Layout

| Path | Content |
|---|---|
| `kernel/patches/` | kernel patches |
| `tools/` | firmware merge, `pil-squash.py` |
| `tools/trackpad/` | touchscreen-as-trackpad service |
| `tools/userland/` | ffmpeg and mpv patches, decode test scripts |
| `docs/` | technical notes and screenshots |

## Credits

Thanks to the Linux, postmarketOS and freedreno communities.

## License

Kernel patches follow the licenses of the files they modify. The ffmpeg and mpv patches in `tools/userland/` follow the ffmpeg and mpv licenses. Scripts: GPL-2.0-only. See `LICENSE`.

Qualcomm, Snapdragon and OnePlus are trademarks of their respective owners.
