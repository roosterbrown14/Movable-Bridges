// stepper.h - non-blocking half-step driver for a 28BYJ-48 on a ULN2003 board,
// with trapezoidal acceleration.  No external library needed.
#pragma once
#include <Arduino.h>

class HalfStepper {
 public:
  void begin(const uint8_t pins[4]);
  void setLimits(uint16_t maxSpeed, uint16_t accel);
  void moveTo(long target);           // absolute half-step target
  void stop();                        // decelerate to a stop
  void halt();                        // immediate stop + coils off (emergency)
  bool run();                         // call often; returns true while moving
  void release();                     // de-energise the coils (saves power / heat)
  long position() const { return pos_; }
  void setPosition(long p) { pos_ = p; target_ = p; }
  bool moving() const { return pos_ != target_ || speed_ > 0.5f; }

 private:
  void output(uint8_t phase);
  uint8_t pins_[4];
  long pos_ = 0, target_ = 0;
  float speed_ = 0;                   // half-steps / s (always >= 0)
  float maxSpeed_ = 600, accel_ = 500;
  unsigned long lastStepUs_ = 0;
  uint8_t phase_ = 0;
};
