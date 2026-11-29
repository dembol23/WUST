#ifndef RGBLED_H_
#define RGBLED_H_

#include <Arduino.h>

enum RGBColor {
  RED, GREEN, BLUE, YELLOW, CYAN, MAGENTA, BLACK, WHITE
};

class RGBLed {
public:
  void init(byte redPin, byte greenPin, byte bluePin);
  void setColor(byte red, byte green, byte blue);
  void setColor(RGBColor color);

private:
  byte redPin_;
  byte greenPin_;
  byte bluePin_;
};

#endif
