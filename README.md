# RoyalFlux

**NFC poker chips made out of circuit boards.** RoyalFlux is a 39 mm, 1.6 mm thick PCB shaped like a casino chip.
Inside the artwork is a copper NFC antenna and a tiny NXP tag. Tap a chip on any NFC phone (iPhone or Android) and
the phone reads what's stored on it, such as the chip's value or a link. A small red LED on the back glows while the
phone is powering the chip. There's no battery: everything runs off the phone's NFC field.

![A RoyalFlux chip lying parts-side up on a phone, its LED lit, with the phone showing the NFC read](docs/images/blender/poker-chip-hero.jpg)

| | |
|:---:|:---:|
| ![Macro of the tag IC and the lit LED](docs/images/blender/poker-chip-macro-led.jpg) | ![Top-down view of chips on felt](docs/images/blender/poker-chip-top-down.jpg) |
| The parts side, with the LED lit by a phone's field | Chips on the table, one flipped to show the parts |
| ![Low-angle profile of the chip](docs/images/blender/poker-chip-low-angle.jpg) | ![KiCad 3D render of the parts side](docs/images/kicad/pcb-iso-bottom.png) |
| A low angle shows the 1.6 mm board edge | KiCad 3D view of the parts side |

### Videos

| [![Tap: the chip lands on a phone, the LED lights and the read appears](docs/images/video-previews/royalflux-tap.gif)](https://github.com/alislaboratory/RoyalFlux/raw/main/docs/videos/royalflux-tap.mp4) | [![Spin: a floating chip turns to show both sides](docs/images/video-previews/royalflux-spin.gif)](https://github.com/alislaboratory/RoyalFlux/raw/main/docs/videos/royalflux-spin.mp4) | [![Macro: the camera glides over the parts as the LED turns on](docs/images/video-previews/royalflux-macro.gif)](https://github.com/alislaboratory/RoyalFlux/raw/main/docs/videos/royalflux-macro.mp4) |
|:---:|:---:|:---:|
| **Tap** (5 s): the chip lands on a phone, the LED lights and the read appears | **Spin** (5 s): a floating chip turns to show the art side and the lit parts side | **Macro** (4 s): a close glide over the parts as the LED turns on |

<sub>These previews are GIFs. Click one to download the full-quality MP4 (1920 × 1080, 30 fps), or find all three in [`docs/videos/`](docs/videos/).</sub>

> **Status:** the first order of 20 boards from JLCPCB, in green solder mask with ENIG, has arrived and works.
> The chips format, write and read on an iPhone. The design passes KiCad's design checks (DRC and ERC).

---

## Contents

- [Specs](#specs)
- [How it works](#how-it-works)
- [Board](#board)
- [Antenna](#antenna)
- [Bill of materials](#bill-of-materials)
- [Ordering from JLCPCB](#ordering-from-jlcpcb)
- [Writing data to a chip](#writing-data-to-a-chip)
- [Repository layout](#repository-layout)
- [Working on the design](#working-on-the-design)
- [Renders and videos](#renders-and-videos)
- [License](#license)

## Specs

| | |
|---|---|
| Size | Ø 39 mm round, 1.6 mm FR-4 (standard poker chip diameter) |
| Stackup | 2 layers, 1 oz copper |
| Finish | Green solder mask, white silkscreen, ENIG (gold) exposed copper for the artwork |
| NFC tag | NXP NT3H2111 (NTAG I²C plus 1k): ISO 14443A, NFC Forum Type 2, 888 bytes of user memory |
| Antenna | 6-turn printed copper spiral on the back layer, 2.53 µH, tuned to about 13.9 MHz |
| Indicator | Red 0603 LED, powered from the tag's energy-harvesting output |
| Power | None on board: the phone's NFC field powers the chip |
| Assembly | 4 parts, all on the back. The front is artwork only. |

## How it works

![Schematic](docs/images/kicad/schematic.svg)

- **Tag (U1):** the NT3H2111 is a passive NFC tag. It only needs an antenna across its `LA`/`LB` pins. The I²C side
  isn't used, so `VCC`, `SDA` and `SCL` are tied to ground and the `FD` pin is left open.
- **Antenna (AE1):** a printed copper coil running around the outer band of the chip. Together with the tag's internal
  ~50 pF capacitance, it forms a tuned circuit near the 13.56 MHz NFC frequency. C1 is an optional tuning capacitor
  footprint and isn't fitted (DNP).
- **Tap LED (D1, R1, C2):** when a phone powers the tag, its energy-harvesting output `VOUT` turns on (about 2 V, up
  to 5 mA, per datasheet §8.6) and lights D1 through R1. C2 (220 nF) is the output capacitor the datasheet requires on
  `VOUT`. The LED takes energy from the field, so with R1 = 1 kΩ expect a gentle glow, not a bright light. A lower R1
  makes it brighter but may cost some read range.

The full design notes are in [docs/smart-chip-system.md](docs/smart-chip-system.md).

## Board

| Front (artwork only) | Back (coil and parts) |
|:---:|:---:|
| ![KiCad render, front](docs/images/kicad/pcb-top.png) | ![KiCad render, back](docs/images/kicad/pcb-bottom.png) |

**Front:** an all-graphics face with edge spots, a gold ENIG ring, a dashed silkscreen ring, the four suits and the
denomination.

**Back:** the same design, plus the coil. You can see the coil's 6 turns under the green solder mask around the outside.
The parts sit in the middle.

![KiCad close-up of the parts](docs/images/kicad/pcb-parts-closeup.png)

<sub>Close-up of the parts: U1 (XQFN-8, 1.6 × 1.6 mm), C2 and R1 (0402), D1 (0603), and the empty C1 tuning
footprint above U1.</sub>

The artwork avoids anything that would weaken the antenna:

- The edge spots that sit over the coil are silkscreen only, with no copper.
- Each gold ring has a ~1.1 mm gap, so it doesn't form a closed loop. A closed copper ring would act like a shorted
  turn and absorb the phone's field.

## Antenna

| | |
|---|---|
| Layer | B.Cu (same side as the tag), Archimedean spiral |
| Turns | 6.02 |
| Track / gap | 0.30 mm / 0.30 mm |
| Outer copper radius | 18.8 mm (0.7 mm in from the board edge) |
| Inductance | **2.53 µH** (current-sheet formula). Three other methods agree within ±5%. |
| Resonance | 14.8 / **13.9** / 13.2 MHz with the tag's min / typ / max capacitance |

The resonance sits slightly above 13.56 MHz on purpose: a hand or phone nearby pulls the frequency down. The full
derivation, the cross-checks and the tuning procedure are in
[boards/poker-chip/ANTENNA.md](boards/poker-chip/ANTENNA.md). You can rerun the numbers with
[`coil_calc.py`](boards/poker-chip/coil_calc.py):

```bash
cd boards/poker-chip
python3 coil_calc.py poker-chip.kicad_pcb   # the routed-copper check needs numpy
```

## Bill of materials

| Ref | Part | Package | Value | LCSC |
|---|---|---|---|---|
| U1 | NXP NT3H2111W0FHKH | XQFN-8 1.6 × 1.6 mm | NFC tag | [C710403](https://jlcpcb.com/parts/componentSearch?searchTxt=C710403) |
| C2 | Samsung CL05B224KO5NNNC | 0402 | 220 nF X7R 16 V | [C16772](https://jlcpcb.com/parts/componentSearch?searchTxt=C16772) |
| R1 | UNI-ROYAL 0402WGF1001TCE | 0402 | 1 kΩ | [C11702](https://jlcpcb.com/parts/componentSearch?searchTxt=C11702) |
| D1 | Hubei KENTO KT-0603R | 0603 | Red LED | [C2286](https://jlcpcb.com/parts/componentSearch?searchTxt=C2286) |
| C1 | *(not fitted)* | 0402 | Tuning capacitor | — |
| AE1 | Copper on the PCB | — | 2.53 µH coil | — |

## Ordering from JLCPCB

Everything JLCPCB needs is in [`mfg/jlcpcb-20261202/poker-chip/`](mfg/jlcpcb-20261202/poker-chip/):

| File | What it is |
|---|---|
| `poker-chip-gerbers-JLCPCB.zip` | Gerbers (9 layers), drill file and Gerber job file. Upload this. |
| `poker-chip-BOM-JLCPCB.csv` | Bill of materials for assembly |
| `poker-chip-CPL-JLCPCB.csv` | Part placement file (positions and rotations) for assembly |
| `gerbers/` | The same Gerbers unzipped, for viewing |
| `drc.rpt` | KiCad DRC report: 0 violations, 0 unconnected pads |

1. Upload `poker-chip-gerbers-JLCPCB.zip` at [jlcpcb.com](https://jlcpcb.com/).
2. Choose these PCB options: **2 layers, 1.6 mm, green solder mask, white silkscreen, ENIG, 1 oz copper**.
3. Turn on **PCB Assembly**, choose **Economic** and the **bottom side**, then upload the BOM and CPL files.
   Add a remark that C1 is intentionally not fitted.
4. In the placement preview, check that:
   - C1's pads above U1 are empty.
   - U1's pin 1 is on the corner with the white triangle.
   - R1 and C2 sit stacked to the right of U1.
   - D1 is furthest right, with its cathode (−) toward C2.

**Tooling holes.** Economic assembly needs tooling holes, and the board has none, so JLCPCB drills two 1.15 mm
non-plated holes through the chip. These holes show on both faces. On the first order they sat inside the
dashed ring, one near the diamond and one near the heart, clear of the coil, the artwork and the parts. The
alternative is Standard assembly, which costs more. It needs a board of at least 70 × 70 mm, so the chips ship
in a panel with breakaway tabs on their edges. The first order used Economic assembly with JLCPCB's holes.

U1 is an "extended" part at JLCPCB, so there's a one-off loading fee for it. The other three are JLCPCB
basic parts. The first order was 20 boards.

## Writing data to a chip

### 1. Format each new chip (once)

NXP ships the NT3H2111 unformatted. Its Capability Container (page 3) is all zeros, and the datasheet says
NDEF can only be written after those bytes are set. Until then an iPhone says the tag is **"not supported"**
when you try to write to it. That message means the phone did reach the chip, so the antenna is fine.

To format a chip, write two pages with raw NFC commands. In NFC Tools (wakdev, free on iOS and Android):

1. Go to **Other → Advanced NFC commands** and accept the warning.
2. Enter both commands, separated by a comma:

   ```
   A2:04:03:00:FE:00, A2:03:E1:10:6D:00
   ```

   The first writes an empty NDEF message to page 4. The second writes the Capability Container
   `E1 10 6D 00` to page 3: NDEF v1.0, 872 bytes, read/write.
3. Send, and hold the chip still on the back of the phone until the scan finishes. iOS may report an error
   even when the write worked, so check with **Read**: the chip should now show as NDEF and writable.

If the chip still isn't recognised, the app may need the CRC added by hand. These are the same two commands
with their ISO 14443-A CRC on the end:

```
A2:04:03:00:FE:00:E2:51, A2:03:E1:10:6D:00:62:5A
```

> **Careful:** page 3 is one-time programmable. Its bits can be set but never cleared, so type it exactly.
> The last byte must be `00`. `0F` makes the chip permanently read-only. Try one chip before doing a batch.

Smart NFC on iOS can also format blank Type 2 tags from its Advanced section without typing hex.

### 2. Write the contents

Once a chip is formatted, any NFC writing app can store an NDEF record on it, for example NFC Tools or
NXP TagWriter. Typical contents:

- **Text**, such as `100`, so the phone shows the chip's value.
- **A URL**, such as a page that shows the chip's value or tracks a game.

After that, phones read the chip with a tap. Android shows both text and URL records. iPhones open URL records
from the background, but plain text needs an NFC reader app. The tag can be password-protected or locked permanently. See NXP's NT3H2111 datasheet
before locking chips you might want to rewrite later.

## Repository layout

```
.
├── boards/poker-chip/            KiCad project
│   ├── poker-chip.kicad_pro/_sch/_pcb/_dru
│   ├── poker-chip.fab.json       Fab and assembly options (layers, colors, parts)
│   ├── lib/                      Project symbols, footprints (tag, coil) and the 3D model for the tag
│   ├── ANTENNA.md                Coil design and tuning notes
│   ├── coil_calc.py              Inductance and resonance calculator
│   └── make_poker_chip.py        Script that generated the first board (artwork and coil)
├── docs/
│   ├── smart-chip-system.md      Design spec
│   ├── images/                   KiCad and Blender renders and GIF previews used in this README
│   └── videos/                   Rendered MP4 clips
├── mfg/jlcpcb-20261202/          JLCPCB Gerbers, BOM and CPL
└── blender/
    ├── poker-chip-scene.blend    The product-shot scene (textures packed)
    ├── render_videos.py          Sets up and renders the video clips
    └── encode_video.py           Turns rendered frames into an MP4
```

## Working on the design

The KiCad files were last saved by a **KiCad 10.99 nightly** (file format `20261031`). Open them in that or a newer
KiCad. Older stable versions will refuse to open them. The Gerbers, BOM and CPL work in any viewer.

**Regenerating the JLCPCB outputs** after changing the board:

```bash
cd boards/poker-chip
OUT=../../mfg/jlcpcb-$(date +%Y%m%d)/poker-chip
mkdir -p $OUT/gerbers

kicad-cli pcb drc --severity-error --exit-code-violations -o $OUT/drc.rpt poker-chip.kicad_pcb
kicad-cli pcb export gerbers --layers F.Cu,B.Cu,F.Paste,B.Paste,F.SilkS,B.SilkS,F.Mask,B.Mask,Edge.Cuts \
  --subtract-soldermask --use-drill-file-origin -o $OUT/gerbers/ poker-chip.kicad_pcb
kicad-cli pcb export drill --format excellon --drill-origin plot --excellon-units mm \
  --excellon-zeros-format decimal --excellon-separate-th -o $OUT/gerbers/ poker-chip.kicad_pcb
kicad-cli pcb export pos --side both --format csv --units mm --exclude-dnp -o $OUT/pos.csv poker-chip.kicad_pcb
```

Then zip the `gerbers/` folder. Convert `pos.csv` into JLCPCB's CPL columns (`Designator, Mid X, Mid Y, Layer,
Rotation`), and update the BOM (`Comment, Designator, Footprint, LCSC Part #`) if any parts changed.

**Changing the coil:** `make_poker_chip.py` generated the board's artwork and coil from scratch. It doesn't know about
the LED parts or the routing, which were added in KiCad afterwards. Use it to recalculate a different coil (change
`COIL_TURNS` etc.), then copy the new coil footprint into the live board, not the whole generated board. It needs
KiCad's stock footprint libraries; set `KICAD_FP_DIR` if they aren't found automatically. It also rewrites the
coil footprint in `lib/poker-chip.pretty/`, so run it on a branch or a copy.

```bash
python3 make_poker_chip.py /tmp/new-chip.kicad_pcb 500   # second argument: the denomination printed on the chip
```

## Renders and videos

- **KiCad renders** (`docs/images/kicad/`) come from `kicad-cli pcb render` using the board's own colors.
  The schematic is exported with `kicad-cli sch export svg`.
- **Product shots** (`docs/images/blender/`) were rendered in Blender 5.3 with Cycles. Claude Code built the scene
  through the official [Blender MCP server](https://projects.blender.org/lab/blender_mcp). The board isn't a generic
  stand-in: KiCad's real copper, solder mask and silkscreen layers decide where the render shows gold, green mask and
  white print, with small height differences between the layers. The parts are KiCad's 3D models in their real
  positions. [`blender/poker-chip-scene.blend`](blender/poker-chip-scene.blend) has everything packed in. Open it to
  re-render or try other angles. The cameras are:
  - `Cam_Phone`: the hero shot. The generic, unbranded phone and its screen are in the `PhoneShot` collection.
    The file opens in this setup, with the felt-side lit chip (`FlippedChip`) hidden because the phone covers it.
  - `Cam_Macro`, `Cam_TopDown` and `Cam_Low`: the other shots. For these, hide `PhoneShot` and show `FlippedChip`.
  - `Cam_Hero`: an earlier table shot that isn't used in this README.

  The stacked chips in the background are bare boards without parts, so they stack flat.
- **Videos** (`docs/videos/`) come from the same scene. [`render_videos.py`](blender/render_videos.py) adds each
  clip's animation, camera and lights when it runs, so the saved `.blend` stays a stills scene. The tap clip animates
  the LED and the phone screen too. [`encode_video.py`](blender/encode_video.py) uses Blender's built-in FFmpeg to turn
  the frames into an MP4, so no separate ffmpeg install is needed:

  ```bash
  blender -b blender/poker-chip-scene.blend --python blender/render_videos.py -- tap anim /tmp/frames
  blender -b --factory-startup --python blender/encode_video.py -- /tmp/frames/tap docs/videos/royalflux-tap.mp4
  ```

  The clips use 96 samples per frame at 1920 × 1080. On an M5 Pro GPU each frame took about 7–13 s.

## License

Copyright © 2026 Ali Ashrafy.

RoyalFlux is open hardware, released under the
[CERN Open Hardware Licence Version 2 – Permissive](LICENSE) (`SPDX-License-Identifier: CERN-OHL-P-2.0`). You can use,
modify, make and sell products based on this design, including in closed products. Keep the copyright and licence
notices with the source files.

The design is provided as-is, without warranty. See the [LICENSE](LICENSE) for the full terms.
