#include "stepper.h"

// half-step sequence for the 4 coils (IN1..IN4)
static const uint8_t SEQ[8] = {0b1000, 0b1100, 0b0100, 0b0110, 0b0010, 0b0011, 0b0001, 0b1001};

void HalfStepper::begin(const uint8_t pins[4]) {
  for (uint8_t i = 0; i < 4; i++) {
    pins_[i] = pins[i];
    pinMode(pins_[i], OUTPUT);
    digitalWrite(pins_[i], LOW);
  }
}

void HalfStepper::setLimits(uint16_t maxSpeed, uint16_t accel) {
  maxSpeed_ = maxSpeed;
  accel_ = accel;
}

void HalfStepper::moveTo(long target) { target_ = target; }

void HalfStepper::stop() {
  // new target = the point where we can stop with the current deceleration
  long dist = (long)(speed_ * speed_ / (2.0f * accel_)) + 1;
  int dir = (target_ > pos_) ? 1 : -1;
  target_ = pos_ + dir * dist;
}

void HalfStepper::halt() {
  target_ = pos_;
  speed_ = 0;
  release();
}

void HalfStepper::output(uint8_t phase) {
  uint8_t bits = SEQ[phase & 7];
  for (uint8_t i = 0; i < 4; i++) digitalWrite(pins_[i], (bits >> (3 - i)) & 1);
}

void HalfStepper::release() {
  for (uint8_t i = 0; i < 4; i++) digitalWrite(pins_[i], LOW);
}

bool HalfStepper::run() {
  long togo = target_ - pos_;
  if (togo == 0 && speed_ < 1.0f) {
    speed_ = 0;
    return false;
  }
  unsigned long now = micros();
  float interval = (speed_ < 1.0f) ? 1e6f / 50.0f : 1e6f / speed_;   // start at 50 half-steps/s
  if ((unsigned long)(now - lastStepUs_) < (unsigned long)interval) return true;
  float dt = (lastStepUs_ == 0) ? 0.02f : (now - lastStepUs_) * 1e-6f;
  lastStepUs_ = now;
  // accelerate or decelerate so we can stop at the target
  float stopDist = speed_ * speed_ / (2.0f * accel_);
  if (labs(togo) <= (long)stopDist + 1)
    speed_ = max(50.0f, speed_ - accel_ * dt);
  else
    speed_ = min(maxSpeed_, max(50.0f, speed_ + accel_ * dt));
  if (togo != 0) {
    int dir = (togo > 0) ? 1 : -1;
    pos_ += dir;
    phase_ = (uint8_t)(phase_ + dir) & 7;
    output(phase_);
  } else {
    speed_ = 0;
  }
  return true;
}
