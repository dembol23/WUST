#include <Wire.h>
#include <LiquidCrystal_I2C.h>
#include <OneWire.h>
#include <DallasTemperature.h>
#include <RGBLed.h>
#include <Button.h>

RGBLed led;
Button redButton;

LiquidCrystal_I2C lcd(0x27, 16, 2);

OneWire oneWire(A1);
DallasTemperature tempSensors(&oneWire);

const unsigned long TEMP_INTERVAL = 1000UL;

unsigned long lastMeasurement = 0;

float tempIn = DEVICE_DISCONNECTED_C;
float tempOut = DEVICE_DISCONNECTED_C;
float minTemp = DEVICE_DISCONNECTED_C;
float maxTemp = DEVICE_DISCONNECTED_C;

bool showMinMax = false;

void updateRGB() {
  if (tempIn == DEVICE_DISCONNECTED_C) {
    led.setColor(BLACK);
  } else if (tempIn < 20) {
    led.setColor(BLUE);
  } else if (tempIn <= 25) {
    led.setColor(GREEN);
  } else {
    led.setColor(RED);
  }
}

void printTemperature(const char* label, float value, int row) {
  lcd.setCursor(0, row);
  lcd.print(label);

  if (value == DEVICE_DISCONNECTED_C) {
    lcd.print("ERR        ");
  } else {
    lcd.print(value, 1);
    lcd.write((byte)223);
    lcd.print("C    ");
  }
}

void printLCD() {
  if (showMinMax) {
    printTemperature("MIN: ", minTemp, 0);
    printTemperature("MAX: ", maxTemp, 1);
  } else {
    printTemperature("IN:  ", tempIn, 0);
    printTemperature("OUT: ", tempOut, 1);
  }
}

void readTemperatures() {
  if (millis() - lastMeasurement < TEMP_INTERVAL) {
    return;
  }
  tempIn = tempSensors.getTempCByIndex(1);
  tempOut = tempSensors.getTempCByIndex(0);
  if (tempOut != DEVICE_DISCONNECTED_C) {
    if (minTemp == DEVICE_DISCONNECTED_C || tempOut < minTemp) {
      minTemp = tempOut;
    }

    if (maxTemp == DEVICE_DISCONNECTED_C || tempOut > maxTemp) {
      maxTemp = tempOut;
    }
  }
  tempSensors.requestTemperatures();
  lastMeasurement = millis();

  updateRGB();
  printLCD();
}

void setup() {
  led.init(6, 5, 3);
  redButton.init(2);

  lcd.init();
  lcd.backlight();
  lcd.print("Measuring...");

  tempSensors.begin();
  tempSensors.setWaitForConversion(false);
  tempSensors.requestTemperatures();

  lastMeasurement = millis();
}

void loop() {
  readTemperatures();

  if (redButton.isClicked()) {
    showMinMax = !showMinMax;

    lcd.clear();
    printLCD();
  }
}