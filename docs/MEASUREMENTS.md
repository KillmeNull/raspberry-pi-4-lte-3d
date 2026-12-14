# Dimensions and drawings

[Русский](ЗАМЕРЫ.md) · [Model and downloads](../README.en.md) · [Rebuild guide](../scripts/README.en.md)

[Accuracy](#accuracy) · [Coordinates](#coordinates) · [Assembly](#assembly) · [Raspberry Pi 4](#raspberry-pi-4) · [Mounting](#mounting) · [4G board](#4g-board) · [Quectel EP06-E](#quectel-ep06-e)

This model was built to design a printed enclosure around one Raspberry Pi 4 Model B and a dual-SIM 4G expansion board. The two 85 × 56 mm boards line up edge to edge. Four brass standoffs separate them. The model includes heatsinks, the microSD card, ports, the LTE module, the fan and its leads. It omits the external cables, antennas, SIM cards, traces and small surface-mount components.

The author took measurements and photos, checked each part against the hardware and repeated measurements where needed. Claude Code helped translate those measurements into Python scripts that drive KOMPAS-3D v25 Home through COM. The drawings show projections of the resulting assembly and parts. Click a drawing below to open its PDF. The drawing labels are in Russian.

## Accuracy

The Raspberry Pi dimensions come from the [official mechanical drawing](https://pip-assets.raspberrypi.com/categories/545-raspberry-pi-4-model-b/documents/RP-008343-DS-1-raspberry-pi-4-mechanical-drawing.pdf). Connector widths and depths that lack explicit dimensions were scaled from the drawing. The Quectel card dimensions come from its specifications. The expansion board was measured with mechanical calipers. Other revisions may have different component positions.

| Code | Source | How to use it |
|---|---|---|
| D | Dimension printed on the Pi drawing | Nominal drawing dimension |
| P | Manufacturer or distributor data | Nominal specification |
| M | Direct caliper measurement | About ±0.1 to 0.3 mm on this sample |
| S | Scaled from the drawing | About ±0.3 mm |
| C | Calculated from other dimensions | Input errors can add up |
| T | Typical value for a similar part | Error may exceed 0.5 mm |
| E | Visual estimate | Roughly ±1 mm |

For example, the screw heads span 21.5 mm. Subtracting both boards and the standoff gives (21.5 − 2 × 1.5 − 16.6) / 2 = 0.95 mm per head. This calculation assumes both heads have the same height.

Allow at least 0.5 mm around boards and connectors, with extra clearance for calculated or scaled dimensions. Measure your own board before relying on a typical or estimated value. Size openings for the cable plugs and check the route of the fan leads before fitting the lid.

## Coordinates

![Board axes and height references](images/схема_координат.png)

All values are in millimetres. Look down on the board with USB and Ethernet to the right and GPIO at the top. The origin is the lower left corner. **x** increases from the SMA edge to the USB end, **y** from the HDMI edge to GPIO. Ranges give the occupied area. Ethernet ends at x = 88, so it projects 3 mm beyond the 85 mm board.

Assembly heights start at the underside of the Pi PCB. Component heights start at the surface of their own PCB and extend outward. The underside table measures downwards.

## Assembly

![USB and Ethernet end](images/renders/рендер_торец_USB.png)

[![01. Overall dimensions and assembly heights](images/drawings/01%20Сборка.png)](../export/drawings/01%20Сборка.pdf)

<a name="measurement-tables"></a>

| Feature | Dimension or height | Source |
|---|---:|---|
| Each PCB | 1.5 (measured 1.45 … 1.5) | M |
| Standoffs | 16.6 | M |
| Across screw heads | 21.5 | M |
| Head height | 0.95 | C |
| Raspberry Pi PCB | 0 … 1.5 | M |
| Expansion PCB | 18.1 … 19.6 | C |
| Quectel module | 25.6 … 29.6 | C |
| Top of slot and fan plug | 29.6 | C |
| Top of wire loop | 33.6 | C |
| Bottom of microSD slot | −1.5 | T |
| SMA axis | 20.35 | C |
| Bottom of fan | 10.2 | C |
| Top of CPU heatsink | 9.1 | C |
| Fan to heatsink clearance | 1.1 | C |
| Plan limits | x −10 … 88, y −2.4 … 56 | C |
| **Overall size** | **98 × 58.4 × 35.1** | C |

The wire loop rises 4 mm above the plug. Its top is at 19.6 + 10 + 4 = 33.6 mm. Including the 1.5 mm microSD slot below the Pi gives **35.1 mm**. Actual height depends on wire routing and slot thickness.

## Raspberry Pi 4

![Pi with four heatsinks](images/renders/pi4_угол.png)

[![02. Raspberry Pi component positions](images/drawings/02%20Raspberry%20Pi%204.png)](../export/drawings/02%20Raspberry%20Pi%204.pdf)

The board is 85 × 56 mm with R3 corners. For connectors marked D / S, the centers and heights are dimensioned, and the case widths and depths are scaled. The 3 mm overhang of both USB pairs and Ethernet was also checked with calipers.

| Part | x | y | Size | Height | Source |
|---|---|---|---|---|---|
| USB-C power | 6.7 … 15.7 (center 11.2) | −1.2 … 6.2 | 9.0 × 7.4, rounded ends | 3.2 | D / S |
| Micro-HDMI 0 | 22.75 … 29.25 (center 26.0) | −1.2 … 6.3 | 6.5 × 7.5, rim 8.0 | 3.0 | D / S, M (edge), T (rim) |
| Micro-HDMI 1 | 36.25 … 42.75 (center 39.5) | −1.2 … 6.3 | 6.5 × 7.5, rim 8.0 | 3.0 | D / S, T (rim) |
| 3.5 mm audio jack | 50.5 … 57.5 (center 54.0) | 0 … 12.6 | 7.0 × 12.6 | 6.0 | D / S |
| Jack collar | center 54.0 | −2.4 … 0 | ⌀6.0 | center 3.0 | S (position and diameter), T (center height) |
| USB 2.0, stacked pair | 70.5 … 88.0 | 2.4 … 15.6 (center 9.0) | 17.5 × 13.2 | 16.0 | D / S |
| USB 3.0, stacked pair | 70.5 … 88.0 | 20.4 … 33.6 (center 27.0) | 17.5 × 13.2 | 16.0 | D / S |
| Ethernet | 66.7 … 88.0 | 37.75 … 53.75 (center 45.75) | 21.3 × 16.0 | 13.5 | D / S |
| GPIO 2 × 20 | 7.1 … 57.9 (center 32.5) | 49.96 … 55.04 (center 52.5) | 50.8 × 5.08 | 8.5 | D |
| PoE 2 × 2 | 58.96 … 64.04 | 43.82 … 48.9 | 5.08 × 5.08 | 8.5 | S, T (height) |
| Camera CSI | 45.0 … 48.0 (center 46.5) | 0.3 … 22.7 (center 11.5) | 3.0 × 22.4 | 5.5 | D / S |
| Display DSI | 2.5 … 5.5 (center 4.0) | 16.8 … 39.2 (center 28.0) | 3.0 × 22.4 | 5.5 | D / S |
| microSD slot and card, underside | −2.5 … 13.0 | 22.0 … 34.0 | 15.5 × 12.0 | 1.5 down | M (overhang and position), T |

### Chips and heatsinks

| Part | x | y | Size | Height | Source |
|---|---|---|---|---|---|
| Processor | 21.75 … 36.75 (center 29.25) | 25.0 … 40.0 (center 32.5) | 15 × 15 | 2.4 | D |
| RAM | 39.0 … 50.5 | 25.0 … 40.0 | 11.5 × 15 | 1.0 | S, T |
| USB controller VL805 | 55.5 … 63.5 | 20.0 … 28.1 | 8.0 × 8.1 | 0.9 | S, T |
| Ethernet PHY | 55.5 … 61.4 | 35.0 … 41.1 | 5.9 × 6.1 | 0.9 | S, T |
| Wi-Fi module | 6.65 … 17.3 | 36.15 … 49.05 | 10.65 × 12.9 | 1.3 | S, T |

For S, T entries the footprint is scaled and the height is typical. Each heatsink follows the footprint of its chip. The CPU, RAM, VL805 and Ethernet PHY sinks rise 5.2 mm above their chips. This comes from the measured CPU and sink height of 7.6 mm minus the 2.4 mm CPU height.

## Mounting

![Standoffs viewed from the HDMI side](images/renders/рендер_сбоку_HDMI.png)

| Feature | Dimensions | Source |
|---|---|---|
| Pi holes | Four Ø2.7 holes with Ø6 pads | D |
| Common mounting pattern | x = 3.5 and 61.5, y = 3.5 and 52.5, pitch 58 × 49 | D, M |
| Expansion board holes | Ø2.7 assumed | T |
| Two unused holes by USB | x = 81.5, y = 3.5 and 52.5, Ø2.7 | M (position), T (diameter) |
| Brass standoffs | 16.6 long, M2.5 through thread, 5 across flats | M (length, thread), T (hex) |
| Screws | M2.5 × 5, Ø4.5 × 0.95 heads | T, C |

The original enclosure plan uses M2.5 × 10 screws through the base into the same standoffs. Check engagement against your own base thickness.

## 4G board

![Expansion board from above](images/renders/плата_расширения_сверху.png)

[![03. Expansion board outline and cutouts](images/drawings/03%20Плата%20расширения%20-%20контур.png)](../export/drawings/03%20Плата%20расширения%20-%20контур.pdf)

| Feature | x | y | Shape | Source |
|---|---|---|---|---|
| PCB | 0 … 85 | 0 … 56 | 85 × 56, R3 corners | M |
| GPIO notch | 6.6 … 57.8 | 49.4 … 56 | 51.2 × 6.6 | M |
| Notch between antennas | 0 … 6.6 | 15.25 … 40.75 | 6.6 × 25.5 | M |
| Two SIM cutouts | 13 … 25.4 and 40.3 … 52.7 at the back | 0 … 2 | 12.4 at back, 16.4 at edge, 45° sides | M (position), E (depth, slope) |
| Fan opening | Center 31.6 | Center 34.4 | Ø26 | M (diameter), C (position) |
| Wire opening | 69.5 … 78.5 | 12.75 … 18.75 | 9 × 6 | M |

### Top side

![Top side with LTE module](images/renders/плата_расширения_угол_сверху.png)

[![04. Top side components](images/drawings/04%20Плата%20расширения%20-%20детали%20сверху.png)](../export/drawings/04%20Плата%20расширения%20-%20детали%20сверху.pdf)

Heights start at the top surface of the expansion PCB, 19.6 mm above the Pi underside.

| Part | x | y | Size | Height | Source |
|---|---|---|---|---|---|
| Mini PCIe slot | 56.8 … 62.8 | 19.4 … 49.4 | 6 × 30 | 10.0 | M, C (from GPIO notch) |
| Quectel EP06-E, visible portion | 8.2 … 56.8 | 19.4 … 49.4 | 48.6 × 30 | 6.0 … 10.0 | M, P, C (from slot) |
| Module shield | 16.2 … 54.8 | 20.4 … 48.4 | 38.6 × 28.0 | 7.0 … 10.0 | E |
| Two module supports with screws | 8.6 … 13.6 | centers 22.3 and 46.5 | Ø5, heads Ø4.5 | 6.0 to module underside | M (height), E |
| SIM 1, SMA end | 13.0 … 25.4 | 2.0 … 15.5 | 12.4 × 13.5 | 1.5 | M |
| SIM 2, USB end | 40.3 … 52.7 | 2.0 … 15.5 | 12.4 × 13.5 | 1.5 | M, C (x from SIM 1) |
| USB-C TYPEC, Pi link | 78.65 … 86.0 (overhang 1.0) | 23.3 … 32.8 | 7.35 × 9.5 | 3.2 | M, C (width), T (depth and height) |
| USB-C PWR_ONLY, flush at GPIO edge | 67.6 … 76.55 (center 72.1) | 48.65 … 56.0 | 8.94 × 7.35 | 3.2 | C (center), T (dimensions) |
| Audio jack | 66.0 … 72.0 | 0 … 12.0 | 6 × 12 | 5.0 | M |
| Jack collar | center 69.0 | −2.0 … 0 | ⌀5.0 | center 2.5 | M |
| RESET button | 73.5 … 77.0 | 2.0 … 8.0 | 3.5 × 6.0 | 2.1 | M, T (height) |
| RESET plunger | 74.45 … 76.05 | 3.7 … 6.3 | 1.6 × 2.6 | 1.5 … 2.1 | T |
| FAN_SWITCH button | 79.5 … 83.0 | 11.3 … 17.3 | 3.5 × 6.0 | 2.1 | M, C (y from TYPEC), T (height) |
| FAN_SWITCH plunger | 80.45 … 82.05 | 13.0 … 15.6 | 1.6 × 2.6 | 1.5 … 2.1 | T |
| LED_SWITCH button | 79.5 … 83.0 | 37.8 … 43.8 | 3.5 × 6.0 | 2.1 | M, C (y from TYPEC), T (height) |
| LED_SWITCH plunger | 80.45 … 82.05 | 39.5 … 42.1 | 1.6 × 2.6 | 1.5 … 2.1 | T |
| JST XH fan connector with plug | 57.5 … 65.0 | 8.0 … 13.75 | 7.5 × 5.75 | 10.0, housing 7.0 | M, P, C (x from jack), T (housing height) |
| Two SMA connectors | −10.0 … 0 | centers 11.0 and 45.0 | 6.5 × 6.5 × 2.0 base, Ø6.35 thread | Axis 0.75 above board | M, C (y from notch), T (thread) |

### Underside

![Expansion board underside](images/renders/плата_расширения_снизу.png)

[![05. Underside components](images/drawings/05%20Плата%20расширения%20-%20детали%20снизу.png)](../export/drawings/05%20Плата%20расширения%20-%20детали%20снизу.pdf)

Heights are measured down from the underside of the expansion PCB.

| Part | x | y | Size | Height | Source |
|---|---|---|---|---|---|
| Fan | 16.6 … 46.6 | 19.4 … 49.4 | 30 × 30, Ø28 opening, Ø17 hub | 7.9, or 9.4 with board | M, C (position and height) |
| LED U7 (5050) | 10.6 … 15.6 | 31.9 … 36.9 | 5 × 5, Ø3.6 recess, 0.3 deep | 1.6 | M, C (position), T (height and recess) |
| LED U8 (5050) | 47.6 … 52.6 | 31.9 … 36.9 | 5 × 5, Ø3.6 recess, 0.3 deep | 1.6 | M, C (position), T (height and recess) |
| Regulator | 26.5 … 36.5 | 3.8 … 13.3 | 10 × 9.5 | 4.5 | M |
| Two regulator leads | 24.0 … 26.5 | centers 6.01 and 11.09 | 2.5 × 0.8 | 0.6 | E |
| Fan leads, fan to cutout | 46.6 … 74.0 | 16.5 … 17.9 (centerlines) | Ø1.2 | Against underside | M (x and loop), T (diameter), E (y) |

The two leads pass between the USB 2.0 and USB 3.0 housings, then rise through the opening and loop over the fan plug.

## Quectel EP06-E

See item 2 on sheet 04 and the height dimensions on sheet 01.

| Feature | Dimension | Source |
|---|---|---|
| Mini PCIe card | 30 × 50.95 × 3.95 | P |
| PCB thickness | 1.0 with a metal shield above | T |
| Thickness in the model | 4.0, rounded up by 0.05 | M, C |
| Visible length | 54.6 measured to the far side of the slot − 6.0 slot width = 48.6 | M, C |
| Length in slot | 50.95 − 48.6 = 2.35 | C |
| Width | 30 | M |
| Lower surface above PCB | 6.0 | M |
| Upper surface above PCB | 10.0, flush with slot | M |
