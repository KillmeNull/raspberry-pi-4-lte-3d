# Raspberry Pi 4 + 4G expansion board + Quectel EP06-E

[Русский](README.md) · **English**

A 3D model for enclosure design. Use it to position mounting holes, lay out connector openings and check the clearance between the CPU heatsink, fan and lid.

**[Download STEP](https://github.com/KillmeNull/raspberry-pi-4-lte-3d/releases/download/v1.0.0/raspberry-pi-4-lte.step)** · [PDF and PNG drawings (ZIP)](https://github.com/KillmeNull/raspberry-pi-4-lte-3d/releases/download/v1.0.0/raspberry-pi-4-lte-drawings.zip) · [KOMPAS-3D (ZIP)](https://github.com/KillmeNull/raspberry-pi-4-lte-3d/releases/download/v1.0.0/raspberry-pi-4-lte-kompas.zip) · [Measurements](docs/MEASUREMENTS.md) · [Renders](docs/images/renders/)

![4G expansion board and Quectel module above the Pi, viewed from the SMA and HDMI side](docs/images/renders/рендер_угол_SMA_HDMI.png)

## Open the model

- **Other CAD applications** can import [raspberry-pi-4-lte.step](export/raspberry-pi-4-lte.step). It contains the full 17-component assembly in millimetres.
- **KOMPAS-3D** users can extract the [native model package](https://github.com/KillmeNull/raspberry-pi-4-lte-3d/releases) or use **Code → Download ZIP**. Open the [main assembly](cad/Стек%20Pi4%20+%20плата%20расширения.a3d). Keep the [cad directory](cad/) together so the links to its [parts](cad/детали/) stay intact. The model was created in KOMPAS-3D v25 Home.
- **To change dimensions or regenerate the model**, see the [Python guide](scripts/README.en.md). Viewing the supplied files requires no Python installation.

## Key dimensions

| Feature | Model dimension |
|---|---:|
| Overall length × width × height | **98 × 58.4 × 35.1 mm** |
| Each PCB | 85 × 56 mm |
| Mounting hole spacing | 58 × 49 mm |
| M2.5 standoff length | 16.6 mm |
| CPU heatsink to fan clearance | 1.1 mm |

The Raspberry Pi 4 Model B carries four heatsinks. Brass standoffs support a dual-SIM expansion board with two SMA connectors and a 30 mm fan. The Quectel EP06-E fits into the Mini PCIe slot. Dimensions exclude external antennas and cables.

**Check the fan leads before fitting the lid.** The loop rises 4 mm above the module, reaching 33.6 mm above the underside of the Pi. The microSD slot extends another 1.5 mm below the board.

## Drawings

| Sheet | PDF | Dimensions and notes |
|---|---|---|
| 01 | [Assembly](export/drawings/01%20Сборка.pdf) | [Overall dimensions and heights](docs/MEASUREMENTS.md#assembly) |
| 02 | [Raspberry Pi 4](export/drawings/02%20Raspberry%20Pi%204.pdf) | [Connectors and heatsinks](docs/MEASUREMENTS.md#raspberry-pi-4) |
| 03 | [Expansion board outline](export/drawings/03%20Плата%20расширения%20-%20контур.pdf) | [Mounting holes](docs/MEASUREMENTS.md#mounting) and [cutouts](docs/MEASUREMENTS.md#4g-board) |
| 04 | [Expansion board, top](export/drawings/04%20Плата%20расширения%20-%20детали%20сверху.pdf) | [Top components](docs/MEASUREMENTS.md#top-side) and [LTE module](docs/MEASUREMENTS.md#quectel-ep06-e) |
| 05 | [Expansion board, bottom](export/drawings/05%20Плата%20расширения%20-%20детали%20снизу.pdf) | [Fan and wiring](docs/MEASUREMENTS.md#underside) |

All five sheets are available as [PDF](export/drawings/) and [PNG](docs/images/drawings/) with Russian labels. [Native CDW files](cad/чертежи/) cover sheets 02–05.

**Sheet 01.** The height note in the PDF and PNG was corrected outside KOMPAS-3D. The original CDW omitted the fan wire loop from the overall height and is excluded from this release. To create the updated CDW, run the [sheet generator](scripts/README.en.md#sheet-01) with editing enabled in KOMPAS-3D.

## Accuracy

The model combines the Raspberry Pi mechanical drawing, the module specification and measurements of a single device. Direct measurements have an estimated uncertainty of 0.1–0.3 mm. See the [measurement guide](docs/MEASUREMENTS.md#accuracy) for individual sources and estimates.

Allow at least 0.5 mm around the boards and connectors. Test cable plugs against the cutouts and check the button and port locations on your own board.

## License

© KillmeNull · [CC BY-NC-SA 4.0](LICENSE.md). The model, drawings, images, documentation and scripts are available for noncommercial use with attribution. Indicate changes and share adaptations under the same terms.

This is an independent project. Raspberry Pi and Quectel are trademarks of their respective owners.
