# MP2762 charger driver

The 9R has two cells in series, charged by a separate MP2762 chip over I2C. The new driver is `drivers/power/supply/mp2762_charger.c`. A phone that stays on a charger for years holds its battery between 75 % and 80 %: charging stops at 80 % and resumes at 75 %.

## Functions

| Function | How |
|---|---|
| Status | `power_supply`: status, online, charge_type, health |
| Tunables | float voltage, charge current, input current limit, `charge_behaviour` through sysfs |
| Thresholds | `charge_control_start_threshold` and `end_threshold`, implemented by polling in the kernel |
| OTG boost | 5 V `regulator` used as Type-C VBUS; raises the PM8150 `mps_otg_en` GPIO (gpio3) and sets MP2762 REG08 bit 5 |
| PD following | the input limit never exceeds the current the Type-C port negotiated |
| 5 V sink | the sink PDO list is 5 V / 3 A (`op-sink-microwatt` 15 W); a computer USB port at 5 V / 0.5 A charges too |

The thresholds run inside the driver. Percentages come from the fuel gauge every 30 seconds, and a reading of 100 % also stops charging.

## Registers

| Register | Address | Notes |
|---|---|---|
| ILIM | 0x00 | input current limit, 50 mA/LSB, 6.35 A max |
| ICHG | 0x02 | charge current, 50 mA/LSB, 5 A max |
| VFLOAT | 0x04 | bits 6:1, per cell 3712.5 mV + 12.5 mV/LSB |
| IOTG | 0x07 | OTG current limit, 250 mA/LSB |
| CTRL | 0x08 | bit 5 OTG_EN, bit 4 CHG_EN, bit 2 OTG_PIN_SEL |
| STAT | 0x13 | PG, charge phase |
| FAULT | 0x14 | faults |

Float voltage for two cells in series:

```c
u32 code = (mp->vfloat_uv / MP2762_CELLS - MP2762_VCELL_MIN_UV) / MP2762_VCELL_STEP_UV;
```

8.9 V is 4.45 V per cell: `(4450000 - 3712500) / 12500 = 59`.

## Device tree

```dts
charger@5c {
	compatible = "mps,mp2762";
	reg = <0x5c>;
	mps,fuel-gauge = <&fuel_gauge>;
	mps,input-port = <&pm8150b_typec>;

	mp2762_otg_vbus: usb-otg-vbus {
		regulator-name = "mp2762_otg_vbus";
		regulator-min-microamp = <500000>;
		regulator-max-microamp = <3000000>;
	};
};
```
