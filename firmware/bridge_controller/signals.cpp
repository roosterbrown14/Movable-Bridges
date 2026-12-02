#include "signals.h"
#include "config.h"

static Signal current = Signal::Closed;

void signalsBegin() {
  pinMode(PIN_LED_RED, OUTPUT);
  pinMode(PIN_LED_GREEN, OUTPUT);
  pinMode(PIN_BUZZER, OUTPUT);
  pinMode(PIN_STATUS, OUTPUT);
}

void signalsSet(Signal s) { current = s; }

void signalsUpdate() {
  unsigned long t = millis();
  bool blinkSlow = (t / 500) % 2;
  bool blinkFast = (t / 150) % 2;
  switch (current) {
    case Signal::Closed:
      digitalWrite(PIN_LED_GREEN, HIGH); digitalWrite(PIN_LED_RED, LOW); digitalWrite(PIN_BUZZER, LOW);
      break;
    case Signal::Warning:                 // flashing red + beeping before anything moves
      digitalWrite(PIN_LED_GREEN, LOW); digitalWrite(PIN_LED_RED, blinkSlow); digitalWrite(PIN_BUZZER, blinkSlow);
      break;
    case Signal::Moving:
      digitalWrite(PIN_LED_GREEN, LOW); digitalWrite(PIN_LED_RED, HIGH); digitalWrite(PIN_BUZZER, (t / 1000) % 4 == 0);
      break;
    case Signal::Open:
      digitalWrite(PIN_LED_GREEN, LOW); digitalWrite(PIN_LED_RED, HIGH); digitalWrite(PIN_BUZZER, LOW);
      break;
    case Signal::Fault:                   // fast red flash, buzzer pulses
      digitalWrite(PIN_LED_GREEN, LOW); digitalWrite(PIN_LED_RED, blinkFast); digitalWrite(PIN_BUZZER, blinkFast && ((t / 1000) % 2));
      break;
  }
  digitalWrite(PIN_STATUS, current == Signal::Fault ? blinkFast : (current == Signal::Closed));
}
