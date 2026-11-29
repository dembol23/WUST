#include "Button.h"

void Button::init(byte pin, unsigned long debouncePeriod) {
  pin_ = pin;
  debouncePeriod_ = debouncePeriod;

  pinMode(pin_, INPUT_PULLUP);

  previous_ = digitalRead(pin_);
  stable_ = previous_;
  lastChange_ = millis();
}

bool Button::isClicked() {
  byte current = digitalRead(pin_);
  unsigned long now = millis();
  if (current != previous_) {
    lastChange_ = now;
  }
  previous_ = current;
  if (now - lastChange_ >= debouncePeriod_ && current != stable_) {
    stable_ = current;
    return current == HIGH;
  }
  return false;
}
