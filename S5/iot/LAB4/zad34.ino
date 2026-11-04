#include <LiquidCrystal_I2C.h>
LiquidCrystal_I2C lcd(0x27, 16, 2);

int analogPin = A0;
const float V_REF = 5.0;
const float ADC_LEVELS = 1024.0;

void initSerial() {
  Serial.begin(9600);
  while(!Serial) {}
}


void setup()
{
  initSerial();
  lcd.init();
  lcd.backlight();
}

int prevADC = -1;

void printValues(int read)
{
  if (read != prevADC) {
  	prevADC = read;
    lcd.setCursor(0, 0);
    lcd.print("ADC: " + String(prevADC) + "    ");
    float voltage = (read / ADC_LEVELS) * V_REF;
    lcd.setCursor(0, 1);
    lcd.print("Voltage: " + String(voltage));
  }
}

void loop() {
  int rawValue = analogRead(analogPin);
  printValues(rawValue);
  //Serial.print("ADC:");
  Serial.println(rawValue);
  
  delay(200);
}
 
