# Kernel patches

Patches from branch `limoncello-7.3.9`, exported with `git format-patch`, oldest first. Base: the SM8250 community tree with stable v7.3.9 merged, commit `95ee01c36ad1`.

## Display: DisplayPort, DSC, DPU

| # | Subject |
|---|---|
| 0008 | [clk: qcom: dispcc-sm8250: add MDP clock steps at 552, 690 and 920 MHz](patches/0008-clk-qcom-dispcc-sm8250-add-MDP-clock-steps-at-552-69.patch) |
| 0009 | [drm/msm/dp: clamp the training levels and log the lane mapping](patches/0009-drm-msm-dp-clamp-the-training-levels-and-log-the-lan.patch) |
| 0010 | [drm/msm/dp: retry the EDID read at HPD and again in get_modes](patches/0010-drm-msm-dp-retry-the-EDID-read-at-HPD-and-again-in-g.patch) |
| 0011 | [drm/msm/dp: power the PHY off when the link clocks fail to start](patches/0011-drm-msm-dp-power-the-PHY-off-when-the-link-clocks-fa.patch) |
| 0012 | [drm/msm: optional DPU core clock steps, extra DP refresh rates and mode limits](patches/0012-drm-msm-optional-DPU-core-clock-steps-extra-DP-refre.patch) |
| 0013 | [drm/msm/dp: DSC over DisplayPort for the SM8250 DSC 1.1 block](patches/0013-drm-msm-dp-DSC-over-DisplayPort-for-the-SM8250-DSC-1.patch) |
| 0014 | [drm/msm/dp: optional extra mode with custom totals](patches/0014-drm-msm-dp-optional-extra-mode-with-custom-totals.patch) |
| 0015 | [drm/msm/dp: optional timing switches for DSC and YUV 4:2:0](patches/0015-drm-msm-dp-optional-timing-switches-for-DSC-and-YUV-.patch) |
| 0017 | [drm/msm/dp: follow the HBR3 pixel source divider](patches/0017-drm-msm-dp-follow-the-HBR3-pixel-source-divider.patch) |
| 0018 | [drm/msm/dp: drop modes that differ only by a fraction of a Hz](patches/0018-drm-msm-dp-drop-modes-that-differ-only-by-a-fraction.patch) |
| 0019 | [drm/msm/dp: disable sink DSC and FEC when leaving a DSC mode](patches/0019-drm-msm-dp-disable-sink-DSC-and-FEC-when-leaving-a-D.patch) |
| 0020 | [drm/msm/dpu: clear the DSC state when leaving a DSC mode](patches/0020-drm-msm-dpu-clear-the-DSC-state-when-leaving-a-DSC-m.patch) |
| 0021 | [drm/msm/dp: add msm.dp_max_bpc](patches/0021-drm-msm-dp-add-msm.dp_max_bpc.patch) |

## USB-C and the USB/DP combo PHY

| # | Subject |
|---|---|
| 0001 | [usb: typec: mux: fsa4480: explain why USB 2.0 stays on in 4-lane DP modes](patches/0001-usb-typec-mux-fsa4480-explain-why-USB-2.0-stays-on-i.patch) |
| 0002 | [phy: qcom-qmp-combo: defer the orientation switch while the DP PHY is on](patches/0002-phy-qcom-qmp-combo-defer-the-orientation-switch-whil.patch) |
| 0003 | [usb: dwc3: qcom: take the PIPE clock from UTMI only while the combo PHY has no USB3 lanes](patches/0003-usb-dwc3-qcom-take-the-PIPE-clock-from-UTMI-only-whi.patch) |
| 0004 | [phy: qcom-qmp-combo: apply a deferred Type-C mode switch when the DP PHY is powered off](patches/0004-phy-qcom-qmp-combo-apply-a-deferred-Type-C-mode-swit.patch) |
| 0005 | [phy: qcom-qmp-combo: keep the PIPE clock balanced when USB init fails](patches/0005-phy-qcom-qmp-combo-keep-the-PIPE-clock-balanced-when.patch) |
| 0006 | [phy: qcom-qmp-combo: stay in USB3-only mode until the DP pin assignment is known](patches/0006-phy-qcom-qmp-combo-stay-in-USB3-only-mode-until-the-.patch) |
| 0016 | [phy: qcom-qmp-combo: optional VCO/4 pixel source at HBR3](patches/0016-phy-qcom-qmp-combo-optional-VCO-4-pixel-source-at-HB.patch) |

## Video: Venus

| # | Subject |
|---|---|
| 0023 | [media: venus: allow cache hints on the capture queue](patches/0023-media-venus-allow-cache-hints-on-the-capture-queue.patch) |
| 0024 | [media: venus: size the DPB by the firmware count in split mode](patches/0024-media-venus-size-the-DPB-by-the-firmware-count-in-sp.patch) |
| 0025 | [Revert "media: venus: Fix iova allocation from restrict region"](patches/0025-Revert-media-venus-Fix-iova-allocation-from-restrict.patch) |
| 0026 | [media: venus: use the MVS0 clock for the OPP table when available](patches/0026-media-venus-use-the-MVS0-clock-for-the-OPP-table-whe.patch) |

## Charger

| # | Subject |
|---|---|
| 0007 | [power: supply: add a driver for the MPS MP2762 charger](patches/0007-power-supply-add-a-driver-for-the-MPS-MP2762-charger.patch) |

## Device tree

| # | Subject |
|---|---|
| 0027 | [arm64: dts: qcom: sm8250: add DPU OPPs at 552, 690 and 920 MHz](patches/0027-arm64-dts-qcom-sm8250-add-DPU-OPPs-at-552-690-and-92.patch) |
| 0028 | [arm64: dts: qcom: sm8250-oneplus-common: sink 5 V / 3 A only](patches/0028-arm64-dts-qcom-sm8250-oneplus-common-sink-5-V-3-A-on.patch) |
| 0029 | [arm64: dts: qcom: add OnePlus 9R (lemonade)](patches/0029-arm64-dts-qcom-add-OnePlus-9R-lemonade.patch) |

## Other

| # | Subject |
|---|---|
| 0022 | [arm64: cpuinfo: optional model name](patches/0022-arm64-cpuinfo-optional-model-name.patch) |
