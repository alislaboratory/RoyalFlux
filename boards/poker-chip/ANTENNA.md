# NFC coil — poker chip

Tag: NXP NT3H2111W0FHKH (NTAG I2C plus 1k, ISO 14443A / NFC Forum Type 2), bottom side, centre.
Spec: `docs/smart-chip-system.md`. Numbers below come from `coil_calc.py` (run `python3 coil_calc.py poker-chip.kicad_pcb`;
the routed-copper check needs numpy).

## Coil (AE1, footprint `poker-chip:NFC_Coil_6T_W0.3_S0.3_D37.6mm`)

| | |
|---|---|
| Layer | B.Cu (same side as the IC), Archimedean spiral, 4° segments |
| Turns | 6.02 (6 full turns + 8° so the two ends sit either side of 12 o'clock) |
| Track / space / pitch | 0.30 mm / 0.30 mm / 0.60 mm, 1 oz copper |
| Outer copper edge | r = 18.8 mm (0.7 mm from the 39 mm board edge) |
| Inner copper edge | r ≈ 14.9 mm (gold ring is r 13.2–14.0, so 0.9 mm clear) |
| Ends | pad 1 = inner end (LB), lead goes inward on B.Cu through the gap in the back gold ring;<br>pad 2 = outer end, 0.6/0.3 mm via → 0.3 mm F.Cu crossover over the turns (through the gap in the front gold ring) → via at r = 11 mm → LA on B.Cu |
| Net tie | footprint has `net_tie_pad_groups "1,2"`, so DRC accepts the spiral joining LA and LB |

## Inductance

Current-sheet formula for a circular planar spiral (Mohan et al., 1999):

L = μ0 · N² · d_avg · c1/2 · [ln(c2/ρ) + c3·ρ + c4·ρ²], circular: c1 = 1.00, c2 = 2.46, c3 = 0, c4 = 0.20

- d_out = 37.60 mm, d_in = 2·(18.8 − 6.022·0.30 − 5.022·0.30) = 30.97 mm
- d_avg = 34.29 mm, ρ = (d_out − d_in)/(d_out + d_in) = 0.097
- L = 4π·10⁻⁷ · 6.022² · 0.03429 · 0.5 · [ln(2.46/0.097) + 0.20·0.097²] = **2.53 µH**

Cross-checks:

| Method | L |
|---|---|
| Current sheet (above) | 2.53 µH |
| Wheeler flat spiral, L[µH] = a²N²/(8a + 11c), a = mean radius, c = winding width (inches) | 2.42 µH |
| 6 concentric rings, Maxwell mutual inductance + GMD self term | 2.48 µH |
| Neumann integral over the routed copper (spiral + crossover + leads) | 2.54 µH |

Design value: **L ≈ 2.53 µH** (target 2.5–2.7 µH).

## Resonance

f0 = 1 / (2π·√(L·C)), C = Ci (NT3H2111, LA–LB, datasheet 44 / 50 / 56 pF) + ≈1.5 pF parasitic (turn-to-turn, pads, leads; estimate)

| Ci | f0 |
|---|---|
| 44 pF (min) | 14.8 MHz |
| **50 pF (typ)** | **13.9 MHz** |
| 56 pF (max) | 13.2 MHz |

Typical part: unloaded single tag at ~13.9 MHz, a bit above 13.56 MHz as intended (a hand or phone nearby pulls it down).

## Tuning

C1 (0402, DNP) sits across LA/LB next to the IC. It can only lower f0: ΔC ≈ 2·C·Δf/f, so each 1 pF of C1 lowers f0 by about 0.13 MHz.
Measure the first boards with a VNA plus loop probe, or watch the read range on a phone, before fitting anything.
If f0 comes out low (high-Ci parts, or detuning from the ENIG art), the only fix is fewer turns: change `COIL_TURNS` in
`make_poker_chip.py` and update the coil footprint.

## Copper near the coil

- Edge spots over the coil band are white silkscreen only (no copper, no mask opening).
- Inner ENIG ring: one ~1.1 mm gap per face (front gap at the crossover, back gap at the inner lead), so there is no shorted turn.
- ENIG suits (inside r ≈ 10.5 mm) and the tented vias are small and sit well inside the coil.
