// config.h - pin map and per-bridge motion profiles.
// Select the bridge at compile time:  -DBRIDGE_ID=n  (1..10), default 1.
// arduino-cli compile -b arduino:avr:uno --build-property "compiler.cpp.extra_flags=-DBRIDGE_ID=4" firmware/bridge_controller
#pragma once
#include <Arduino.h>

#ifndef BRIDGE_ID
#define BRIDGE_ID 1
#endif

// ---------------------------------------------------------------- pins (Arduino Uno)
// Motor A (ULN2003 board 1)          Motor B (ULN2003 board 2, two-motor bridges only)
const uint8_t PIN_MA[4] = {8, 9, 10, 11};
const uint8_t PIN_MB[4] = {4, 5, 6, 7};
const uint8_t PIN_ESTOP       = 2;   // NC mushroom contact to GND: HIGH (open) = emergency stop
const uint8_t PIN_LIMIT_CLOSED = 3;  // NO micro-switch to GND, pressed (LOW) when the bridge is fully closed
const uint8_t PIN_LIMIT_OPEN   = 12; // NO micro-switch to GND, pressed (LOW) when fully open
const uint8_t PIN_BTN_OPEN  = A0;    // push button to GND
const uint8_t PIN_BTN_CLOSE = A1;    // push button to GND
const uint8_t PIN_LED_RED   = A2;    // road traffic light: red = bridge moving / open
const uint8_t PIN_LED_GREEN = A3;    // green = closed and locked
const uint8_t PIN_BUZZER    = A4;    // active 5 V buzzer
const uint8_t PIN_STATUS    = LED_BUILTIN;

// ---------------------------------------------------------------- motor constants
// 28BYJ-48 in half-step mode: 4096 half-steps per output-shaft revolution (64 x 63.68 gearbox, rounded).
const long HALF_STEPS_PER_REV = 4096;

struct Profile {
  const char *name;
  uint8_t motors;        // 1 or 2
  float   crankDeg;      // crank / drive-shaft rotation for a full opening (from the design analysis)
  float   extraRatio;    // additional printed reduction between motor and crank (1 = direct)
  int8_t  dirA;          // +1 / -1 so that "open" turns the right way
  int8_t  dirB;
  uint16_t maxSpeed;     // half-steps per second (28BYJ-48 is reliable up to ~800 at 5 V)
  uint16_t accel;        // half-steps per second^2
  uint16_t lagB;         // motor B starts this many half-steps after motor A (folding bridge sequencing)
  uint16_t warnMs;       // warning time (lights + buzzer) before moving
};

// crankDeg values are the input rotations computed in each design's data/opening_torque.csv
// extraRatio > 1 where the peak drive torque exceeds ~30 N mm (28BYJ-48 derated) - see each README.
const Profile PROFILES[10] = {
  // name                         m  crankDeg ratio dirA dirB speed accel lagB warn
  {"D01 single-leaf bascule",     1, 273.0f, 3.0f, +1,  +1,  700,  600,   0, 3000},
  {"D02 double-leaf bascule",     2, 455.0f, 1.0f, +1,  -1,  700,  600,   0, 3000},
  {"D03 vertical lift",           1, 325.0f, 1.0f, +1,  +1,  600,  500,   0, 3000},
  {"D04 centre-pivot swing",      1, 360.0f, 1.0f, -1,  +1,  600,  400,   0, 4000},
  {"D05 retractable sliding",     1, 1719.0f,1.0f, +1,  +1,  800,  600,   0, 4000},
  {"D06 rolling bascule",         1, 524.0f, 1.0f, +1,  +1,  700,  600,   0, 3000},
  {"D07 folding articulated",     2, 1075.0f,3.0f, +1,  +1,  600,  400, 800, 4000},
  {"D08 balance-beam drawbridge", 1, 709.0f, 1.0f, +1,  +1,  700,  600,   0, 3000},
  {"D09 tilting (eyelid)",        1, 150.0f, 3.0f, +1,  +1,  500,  400,   0, 4000},
  {"D10 telescoping",             1, 1001.0f,1.0f, +1,  +1,  800,  600,   0, 4000},
};

#if BRIDGE_ID < 1 || BRIDGE_ID > 10
#error "BRIDGE_ID must be 1..10"
#endif
static const Profile &PROFILE = PROFILES[BRIDGE_ID - 1];

// safety margins
const float TRAVEL_TIMEOUT_FACTOR = 1.25f;   // fault if a limit switch is not reached within 125 % of the nominal travel
const unsigned long DEBOUNCE_MS = 25;
