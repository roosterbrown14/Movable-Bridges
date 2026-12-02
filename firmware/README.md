# Firmware: `bridge_controller`

One Arduino Uno sketch for all ten bridges. Wiring is in [`electronics/`](../electronics/README.md).

| File | Purpose |
|---|---|
| `bridge_controller/bridge_controller.ino` | State machine: homing, warning, opening, open, closing, held, fault; serial commands; EEPROM calibration |
| `bridge_controller/config.h` | Pin map and the ten motion profiles (crank rotation per opening, extra gear ratio, direction, speed, acceleration, warning time) |
| `bridge_controller/stepper.h/.cpp` | Non-blocking half-step driver for 28BYJ-48 + ULN2003 with trapezoidal acceleration (no library needed) |
| `bridge_controller/inputs.h/.cpp` | Debounced buttons and limit switches; latched, interrupt-driven E-stop |
| `bridge_controller/signals.h/.cpp` | Traffic lights and buzzer patterns |

No external libraries are needed (EEPROM is part of the AVR core).

## Upload

**Arduino IDE:** open `bridge_controller/bridge_controller.ino`, change `#define BRIDGE_ID 1` in `config.h` to your
bridge (1-10), select *Arduino Uno*, and upload.

**arduino-cli:**

```bash
arduino-cli core install arduino:avr
arduino-cli compile -b arduino:avr:uno --build-property "compiler.cpp.extra_flags=-DBRIDGE_ID=4" firmware/bridge_controller
arduino-cli upload  -b arduino:avr:uno -p /dev/ttyACM0 --build-property "compiler.cpp.extra_flags=-DBRIDGE_ID=4" firmware/bridge_controller
```

All ten profiles compile without warnings: about 8.8 kB of flash (27 %) and 435 bytes of RAM (21 %).
`tests/test_firmware.py` checks this.

## Operating

| Input | Effect |
|---|---|
| Power-up | Homes slowly toward "closed" until the CLOSED limit switch |
| Hold OPEN for 1 s | Warning (3-4 s), then opens to the OPEN limit / calibrated travel |
| Hold CLOSE | Warning, then closes to the CLOSED limit |
| OPEN or CLOSE while moving | Controlled stop (HELD); hold either button to continue |
| E-stop | Immediate halt, coils off, FAULT. Release the E-stop and hold CLOSE for 2 s to re-home |
| Serial `o` `c` `s` `?` `k` `r` | Open / close / stop / status / save open position / reset fault |

## Testing the firmware without a bridge

1. Wire only the motor, the switches and the lights on the bench.
2. Press the CLOSED limit by hand during homing: the state goes to CLOSED and the green light comes on.
3. Hold OPEN for 1 s: red flashing and beeping, then the motor runs. Press the OPEN limit by hand: OPEN.
4. Pull the E-stop while moving: the motor stops instantly and the red light flashes fast.
5. Leave both limits unpressed and open: after 125 % of the travel the controller faults ("timeout").
