# Bring-up: boot, device tree, firmware

Limoncello brings up the OnePlus 9R (codename `lemonade`) on mainline Linux: boot image, device tree, firmware paths and platform drivers.

## Boot chain

```
SoC ROM -> xbl -> ... -> ABL (Qualcomm bootloader)
        -> Android boot image (kernel + initrd + dtb + cmdline)
        -> Linux -> root filesystem LABEL=linux -> systemd
```

ABL loads an Android boot image directly.

| Boot image field | Value |
|---|---|
| Header version | 2 |
| Page size | 4096 |
| kernel / ramdisk / tags / dtb offsets | 0x8000 / 0x1000000 / 0x100 / 0x1f00000 |

The kernel is a gzip-compressed `Image` (starts with `1f 8b`), the format ABL loads.

## Device tree

`sm8250-oneplus-lemonade.dts` carries:

| Node | Change |
|---|---|
| `charger@5c` on i2c5 | MP2762 charger, see [charger-mp2762.md](charger-mp2762.md) |
| cpu7 OPP 3.19 GHz | SD870 prime core |
| `cdsp`, `slpi` | disabled |
| Firmware directory | `qcom/sm8250/OnePlus/lemonade/` |
| `&mdss_dp_out` | 4 lanes and `link-frequencies` up to HBR3 |

### cpu7: 3.19 GHz

The SD870 prime core (Cortex-A77, cpu7) reaches 3.19 GHz. The lemonade device tree adds `opp-3187200000` to the cpu7 OPP table. `cpuinfo_max_freq` reads 3187200.

## Other kernel patches

| Patch area | What |
|---|---|
| EDID retry | Retries the read 3 times at HPD and once more in `get_modes` |
| QMP combo PHY | Stays in USB3-only mode until the DP pin assignment is known, keeps the PIPE clock balanced when USB init fails, applies a deferred Type-C orientation switch once the DP PHY is powered off |
| dwc3-qcom | Takes the PIPE clock from UTMI only while the combo PHY has no USB3 lanes |
| `cpuinfo_model=` | adds a `model name` line to arm64 `/proc/cpuinfo` through a `__setup` parameter |

## Firmware: PIL `.mdt` + `.bNN`

Qualcomm firmware (Venus, ADSP, ...) ships as one `.mdt` (ELF header and program headers) plus `.b00`, `.b01`, ... segments. Mainline drivers load a single `.mbn`. `tools/pil-squash.py` merges them by writing each segment at the `p_offset` given by its program header.

Venus firmware `VIDEO.VPU.1.0-00113-PROD-1` decodes VP9.
