# NFC poker chip — spec

Goal: tap a chip on a phone and the phone reads it (NDEF: e.g. the chip's value and a link/text).

- Tag IC: **NXP NT3H2111W0FHKH** (NTAG I2C plus 1k, ISO 14443A / NFC Forum Type 2, XQFN-8 1.6x1.6 mm,
  ~0.5 mm tall, in the fab's stock). Read by every NFC phone (Android and iPhone). Passive: powered by the phone's field.
  Field-only operation: VCC, SDA, SCL → VSS; FD open. IC + DNP cap on the bottom, centre.
- Tap LED: the tag's energy-harvesting output VOUT (always on in field, ~2 V typ, up to 5 mA; datasheet §8.6)
  drives R1 1 kΩ → D1 red 0603 LED → VSS, so the LED lights while a phone powers the tag.
  C2 220 nF X7R on VOUT is the datasheet's required 150–220 nF output capacitor.
- Internal tuning capacitance ~50 pF → coil target ~2.5–2.7 µH so the single tag resonates at ~13.6–14 MHz.
  Add a DNP 0402 cap footprint across LA/LB for tuning.
- Coil: outer band of the 39 mm chip (built: 6.02 turns, 0.3/0.3 mm, B.Cu, ≈2.53 µH → ≈13.9 MHz typ; see
  boards/poker-chip/ANTENNA.md). No closed copper loops anywhere; no large copper over the coil band.
- NDEF content is written by the user with any phone NFC app (e.g. NXP TagWriter): value text and/or URL.
- Mat/reader: postponed.
