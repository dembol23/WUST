#ifndef BUTTON_H_
#define BUTTON_H_

#include <Arduino.h>

class Button {
public:
  void init(byte pin, unsigned long debouncePeriod = 10UL);
  bool isClicked();

private:
  byte pin_;
  byte previous_;
  byte stable_;
  unsigned long debouncePeriod_;
  unsigned long lastChange_;
};

#endif
