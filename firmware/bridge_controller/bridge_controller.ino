// bridge_controller.ino - optional automation for the ten movable bridges.
//
// Manual operation (hand crank) is the default for every bridge; this sketch lets a
// 28BYJ-48 stepper (or two) replace the crank.  Select the bridge with -DBRIDGE_ID=n.
//
// Behaviour
//   power-up      : HOMING - runs toward "closed" slowly until the CLOSED limit switch, then CLOSED
//   OPEN button   : CLOSED -> WARNING (lights + buzzer, PROFILE.warnMs) -> OPENING -> OPEN
//   CLOSE button  : OPEN   -> WARNING -> CLOSING -> CLOSED
//   either button while moving : controlled stop (HELD); press OPEN or CLOSE again to continue
//   E-stop        : immediate halt, coils off, FAULT until the E-stop is released AND CLOSE is held 2 s
//   timeout       : if a limit switch is not reached within 125 % of the expected travel -> FAULT
//
// Serial (115200): 'o' open, 'c' close, 's' stop, '?' status, 'k' save current position as the open
// position (calibration), 'r' reset fault (if the E-stop contact is closed).
//
// IMPORTANT: lock bolts / latches on the bridges are manual.  The firmware refuses to open unless the
// operator confirms (holding OPEN for 1 s) - pull the locks first.

#include <EEPROM.h>
#include "config.h"
#include "stepper.h"
#include "inputs.h"
#include "signals.h"

enum class State : uint8_t { Homing, Closed, WarnOpen, Opening, Open, WarnClose, Closing, Held, Fault };

HalfStepper motorA, motorB;
Debounced btnOpen, btnClose, limClosed, limOpen;
State state = State::Homing;
unsigned long stateAt = 0, openHeldSince = 0, closeHeldSince = 0;
long openSteps = 0;                 // half-steps from closed to open (motor A)
const int EE_MAGIC = 0x4B, EE_ADDR = 0;

const char *stateName(State s) {
  switch (s) {
    case State::Homing: return "HOMING";   case State::Closed: return "CLOSED";
    case State::WarnOpen: return "WARN_OPEN"; case State::Opening: return "OPENING";
    case State::Open: return "OPEN";       case State::WarnClose: return "WARN_CLOSE";
    case State::Closing: return "CLOSING"; case State::Held: return "HELD";
    default: return "FAULT";
  }
}

void enter(State s) {
  state = s;
  stateAt = millis();
  Serial.print(F("state ")); Serial.println(stateName(s));
  switch (s) {
    case State::Closed: signalsSet(Signal::Closed); motorA.release(); motorB.release(); break;
    case State::Open:   signalsSet(Signal::Open); break;              // keep coils energised to hold
    case State::WarnOpen: case State::WarnClose: signalsSet(Signal::Warning); break;
    case State::Fault:  signalsSet(Signal::Fault); motorA.halt(); motorB.halt(); break;
    default:            signalsSet(Signal::Moving); break;
  }
}

long nominalSteps() {
  return (long)(PROFILE.crankDeg / 360.0f * HALF_STEPS_PER_REV * PROFILE.extraRatio + 0.5f);
}

void loadCalibration() {
  openSteps = nominalSteps();
  if (EEPROM.read(EE_ADDR) == EE_MAGIC && EEPROM.read(EE_ADDR + 1) == BRIDGE_ID) {
    long v;
    EEPROM.get(EE_ADDR + 2, v);
    if (v > nominalSteps() / 2 && v < nominalSteps() * 2) openSteps = v;
  }
}

void saveCalibration(long v) {
  EEPROM.update(EE_ADDR, EE_MAGIC);
  EEPROM.update(EE_ADDR + 1, BRIDGE_ID);
  EEPROM.put(EE_ADDR + 2, v);
  openSteps = v;
}

// drive both motors toward "fraction" of the travel (0 = closed, 1 = open)
void commandTravel(float fraction) {
  long a = (long)(fraction * openSteps) * PROFILE.dirA;
  motorA.moveTo(a);
  if (PROFILE.motors == 2) motorB.moveTo((long)(fraction * openSteps) * PROFILE.dirB);
}

void runMotors() {
  motorA.run();
  if (PROFILE.motors == 2) {
    // optional lag for sequenced two-string bridges (folding bridge)
    long lead = labs(motorA.position());
    if (PROFILE.lagB == 0 || lead > PROFILE.lagB || state == State::Closing) motorB.run();
  }
}

void setup() {
  Serial.begin(115200);
  motorA.begin(PIN_MA);
  motorB.begin(PIN_MB);
  motorA.setLimits(PROFILE.maxSpeed, PROFILE.accel);
  motorB.setLimits(PROFILE.maxSpeed, PROFILE.accel);
  btnOpen.begin(PIN_BTN_OPEN, DEBOUNCE_MS);
  btnClose.begin(PIN_BTN_CLOSE, DEBOUNCE_MS);
  limClosed.begin(PIN_LIMIT_CLOSED, DEBOUNCE_MS);
  limOpen.begin(PIN_LIMIT_OPEN, DEBOUNCE_MS);
  signalsBegin();
  estop::begin(PIN_ESTOP);
  loadCalibration();
  Serial.print(F("Movable bridge controller - ")); Serial.println(PROFILE.name);
  Serial.print(F("open travel (half-steps): ")); Serial.println(openSteps);
  if (estop::latched()) { enter(State::Fault); return; }
  // homing: creep toward closed until the CLOSED limit switch (max 125 % of travel)
  motorA.setLimits(PROFILE.maxSpeed / 3, PROFILE.accel);
  motorB.setLimits(PROFILE.maxSpeed / 3, PROFILE.accel);
  motorA.setPosition((long)(openSteps * TRAVEL_TIMEOUT_FACTOR) * PROFILE.dirA);
  motorB.setPosition((long)(openSteps * TRAVEL_TIMEOUT_FACTOR) * PROFILE.dirB);
  commandTravel(0.0f);
  enter(State::Homing);
}

void handleSerial() {
  if (!Serial.available()) return;
  char c = Serial.read();
  switch (c) {
    case 'o': if (state == State::Closed || state == State::Held) enter(State::WarnOpen); break;
    case 'c': if (state == State::Open || state == State::Held) enter(State::WarnClose); break;
    case 's': motorA.stop(); motorB.stop(); enter(State::Held); break;
    case 'k': saveCalibration(labs(motorA.position())); Serial.print(F("saved open travel ")); Serial.println(openSteps); break;
    case 'r': if (state == State::Fault && estop::reset()) { enter(State::Homing); commandTravel(0.0f); } break;
    case '?':
      Serial.print(stateName(state)); Serial.print(F(" posA=")); Serial.print(motorA.position());
      Serial.print(F(" limC=")); Serial.print(limClosed.pressed()); Serial.print(F(" limO=")); Serial.print(limOpen.pressed());
      Serial.print(F(" estop=")); Serial.println(estop::latched());
      break;
  }
}

void loop() {
  btnOpen.update(); btnClose.update(); limClosed.update(); limOpen.update();
  signalsUpdate();
  handleSerial();

  if (estop::latched() && state != State::Fault) {
    Serial.println(F("EMERGENCY STOP"));
    enter(State::Fault);
  }

  // confirmation holds (1 s for OPEN so the operator thinks about the locks)
  openHeldSince = btnOpen.pressed() ? (openHeldSince ? openHeldSince : millis()) : 0;
  closeHeldSince = btnClose.pressed() ? (closeHeldSince ? closeHeldSince : millis()) : 0;
  bool openConfirmed = openHeldSince && millis() - openHeldSince > 1000;
  bool closeConfirmed = closeHeldSince && millis() - closeHeldSince > 300;

  switch (state) {
    case State::Homing:
      runMotors();
      if (limClosed.pressed()) {
        motorA.halt(); motorB.halt();
        motorA.setPosition(0); motorB.setPosition(0);
        motorA.setLimits(PROFILE.maxSpeed, PROFILE.accel);
        motorB.setLimits(PROFILE.maxSpeed, PROFILE.accel);
        enter(State::Closed);
      } else if (!motorA.moving()) {
        Serial.println(F("homing failed: CLOSED limit not reached"));
        enter(State::Fault);
      }
      break;
    case State::Closed:
      if (openConfirmed) enter(State::WarnOpen);
      break;
    case State::WarnOpen:
      if (millis() - stateAt > PROFILE.warnMs) { commandTravel(TRAVEL_TIMEOUT_FACTOR); enter(State::Opening); }
      break;
    case State::Opening:
      runMotors();
      if (btnClose.fell()) { motorA.stop(); motorB.stop(); enter(State::Held); break; }
      if (limOpen.pressed() || labs(motorA.position()) >= openSteps) {
        if (!limOpen.pressed() && labs(motorA.position()) >= (long)(openSteps * TRAVEL_TIMEOUT_FACTOR) - 1) {
          Serial.println(F("timeout: OPEN limit not reached")); enter(State::Fault); break;
        }
        if (limOpen.pressed() || labs(motorA.position()) >= openSteps) {
          motorA.moveTo(motorA.position()); motorB.moveTo(motorB.position());
          enter(State::Open);
        }
      }
      break;
    case State::Open:
      if (closeConfirmed) enter(State::WarnClose);
      break;
    case State::WarnClose:
      if (millis() - stateAt > PROFILE.warnMs) {
        motorA.moveTo(-(long)(openSteps * (TRAVEL_TIMEOUT_FACTOR - 1.0f)) * PROFILE.dirA);
        if (PROFILE.motors == 2) motorB.moveTo(-(long)(openSteps * (TRAVEL_TIMEOUT_FACTOR - 1.0f)) * PROFILE.dirB);
        enter(State::Closing);
      }
      break;
    case State::Closing:
      runMotors();
      if (btnOpen.fell()) { motorA.stop(); motorB.stop(); enter(State::Held); break; }
      if (limClosed.pressed()) {
        motorA.halt(); motorB.halt();
        motorA.setPosition(0); motorB.setPosition(0);
        enter(State::Closed);
      } else if (!motorA.moving()) {
        Serial.println(F("timeout: CLOSED limit not reached")); enter(State::Fault);
      }
      break;
    case State::Held:
      runMotors();                       // finish the controlled deceleration
      if (openConfirmed) enter(State::WarnOpen);
      else if (closeConfirmed) enter(State::WarnClose);
      break;
    case State::Fault:
      // recovery: E-stop released AND CLOSE held for 2 s -> re-home
      if (!estop::contactOpen() && closeHeldSince && millis() - closeHeldSince > 2000) {
        if (estop::reset()) {
          motorA.setPosition((long)(openSteps * TRAVEL_TIMEOUT_FACTOR) * PROFILE.dirA);
          motorB.setPosition((long)(openSteps * TRAVEL_TIMEOUT_FACTOR) * PROFILE.dirB);
          motorA.setLimits(PROFILE.maxSpeed / 3, PROFILE.accel);
          motorB.setLimits(PROFILE.maxSpeed / 3, PROFILE.accel);
          commandTravel(0.0f);
          enter(State::Homing);
        }
      }
      break;
  }
}
