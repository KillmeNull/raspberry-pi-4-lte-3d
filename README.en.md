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

The drawings show the complete assembly and its main components. For dimensions, component coordinates and the full process from measuring the hardware to building the model, see **[MEASUREMENTS.md](docs/MEASUREMENTS.md)**. Look up individual dimensions in the [tables by component](docs/MEASUREMENTS.md#measurement-tables).

| Material | What's included | Where to find it |
|---|---|---|
| PDF drawings | Drawings of the assembly, Raspberry Pi and 4G board for viewing or printing. | [export/drawings/](export/drawings/) |
| PNG drawings | Images of the same drawings for quick viewing in a browser. | [docs/images/drawings/](docs/images/drawings/) |
| Renders | Views of the assembly and individual boards from different angles. | [docs/images/renders/](docs/images/renders/) |
| Coordinate diagram | Shows which edges and surfaces to measure from. | [Diagram and explanation](docs/MEASUREMENTS.md#coordinates) |
| Photos | Photographs of the assembled hardware, individual boards and LTE module. | [docs/photos/](docs/photos/) |
| KOMPAS-3D assembly | The main A3D file for opening the complete assembly. | [cad/](cad/) |
| Part models | Source files for the boards, LTE module, SMA connector and fasteners. | [cad/детали/](cad/детали/) |
| Drawing source files | Editable drawings of the Raspberry Pi and 4G board in CDW format. | [cad/чертежи/](cad/чертежи/) |

## License

© KillmeNull · [CC BY-NC-SA 4.0](LICENSE.md)

The model, drawings, illustrations, documentation and scripts are available for noncommercial use. When sharing them, credit the author and link to the project and license. If you make changes, describe them and share your version under the same terms.

This is an independent project. Raspberry Pi and Quectel are trademarks of their respective owners.
