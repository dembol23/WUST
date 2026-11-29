#include <RGBLed.h>

#define ENCODER1 A2
#define ENCODER2 A3

RGBLed led;

byte lastEn1 = 2;
byte lastEn2 = 2;

void setup() {
  led.init(6, 5, 3);

  pinMode(ENCODER1, INPUT_PULLUP);
  pinMode(ENCODER2, INPUT_PULLUP);

  Serial.begin(9600);
}

void loop() {
  byte en1 = digitalRead(ENCODER1);
  byte en2 = digitalRead(ENCODER2);

  if (en1 != lastEn1 || en2 != lastEn2) {
    led.setColor(en1 * 255, 0, en2 * 255);

    Serial.print(en1);
    Serial.print(" ");
    Serial.println(en2);

    lastEn1 = en1;
    lastEn2 = en2;
  }
}