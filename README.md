# C-137 Portal Gun

[Open the interactive workbench](https://gitguy268.github.io/C137-Portal-Gun/) · [Download the build kit](https://gitguy268.github.io/C137-Portal-Gun/downloads/C137.zip) · [Browse the drawing set](blueprints/pdf/C137.pdf)

A non-firing, life-size cosplay and display prop with a glowing dry chamber, red destination readout and synthesized sound. All construction dimensions are a fan reconstruction. The **205 × 88 × 197 mm** envelope is the target length, width and height in this model. The series has no verified scale in this guide.

**Prototype status** — The electronic module envelopes and mesh geometry have been checked digitally. The firmware compiles but has not run on a device. The project still needs a physical test print, plug and cable fit check, and bench test of light, sound, controls and idle behaviour. Start with the paper check and a dry fit.

![The prop in the 3D workbench of the guide](docs/screenshot.jpg)

## Explore

Drag the model, pinch or scroll to zoom, and select any component or its label. Use the Parts list for keyboard access, arrow keys on the model to rotate, + and − to zoom and Escape to return. The exploded view separates the parts. X-Ray reveals the controller, light unit and supports. The simulator plays an original synthesized sweep after activation.

- [Drawings](https://gitguy268.github.io/C137-Portal-Gun/#blueprints) include dimensions, a metric ruler and an annotation toggle. The viewer converts measurements to inches. The construction files remain metric.
- [Assembly](https://gitguy268.github.io/C137-Portal-Gun/#assembly) stores progress locally in the current browser. [Field notes](https://gitguy268.github.io/C137-Portal-Gun/#help) cover common problems.
- [Shopping list](https://gitguy268.github.io/C137-Portal-Gun/#shopping) names the electronics, filament and supplies to buy.
- [Print assistant](https://gitguy268.github.io/C137-Portal-Gun/#print) includes landscape A4 and US Letter versions of BP-11. Select actual size, disable page fitting and check the line against a physical ruler.
- [Build notes](instructions/BUILD.md) give the materials, alignment coordinates, wiring, firmware commands and prototype checklist. [References](references/SOURCES.md) document the design decisions and differences from the show.

## Files

| Path | Contents |
| --- | --- |
| [Blender master](models/blender/C137.blend) | Editable assembled meshes with material assignments |
| [Print files](models/print) | Five 3MF plates with one filament each, for a 220 × 220 mm bed. The same 15 parts as single STLs, lying flat |
| [STLs](models/stl) | 15 individual parts in mm, retaining assembly coordinates |
| [GLB](models/glb/C137.glb) | Complete prop including electronics placeholders, in metres |
| [PDF](blueprints/pdf) and [SVG](blueprints/svg) | BP-01 envelope, 02 five views, 03 exploded, 04 shell, 05 grip and supports, 06 chamber, 07 display, 08 route, 09 connections, 10 finish, 11 templates |
| [Templates](blueprints/templates) | Full-size cover and fascia patterns |
| [Firmware](firmware/Portal/Portal.ino) | Arduino sketch for M5StickS3 and U003 |
| [Website](docs) | Static site, locally bundled Three.js, fonts and downloads |

## Serve and rebuild

Serve the site over HTTP. Opening the HTML directly can block ES modules and model loading. No account, external API or runtime package installation is required for visitors. A WebGL 2 browser is needed for 3D.

```sh
python3 -m http.server 8137 --bind 127.0.0.1 --directory docs
```

Open http://127.0.0.1:8137/ in a browser. GitHub Pages serves the main branch's docs folder with Jekyll disabled.

The checked-in assets are ready to use. To regenerate from the parametric source, work from the repository root with Blender 5.0.1 and Python 3.12. **The first command overwrites local edits to the master.** Back up manual changes first. Keep model names and the mm convention intact. The website and drawings use the exported geometry. Review all dimension callouts and placements if you change the design.

```sh
blender -b --factory-startup --python-exit-code 1 -P tools/master.py
python -m pip install -r tests/requirements.txt
python tools/sheets.py
python tools/plates.py
python tools/package.py
python tests/geometry.py
python -m playwright install chromium
python tests/site.py
```

The browser test needs the local server above. Pass a site URL ending in a slash to test a deployment. The geometry test checks GLB size, STL bounds and closed volumes, print files and plate layout, component intersections, PDF page sizes, rulers, 1:1 outlines and archive consistency. The browser test exercises keyboard controls, navigation, simulator states, progress persistence, print conversion, the shopping list, responsive layouts and download integrity. CI runs both tests and compiles the firmware on every push.

## Credits and licensing

Unofficial fan project. No affiliation with or endorsement by Adult Swim, Cartoon Network, Warner Bros. Discovery or the creators of Rick and Morty. Names, trademarks, show designs and all underlying third-party rights remain with their owners. No series artwork, audio or episode footage is bundled.

The [MIT license](LICENSE) covers the original software, including the firmware and build scripts. Original contributions to the illustrations, models, drawings and build text are offered under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) with credit to Gitguy268 and contributors, only to the extent those rights are ours. Neither grant includes underlying franchise rights. Three.js and the fonts retain their [own notices](docs/assets).
