# RMO Rev A hardware build · design specification

## Layer map

The fixed indicator positions are drawn from the public Crimson OS SILO_INDEX, not from live agent state. D1 at the upper-right 15° from top when viewed from the front, clockwise D2–D12; align by PCB numbers and the case orientation mark. The firmware demo uses illuminated positions only as selected note indices; it does not attest to any layer health.

| Layer | Meaning | U1 pin / output |
|---|---|---|
| 1 | Users | 26 / GPA5 |
| 2 | Nature | 25 / GPA4 |
| 3 | Living systems | 24 / GPA3 |
| 4 | Human body | 23 / GPA2 |
| 5 | Kinetic ops | 22 / GPA1 |
| 6 | Money | 21 / GPA0 |
| 7 | N.E.O. Spacedock | 6 / GPB5 |
| 8 | Gas | 5 / GPB4 |
| 9 | Liquid | 4 / GPB3 |
| 10 | Crystal | 3 / GPB2 |
| 11 | Cognition | 2 / GPB1 |
| 12 | Logos | 1 / GPB0 |

## Module wiring and design choices

Use a USB-connected [Adafruit ESP32-S3 Feather #5477](https://www.adafruit.com/product/5477) and compatible CircuitPython UF2/library bundle. Check [pinout](https://learn.adafruit.com/adafruit-esp32-s3-feather/pinouts) and [power management](https://learn.adafruit.com/adafruit-esp32-s3-feather/power-management) against the actual board revision. Use the onboard regulator only within its rated loading; USB bench power first. All ring logic is 3.3 V; **never feed 5 V** to J1 or I²C. The ring J1 PH connector is **not** a standard STEMMA QT harness. Check continuity by pin number before connecting. One compatible I²C pull-up pair to 3.3 V is required (e.g. 4.7 kΩ if none provided on controller/display; inspect sum of pull-ups, bus capacitance, and rise time).

| Ring J1 | Feather pad | Signal |
|---|---|---|
| 1 | GND | GND |
| 2 | 3V / regulated 3.3 V | VDD_3V3 |
| 3 | SDA | I²C data |
| 4 | SCL | I²C clock |

OLED: 128×64 SSD1306 I²C breakout with **3.3 V-compatible** logic and verified address strap (firmware default 0x3D; change to measured address if needed). Wire in parallel to 3V/GND/SDA/SCL. Example [128×64 OLED product](https://www.adafruit.com/product/326). Connect the normally-open momentary switch between D5 and GND; software enables pull-up and debounces. Thumbprint aperture is a placeholder; fit a blank nonconductive insert until qualified. Candidate future sensor [DFRobot SEN0348](https://wiki.dfrobot.com/sen0348/), subject to exact module voltage/pinout verification, local enrollment/secure-storage and spoofing evaluation; it is **not wired** in this revision. Keep UART available for the future. No biometric data collection in this build.

[MCP23017 datasheet](https://www.microchip.com/en-us/product/MCP23017): 3.3 V VDD, three address pins tied low (0x20), reset pull-up R13, 100 nF local decoupling + 4.7 µF bulk. I/O starts input after power-on reset; initialize output latches low before changing direction. LEDs source from GPIO through 1 kΩ, then to GND. For a 1.6–2.2 V red LED at 3.3 V nominal, ideal resistor current 1.1–1.7 mA per channel (<=20.4 mA total nominal with all 12 on); actual current and optical visibility depend on Vf and VOH, check part ratings and measure. Firmware normally lights at most one LED, and off for unsigned local notes. Loss of communication may leave an LED latched until power cycle; no light asserts authorization or verified status.

Procurement categories: 1 controller module, 1 OLED module, 1 normally-open pushbutton, 1 JST-PH keyed custom harness, 12 optional light pipes (4 mm bore), 2-layer ring and BOM components, 5 printed dielectric parts, M2.5 bolts/nuts and nonconductive washers in measured lengths, 3 carrier pilot fasteners, insulating PCB edge shims, nonconductive standoffs/straps and USB cable. SGI-004 analog assembly has its own BOM upstream. This is a suggested BOM, not confirmed inventory, quote, or purchase.

## Manufacturing and mechanical integration
- Ring: 80 mm circular FR-4 routed outline; nominal 1.6 mm thickness, 2 layers, 1 oz external copper, both-side mask, lead-free finish. Review fabrication ZIP in CAM viewer and verify vendor limits; no mechanical drill holes. J1 through-hole hand install. SMD placement origin/rotation is KiCad absolute mm; verify rotation, LED polarity, footprint pin 1 orientation and supplier assembly requirements. No vendor DFM or quote.
- 94 mm diameter enclosure, 82 mm nominal ring cavity and 77 mm ledge opening. The 80 mm board fits nominally with 1 mm radial clearance. Board face up at body z=3 mm. Use insulating removable edge shims and nonconductive retainers with measured clearance (not supplied as final hardware); do not clamp tracks or drill the PCB. Twelve front 4 mm bores on radius 34 mm align with LED centers; light pipes require cutting to measured LED-to-face depth. Body's side cutout is a harness/USB relief, not a certified strain relief.
- Face standoffs extend 8 mm below face, carrier fastens to them from below. OLED window (28×15 mm) and 12 mm central button hole are **nominal openings**, not manufacturer mounting geometry. Attach modules with adjustable straps/standoffs/bezels after fitting actual board dimensions. Fingerprint aperture is offset below button. Place module hardware so that the status-ring IC, harness header and controls do not collide; if physical fit fails, adjust SCAD parameters and reprint. Print face with visible side on build plate or use supports as needed. Four aligned 2.7 mm perimeter holes at r44 for M2.5 hardware. Select actual bolt lengths after print; use nonconductive retainers/insulation around coupon. The cassette is removable without rewiring the digital board; keep rear cover installed in transit and remove cassette to measure analog coupon bare on an insulating fixture.
- Baseline build is USB-powered. No internal battery enclosure, cell installation, charging, waterproofing or thermal rating is claimed. For portable bench testing use an intact certified USB power bank externally. A later revision can use the controller's documented charger with a verified compatible protected single-cell pack and a purpose-designed enclosure, only after thermal/charge/strain relief tests. No exposed cell, improvised charging, or battery-only soldering.

## Firmware and continuity

Install the matching CircuitPython image and Adafruit SSD1306 library dependencies on the actual Feather; copy code.py and rmo_core.py to the CIRCUITPY volume. Copy remnant.demo.json as remnant.json for a synthetic sequence. Or make a **non-sensitive** local note on an isolated host:
```sh
python firmware/make_packet.py --note "Open the printed work order." --note "Check the evidence before proceeding." --out remnant.json
```
Copy that file to CIRCUITPY/remnant.json with operator supervision; physical button cycles notes; restart returns to first note. Offline flash retention is expected by design, not tested yet. Unsigned notes are always labeled unverified; the display does not establish source identity, freshness or authority. No OS tasks, personal records, secrets, credentials, biometric templates, or sensitive directives should be placed on the prototype. Invalid/absent file falls back to safe empty guidance. No network, live host integration or model invocation. Future protocol must provide signed, expiry-bound operator-approved snapshots; secure key provisioning, anti-rollback, trusted time and authenticated host receipt; absent verified context must fail closed. This research branch does not introduce any new infrastructure service or production dependency.
