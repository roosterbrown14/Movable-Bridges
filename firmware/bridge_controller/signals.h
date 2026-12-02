// signals.h - traffic lights and buzzer patterns (non-blocking).
#pragma once
#include <Arduino.h>

enum class Signal : uint8_t { Closed, Warning, Moving, Open, Fault };

void signalsBegin();
void signalsSet(Signal s);
void signalsUpdate();          // call every loop
