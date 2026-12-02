// inputs.h - debounced buttons / limit switches and the latched emergency stop.
#pragma once
#include <Arduino.h>

class Debounced {
 public:
  void begin(uint8_t pin, unsigned long ms);
  void update();
  bool pressed() const { return state_; }          // active-low input, true = pressed / closed to GND
  bool fell();                                      // true once per press
 private:
  uint8_t pin_ = 0;
  unsigned long ms_ = 25, changedAt_ = 0;
  bool raw_ = false, state_ = false, edge_ = false;
};

namespace estop {
void begin(uint8_t pin);        // attaches an interrupt: opening the NC contact latches the stop
bool latched();                 // true until reset() succeeds
bool contactOpen();             // live state of the contact
bool reset();                   // clears the latch only if the contact is closed again
}
