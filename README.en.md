# 3D model of a Raspberry Pi 4 with a 4G expansion board

[Русский](README.md) · **English**

The model shows a Raspberry Pi 4 Model B assembled with a 4G expansion board and a Quectel EP06-E LTE module. Four brass standoffs connect the two boards. The LTE module sits in the Mini PCIe slot on top of the 4G board.

<p align="center">
  <a href="docs/images/renders/рендер_угол_SMA_HDMI.png"><img src="docs/images/renders/рендер_угол_SMA_HDMI.png" width="560" alt="Brass standoffs support the 4G expansion board above the Raspberry Pi 4. Two SMA antenna connectors project to the left."></a><br>
  <em>View of the assembly showing the SMA antenna connectors and micro-HDMI ports.</em><br>
  <a href="docs/images/renders/">More views</a>
</p>

## How to use the model

Download the STEP file to open the assembly in another CAD application. Choose the KOMPAS-3D archive to work with the original parts. You can view the drawings without CAD software.

| Download | How to open |
|---|---|
| [STEP assembly](https://github.com/KillmeNull/raspberry-pi-4-lte-3d/releases/download/v1.0.0/raspberry-pi-4-lte.step) | Import the [17-component assembly](export/raspberry-pi-4-lte.step) into your CAD application. If prompted for units, select millimetres. |
| [KOMPAS-3D (ZIP)](https://github.com/KillmeNull/raspberry-pi-4-lte-3d/releases/download/v1.0.0/raspberry-pi-4-lte-kompas.zip) | Extract the entire archive. Open [Стек Pi4 + плата расширения.a3d](cad/Стек%20Pi4%20+%20плата%20расширения.a3d) in the `cad` folder. Keep the folder structure intact so the assembly can locate its parts. |
| [Drawings (ZIP)](https://github.com/KillmeNull/raspberry-pi-4-lte-3d/releases/download/v1.0.0/raspberry-pi-4-lte-drawings.zip) | Extract the archive. You can open each of the five sheets as a [PDF](export/drawings/) or [PNG](docs/images/drawings/). |

The model was built in KOMPAS-3D v25 Home. To change dimensions and rebuild the assembly, follow the [guide to the Python scripts](scripts/README.en.md).

## Measurements and drawings

**[MEASUREMENTS.md — how the model was built](docs/MEASUREMENTS.md)**

The guide covers the entire process from measurements and photographs of the device to the finished assembly and drawings. It explains how the measurements were used to position components, how Python scripts built the model in KOMPAS-3D and how the author checked each part against the original hardware.

### Key dimensions

| Feature | Model dimension |
|---|---:|
| **Assembly (length × width × height)** | **98 × 58.4 × 35.1 mm** |
| Each board (length × width) | 85 × 56 mm |
| Mounting hole spacing along the length and width | 58 × 49 mm |
| M2.5 standoff length between boards | 16.6 mm |
| Clearance between the CPU heatsink and fan | 1.1 mm |

![View from the micro-HDMI side with the SMA connector on the left, Raspberry Pi ports on the right and a loop of fan wires above the 4G board.](docs/images/renders/рендер_сбоку_HDMI.png)

*View from the micro-HDMI side. The SMA antenna connectors extend 10 mm past one end of the board. The USB and Ethernet ports extend 3 mm past the other.*

### Drawings and measurements by component

The [measurement tables](docs/MEASUREMENTS.md#assembly) list the dimensions and coordinates of the components on both boards. The [coordinate diagram](docs/MEASUREMENTS.md#coordinates) shows which edges to measure distances from and which surfaces to use as height references.

| Sheet | PDF drawing | Measurements |
|---|---|---|
| 01 | [Assembly](export/drawings/01%20Сборка.pdf) | [Overall dimensions and heights](docs/MEASUREMENTS.md#assembly) |
| 02 | [Raspberry Pi 4](export/drawings/02%20Raspberry%20Pi%204.pdf) | [Connectors and heatsinks](docs/MEASUREMENTS.md#raspberry-pi-4) |
| 03 | [Expansion board outline](export/drawings/03%20Плата%20расширения%20-%20контур.pdf) | [Mounting holes and standoffs](docs/MEASUREMENTS.md#mounting) |
| 04 | [Expansion board, top](export/drawings/04%20Плата%20расширения%20-%20детали%20сверху.pdf) | [Connectors and buttons](docs/MEASUREMENTS.md#top-side), [Quectel module](docs/MEASUREMENTS.md#quectel-ep06-e) |
| 05 | [Expansion board, underside](export/drawings/05%20Плата%20расширения%20-%20детали%20снизу.pdf) | [Fan and wiring](docs/MEASUREMENTS.md#underside) |

### Drawing source files

[Native KOMPAS-3D drawings (CDW)](cad/чертежи/) are available for sheets 02–05.

Sheet 01 is available as a [PDF](export/drawings/01%20Сборка.pdf) or [PNG](docs/images/drawings/01%20Сборка.png). To create a CDW file, [use the Python script to generate the sheet with KOMPAS-3D](scripts/README.en.md#sheet-01).

## License

© KillmeNull · [CC BY-NC-SA 4.0](LICENSE.md)

The model, drawings, illustrations, documentation and scripts are available for noncommercial use. When sharing them, credit the author and link to the project and license. If you make changes, describe them and share your version under the same terms.

This is an independent project. Raspberry Pi and Quectel are trademarks of their respective owners.
