# RMO-HW-001 — Remnant Memory Object · Rev A

**Crimson OS / Crimson University · Matthew Scott Gibson · 2026-12-25**  
**Research program:** L7 N.E.O. Spacedock (hardware), with L1 operator interface and L8–L12 provenance boundaries. **Register: DESIGNED / LIQUID.**  
**Status:** design prototype; no assembled hardware, physical measurements, independent qualification, production promotion, or claims of analog memory.

The original RMO vision is a pocketable, challenge-coin-inspired continuity device: a local remnant of the operator's next direction, a twelve-layer indicator ring and a human-controlled physical interface. Rev A turns that vision into an editable electronics and mechanical design. It incorporates the independently specified SGI-004 analog coupling network as a **removable research coupon**, not as a storage device or authentication mechanism. The public RMO concept predates SGI-004 ([October 2025 public reference](https://x.com/MattGibsonMusic/status/1981755670501417240)); the private historical archive is not reproduced here.

![RMO circular status PCB — top copper and silkscreen](hardware/ring/drawings/ring.svg)

## What is actually designed

| Subassembly | Rev A | Status |
|---|---|---|
| Digital status board | 80 mm circular 2-layer PCB, 12 red LEDs and MCP23017 3.3 V I²C expander | Routed KiCad files, manufacturing exports, clean scoped ERC/DRC/parity |
| Embedded controller | Adafruit ESP32-S3 Feather #5477, OLED, physical central button, flash-resident notes | Module harness specified; CircuitPython prototype and desktop policy tests; no physical test |
| Enclosure | 94 mm diameter, 28 mm height without cassette, 43 mm height with 12 mm cassette and 3 mm rear cover | Parametric OpenSCAD and five mesh-checked STLs; fit/print not tested |
| Analog board | Original 64 mm SGI-004 Rev A 13 LC sites, common capacitive bus | Unmodified manufacturing ZIP verified against frozen upstream Git blob |
| Thumbprint binding | Reserved 22 mm aperture and optional module integration investigation | Not implemented, not authentication |
| Local intelligence | Offline unverified notes and deterministic demo, no embedded general-purpose LLM | Prototype only; model execution not established |
| Power | USB-first, separate external certified USB power bank if necessary | No integrated battery in Rev A; battery, charger integration, enclosure thermal qualification deferred |

The two boards are electrically independent. The analog board has no supply, MCU or digital data connection. Its 13 sites and 12-dimensional dark subspace are **not** the twelve software status layers. Nothing in the prototype claims they encode, write, or retain user memory; that hypothesis requires a separately defined physical state, encoding, perturbation, readout, retention, and control experiment. The flash notes are ordinary digital storage.

## Files

- [Hardware architecture, module wiring, parts and assembly](HARDWARE.md)
- [Scientific and first-article acceptance protocol](BENCH_PROTOCOL.md)
- [Ring schematic](hardware/ring/RMO_Ring_RevA.kicad_sch) / [layout](hardware/ring/RMO_Ring_RevA.kicad_pcb) / [project](hardware/ring/RMO_Ring_RevA.kicad_pro) / [schematic PDF](hardware/ring/drawings/schematic.pdf)
- [Ring Gerber/Excellon fabrication ZIP](hardware/ring/RMO_Ring_RevA_Fabrication.zip) / [BOM](hardware/ring/BOM.csv) / [placements](hardware/ring/fab/positions.csv)
- [Mechanical design](mechanical/rmo.scad), [body](mechanical/body.stl), [face](mechanical/face.stl), [carrier](mechanical/carrier.stl), [cassette](mechanical/cassette.stl), [rear lid](mechanical/rear.stl)
- [Firmware](firmware/code.py), [packet reader and LED mapping](firmware/rmo_core.py), [local-note packer](firmware/make_packet.py), [demo](firmware/remnant.demo.json), [protocol schema](protocol/remnant.demo.schema.json)
- [SGI-004 unchanged fabrication ZIP](hardware/sgi004_reference/SGI004_RevA_Fabrication.zip) and [upstream frozen source](https://github.com/ultranetcommand-neo/logos-invariant/tree/b5b0eaacd282d1f5da65648c473d7d25a720db6e/research/shared-geometric-invariant-004-pcb)
- [Evidence and reproducibility](evidence/) · [SHA256SUMS.txt](SHA256SUMS.txt)

## Verification

Run from this directory:
```sh
python -m unittest discover -s firmware -v
python verify_design.py
python mechanical/check_meshes.py
sha256sum -c SHA256SUMS.txt
```

KiCad 10.0.8 project-rule ERC: zero messages; DRC + schematic parity: zero violations, zero unconnected, zero parity issues. The reports list ignored checks transparently. Seven firmware policy tests pass in CPython; no CircuitPython device execution has been performed. Five STL meshes have zero edges with non-two triangle incidence; this is a mesh-topology check, not proof of mechanical fit or structural safety. Cabling, module mounting, optical pipes, accessibility, battery, thermal behavior, EMI, authentication and SGI analog measurements require first-article review. Never infer hardware readiness from CAD checks.

**Human at Root.** This experimental branch adds research assets only. It does not modify the Crimson OS live control plane, authority model, Hold X-03 or main branch.
