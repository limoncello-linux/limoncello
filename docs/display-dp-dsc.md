# 4K160Hz over USB-C DisplayPort

Limoncello drives 3840x2160 at up to 160 Hz on the SM8250 over a four-lane HBR3 link with DSC. Tested with an SKG H27P6S, whose EDID lists modes up to 160 Hz.

Patches: the Display section of `kernel/README.md`.

## Pipeline

```
Mutter / DRM atomic commit
  -> DPU (layer mixers, merge_3d, DSC encoders, pingpong)
  -> INTF (timing generator)
  -> DP controller (MSA, link training, wide bus)
  -> QMP combo PHY (HBR3: 8.1 Gbps per lane, 4 lanes)
  -> Type-C DP alt mode -> monitor
```

- 4K is wider than one mixer, so two mixers are joined with `merge_3d`.
- The DP controller runs in wide bus mode, two pixels per clock. Its internal clock is half the pixel clock.
- The SM8250 DPU has four DSC encoders (DSC 1.1, up to 2 slices each). One DP interface uses two of them (DSC merge), so the slice count is 2 or 4.

## Link

`&mdss_dp_out` in `sm8250-oneplus-lemonade.dts` routes all four lanes to the Type-C DP alt mode and lists the link rates up to HBR3: 8.1 Gbps per lane, 25.92 Gbps in total.

```dts
&mdss_dp_out {
	data-lanes = <0 1 2 3>;
	link-frequencies = /bits/ 64 <1620000000 2700000000 5400000000 8100000000>;
};
```

## Mode validation

A mode must pass three checks to appear in the mode list.

| Gate | File | Check | Pixel clock limit |
|---|---|---|---|
| DP controller | `dp_display.c` | wide bus: `pclk / 2 <= 675 MHz` | about 1350 MHz |
| Link bandwidth | `dp_display.c` | `pclk * bpp <= lanes * rate * 8` = 4 * 810000 * 8 = 25.92 Gbps | about 1080 MHz at 8 bpc |
| DPU core clock | `dpu_crtc.c` | `pclk * 1.05 / 2 <= max_core_clk` (460 MHz) | about 876 MHz |

The monitor's own 4K120, 4K144 and 4K160 timings are 1.33 to 1.39 GHz of pixel clock, 32 to 33.5 Gbps uncompressed.

## Uncompressed modes up to 4K120

- DPU core clock steps at 552, 690 and 920 MHz in `dispcc-sm8250.c` with matching OPP entries in `sm8250.dtsi`. PLL0 runs at 1380 MHz, so the steps are /2.5, /2 and /1.5.
- `msm.dpu_core_clk_cap` sets the core clock ceiling. The default is 460 MHz; 552 MHz is the first added step.
- `msm.dp_extra_refresh` adds modes by copying the monitor's shortest-blanking 4K timing and lowering the pixel clock: 100, 110, 120, 130, 144 and 150 Hz.

At a 460 MHz cap 4K100 is available. With 552 MHz, 4K110 and 4K120 appear too. 4K120 is a 1045.9 MHz pixel clock, about 25.1 Gbps at 8 bpc.

## 4K160Hz: DSC and a PHY divider

160 Hz is a 1394.55 MHz pixel clock, 33.5 Gbps uncompressed. DSC at 12 bpp brings it to about 16 Gbps.

### Pixel clock

The DP controller runs at about 697 MHz at 160 Hz. The PHY pixel-clock source is VCO/6 = 1350 MHz at HBR3, which gives the MND divider a 675 MHz output. A /4 divider sets the source to 2025 MHz and raises the output to about 1012 MHz. The divider is set in two places: the PHY register (`phy-qcom-qmp-combo.c`, `phy_vco_div`: 0x0 is /6, 0x2 is /4) and the MSA Nvid multiple in `dp_ctrl.c`.

### Slices

`dp_panel.c` chooses 2 or 4 slices, split evenly across the two merged encoders. The driver takes the smallest count, 2 slices at about 697 MP/s per slice.

### DSC path for the SM8250 DSC 1.1 block

- Panel: read DSC and FEC capabilities, choose slices by throughput, compute the parameters with the kernel `drm_dsc` helpers.
- DP controller: 8 bpc on the wire, TU calculation with DSC and FEC, compression mode registers, DSC DTO, PPS packet, sink prepared for FEC before link training.
- DPU: two DSC encoders merged onto one DP interface.
- INTF data window: the number of compressed clocks per line (bytes / 6 - 1, 959 for 4K).

DSC streams are sent with FEC enabled on the sink.

## Leaving a DSC mode

`dpu_encoder_virt_atomic_mode_set()` fills the `hw_dsc[]` slots the new mode uses and clears the rest, so `dpu_encoder_use_dsc_merge()` and `merge_3d` follow the new mode when the desktop goes from a DSC mode to uncompressed 4K60Hz. Shutdown, reboot and switching to a text console work from a DSC mode. The patch is "drm/msm/dpu: clear the DSC state when leaving a DSC mode".

```diff
-	for (i = 0; i < num_dsc; i++) {
-		dpu_enc->hw_dsc[i] = to_dpu_hw_dsc(hw_dsc[i]);
-		dsc_mask |= BIT(dpu_enc->hw_dsc[i]->idx - DSC_0);
+	for (i = 0; i < MAX_CHANNELS_PER_ENC; i++) {
+		dpu_enc->hw_dsc[i] = i < num_dsc ? to_dpu_hw_dsc(hw_dsc[i]) : NULL;
+		if (dpu_enc->hw_dsc[i])
+			dsc_mask |= BIT(dpu_enc->hw_dsc[i]->idx - DSC_0);
 	}
```

## Frame check

A DP sink can report a CRC of the frame it received: DPCD 0x246 bit 5 signals support, writing 1 to 0x270 starts it, and R, G and B are 2 bytes each from 0x240. Solid red and solid blue frames confirm the data path.
