# Limoncello

一加 9R 上的 4K160Hz Linux 桌面

[English](README.md) | 简体中文

![Linux](https://img.shields.io/badge/Linux-7.3.9-informational) ![Display](https://img.shields.io/badge/display-4K160Hz-blue) ![Video](https://img.shields.io/badge/hardware%20decode-11%20x%201080p%20HEVC-green) ![License](https://img.shields.io/badge/license-GPL--2.0-lightgrey)

**同时硬解 11 路 1080p 视频。触摸屏当触控板。** 骁龙 870，运行主线 Linux。

Limoncello 是一加 9R 的主线 Linux 移植，代号 `lemonade`。

[![一加 9R 的 4K160Hz 桌面，同时硬解 11 路 1080p 10-bit HEVC](docs/images/hero-4k160-11streams.webp)](docs/images/hero-4k160-11streams-full.webp)

*Linux 7.3.9，GNOME 48 Wayland，USB-C 输出 3840x2160@160Hz。11 路 1080p 10-bit HEVC 经 Venus 硬解。*

*视频：Big Buck Bunny，(c) copyright 2008, Blender Foundation / www.bigbuckbunny.org，[CC BY 3.0](https://creativecommons.org/licenses/by/3.0/)。重新编码为 1080p 10-bit HEVC。*

## 特性

| | |
|---|---|
| **显示** | USB-C DisplayPort 输出 3840x2160@160Hz。4 通道 HBR3 加 DSC，每色 8 位，50 到 160 Hz 共 9 档刷新率 |
| **视频** | 同时硬解 11 路 1080p 10-bit HEVC，0 丢帧。4K60 VP9 解码 117 fps，1.95 倍实时 |
| **输入** | 触摸屏变成多点触控板 |
| **电源** | MP2762 充电驱动。80% 停止充电，75% 恢复 |
| **算力** | 大核 3.19 GHz。Adreno 650，GNOME 48 Wayland 桌面硬件加速 |
| **服务器** | 待机 1.2 W，`stress-ng --cpu 8` 下 5.9 W，在电池端测量。频率保持最高，最热的传感器 72 到 76 °C |

## USB-C DisplayPort 输出 4K160Hz

一根 USB-C 线输出完整的 4K160Hz。DSC 以 12 bpp、2 个 slice 把 33.5 Gbps 的数据流放进 25.92 Gbps 的 4 通道 HBR3 链路，每色 8 位 RGB。桌面可选 160、150、144、130、120、110、100、60、50 Hz。

[![GNOME 显示设置：3840x2160，160 Hz](docs/images/display-settings-160hz.png)](docs/images/display-settings-160hz.png)

[![显示器 EDID、DP 链路状态（HBR3，4 通道，像素时钟 1394550 kHz）、DSC 开启（2 个 slice，12 bpp）以及 3840x2160 的模式列表](docs/images/display-link.png)](docs/images/display-link.png)

## 11 路硬解

Venus 视频模块在 4K 桌面上同时硬解 11 路 1080p 10-bit HEVC，23.976 fps，0 丢帧（mpv，`--hwdec=v4l2m2m-copy`）。Linux 7.3.9 实测：

| 路数 | 显示 | CPU，8 核 | GPU |
|---|---|---|---|
| 11 | 4K60Hz | 28% | 43%（mpv 24%，gnome-shell 18%） |
| 11 | 4K160Hz | 34% | 59%（mpv 27%，gnome-shell 32%） |

Venus 在负载下升到 444 MHz，支持 P010 输出、可缓存的 capture 缓冲区和按固件数量分配的 DPB。

[![mpv-multi.py 输出：11 路，0 丢帧，Venus 时钟 444 MHz](docs/images/venus-multi-decode.png)](docs/images/venus-multi-decode.png)

同样的布局，60 Hz：

[![同样布局，60 Hz：CPU 28%，GPU 43%](docs/images/hero-4k60-11streams.webp)](docs/images/hero-4k60-11streams-full.webp)

## 触摸屏当触控板

接显示器时手机屏幕关闭，6.55 英寸的触摸面板横向变成一块多点触控板：移动指针、滚动、手势，由 libinput 处理。GNOME 里显示为一块 150x67 mm 的触控板，使用常规的触控板设置。服务是 `tools/trackpad/9r-trackpad.py`，evdev 输入，`uinput` 输出。

[![9R Phone Trackpad 服务和 libinput 设备](docs/images/trackpad.png)](docs/images/trackpad.png)

## 充电（MP2762）

MP2762 的新驱动，9R 两节串联电芯靠它充电。它注册 `power_supply`，80% 停止充电、75% 恢复，输入电流跟随 Type-C 的协商结果，并把 OTG 升压注册为 regulator，供 Type-C VBUS 使用。阈值在内核里。

## 内核工作

补丁在 `kernel/patches/`，索引见 `kernel/README.md`：

| 方面 | 内容 |
|---|---|
| 显示 | 针对 SM8250 DSC 1.1 模块的 DisplayPort DSC，HBR3 像素源 4 分频，DPU 核心时钟新增 552、690 和 920 MHz 三档，额外刷新率 100 到 150 Hz，热插拔时带重试地读取 EDID，离开 DSC 模式时清除 DSC 状态 |
| USB-C | USB/DP 复合 PHY：DP 工作时推迟方向和模式切换，DP 占满通道时 PIPE 时钟改用 UTMI，5 V 受电协议 |
| 充电 | MP2762 驱动及其设备树节点 |
| 视频 | Venus：可缓存的 capture 缓冲区、固件 DPB 数量、OPP 时钟调频、完整 IOVA 范围 |
| 板级 | `lemonade` 设备树、cpu7 3.19 GHz、固件路径 |

## 测试环境

| | |
|---|---|
| 手机 | 一加 9R（`lemonade`），骁龙 870，12 GB 内存 |
| 内核 | Linux 7.3.9-limoncello，clang 22 编译 |
| 系统 | Debian 13，GNOME 48 Wayland，mpv 打了 `tools/userland/` 里的补丁 |
| 显示器 | SKG H27P6S，27 英寸 3840x2160，最高 160 Hz，DisplayPort 1.4 带 DSC |
| 连接 | 一根 USB-C 线：DisplayPort 占满 4 通道（引脚分配 C），显示器的 USB 2.0 集线器，5 V 供电 |

[![GNOME 系统详情：骁龙 870 x 8，FD650（Adreno 650），Debian 13，GNOME 48 Wayland，Linux 7.3.9-limoncello](docs/images/system-details.png)](docs/images/system-details.png)

## 源码

内核树：[limoncello-linux/linux，分支 `limoncello-7.3.9`](https://github.com/limoncello-linux/linux/tree/limoncello-7.3.9)。

基础：SM8250 社区树，分支 `7.3.0-dev`，提交 `d984cb33081a`，合入 stable v7.3.9。设备树：`arch/arm64/boot/dts/qcom/sm8250-oneplus-lemonade.dts`。

## 目录

| 路径 | 内容 |
|---|---|
| `kernel/patches/` | 内核补丁 |
| `tools/` | 固件合并，`pil-squash.py` |
| `tools/trackpad/` | 触摸屏当触控板的服务 |
| `tools/userland/` | ffmpeg 和 mpv 补丁、解码测试脚本 |
| `docs/` | 技术笔记（英文）和截图 |

## 致谢

感谢 Linux、postmarketOS 和 freedreno 社区。

## 许可

内核补丁沿用所修改文件的许可。`tools/userland/` 里的 ffmpeg 和 mpv 补丁沿用 ffmpeg 和 mpv 的许可。脚本：GPL-2.0-only。见 `LICENSE`。

Qualcomm、Snapdragon 和 OnePlus 是其各自所有者的商标。
