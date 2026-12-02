#include "inputs.h"

void Debounced::begin(uint8_t pin, unsigned long ms) {
  pin_ = pin;
  ms_ = ms;
  pinMode(pin_, INPUT_PULLUP);
  raw_ = state_ = (digitalRead(pin_) == LOW);
}

void Debounced::update() {
  bool r = (digitalRead(pin_) == LOW);
  unsigned long now = millis();
  if (r != raw_) {
    raw_ = r;
    changedAt_ = now;
  }
  if ((now - changedAt_) >= ms_ && state_ != raw_) {
    state_ = raw_;
    if (state_) edge_ = true;
  }
}

bool Debounced::fell() {
  bool e = edge_;
  edge_ = false;
  return e;
}

namespace estop {
static uint8_t pin_ = 2;
static volatile bool latched_ = false;

static void isr() { latched_ = true; }

void begin(uint8_t pin) {
  pin_ = pin;
  pinMode(pin_, INPUT_PULLUP);
  // NC contact to GND: normal = LOW.  Contact opens (or a wire breaks) -> HIGH -> stop.
  attachInterrupt(digitalPinToInterrupt(pin_), isr, RISING);
  if (digitalRead(pin_) == HIGH) latched_ = true;     // fail safe at power-up
}

bool latched() { return latched_; }
bool contactOpen() { return digitalRead(pin_) == HIGH; }

bool reset() {
  if (contactOpen()) return false;
  latched_ = false;
  return true;
}
}  // namespace estop
