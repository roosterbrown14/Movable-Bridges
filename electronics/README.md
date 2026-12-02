# Electronics (optional automation)

Every bridge is designed for **manual operation** with a hand crank. This optional kit lets an Arduino Uno and one
or two 28BYJ-48 steppers replace the crank, with traffic lights, a buzzer, limit switches and an emergency stop. One
controller design and one sketch ([`firmware/bridge_controller`](../firmware/bridge_controller/)) serve all ten
bridges; a compile-time profile selects the bridge.

**Why an Uno:** it is the default board for these projects, it has enough I/O for two ULN2003 drivers (8 pins) plus
switches and lights, and its 5 V logic matches the 28BYJ-48 / ULN2003 boards directly. A smaller board (Nano) works
too with the same pin numbers; nothing here needs an ESP32's extra speed or Wi-Fi.

![wiring](wiring/wiring_diagram.png)

![power](schematics/power_distribution.png)

## Pin assignment

| Arduino pin | Function | Connection | Notes |
|---|---|---|---|
| D8, D9, D10, D11 | Motor A IN1-IN4 | ULN2003 board A | every bridge |
| D4, D5, D6, D7 | Motor B IN1-IN4 | ULN2003 board B | D02 (second leaf), D07 (second string) |
| D2 | E-stop sense | E-stop pole 1 (NC) to GND | interrupt; open contact or a broken wire = stop |
| D3 | Limit switch "closed" | NO micro-switch to GND | pressed when fully closed |
| D12 | Limit switch "open" | NO micro-switch to GND | pressed when fully open |
| A0 | OPEN button | NO push button to GND | hold 1 s to confirm (locks pulled?) |
| A1 | CLOSE button | NO push button to GND | |
| A2 | Red traffic light | LED + 220 ohm to GND | bridge moving / open |
| A3 | Green traffic light | LED + 220 ohm to GND | closed |
| A4 | Buzzer | active 5 V buzzer to GND | warning before movement |
| 5V / GND | Logic supply | from the 5 V supply **before** the E-stop | so the controller still reports the stop |

## Motors and drivers

| Item | Specification | Notes |
|---|---|---|
| 28BYJ-48 (5 V) | unipolar stepper, 64:1 gearbox, 4096 half-steps / rev | about 34 mN m pull-in at low speed; we use **30 N mm** as the usable value |
| ULN2003 board | 7-channel Darlington, 500 mA per channel | supplied with most 28BYJ-48 kits |
| Speed | 500-800 half-steps / s, about 7-12 rpm at the output | the firmware ramps up and down |

The torque needed at each bridge's crank is in its README (`charts/opening_torque.png`). Bridges needing more than
about 30 N mm (D01, D07, and D09 for margin) need an extra printed 3:1 spur reduction between motor and crank shaft
(a 12T pinion on the motor driving a 36T gear on the crank shaft). The firmware profile's `extraRatio` accounts for it.

## Power budget

| Load | Current |
|---|---|
| Arduino Uno | 50 mA |
| Each 28BYJ-48 while moving (2 coils on, half-step) | about 170 mA |
| LEDs (2 x 10 mA) + buzzer (25 mA) | 45 mA |
| **One-motor bridge, moving** | **about 270 mA** |
| **Two-motor bridge, moving** | **about 440 mA** |

Supply: a **5 V 2 A** USB charger or wall adapter, through a **1 A polyfuse**. Holding open keeps the coils energised
(about 170 mA per motor); closed, the coils are switched off.

## Protection

* **E-stop:** a latching, normally closed, 2-pole mushroom switch. Pole 2 cuts motor power directly; pole 1 tells the
  Arduino, which halts and latches FAULT. Recovery: release the E-stop, then hold CLOSE for 2 s; the bridge re-homes.
* **Limit switches** at both ends of travel, plus a **timeout**: a fault is raised if a switch is not reached within
  125 % of the expected travel. That catches a jam, a forgotten lock bolt or a slipped string.
* **Warning period** of 3-4 s (flashing red light and buzzer) before any movement.
* **Polyfuse** limits the current from a short or a stalled pair of motors.

## Bill of materials (automation kit, CAD estimates)

| Part | Qty | Est. CAD | Supplier |
|---|---|---|---|
| Arduino Uno R3 (or compatible) | 1 | $12-35 | Amazon.ca / Elegoo / Arduino Store |
| 28BYJ-48 5 V + ULN2003 board (kit) | 1-2 | $4 each | Amazon.ca / AliExpress |
| Latching mushroom E-stop, 2-pole NC (22 mm) | 1 | $6 | Amazon.ca |
| Micro limit switches (KW11 / V-156) | 2 | $1 | Amazon.ca |
| Push buttons 12 mm | 2 | $1 | |
| LEDs red + green, 220 ohm resistors | 2 + 2 | $0.50 | |
| Active buzzer 5 V | 1 | $1 | |
| 1 A resettable polyfuse | 1 | $0.50 | |
| 5 V 2 A USB supply + cable / terminal adapter | 1 | $8 | |
| Dupont jumper wires, small breadboard | 1 set | $6 | |

Product links are not listed because no specific listing was verified. Any equivalent part works.

## Calibration

1. Mount the limit switches so they click about 1 mm before the hard stop at each end.
2. Upload with the right `BRIDGE_ID` (see the [firmware README](../firmware/README.md)), open the serial monitor at
   115 200 baud, and check `?` shows the limit switches changing as you press them.
3. Disconnect the strings or gears from the bridge, run `o`, and check the motor turns the right way for "open". If not,
   flip `dirA` / `dirB` for that profile in `config.h`.
4. Reconnect, run `o`, stop with `s` exactly at the fully open position, and save it with `k` (stored in EEPROM).
