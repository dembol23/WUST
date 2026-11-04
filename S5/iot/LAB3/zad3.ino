
#include <LiquidCrystal_I2C.h>
#define RED_BUTTON 2
#define GREEN_BUTTON 4

LiquidCrystal_I2C lcd(0x27, 16, 2);

unsigned long startTime = 0;
unsigned long elapsedTime = 0;
bool running = false;
int BUTTON_PINS[2] = {RED_BUTTON, GREEN_BUTTON};

const unsigned long LCD_REFRESH = 100UL;

void initButtons() {
  for (int i = 0; i < 2; i++) {
    pinMode(BUTTON_PINS[i], INPUT_PULLUP);
  }
}

bool isButtonClicked(int index) {
  static byte previous[2] = {HIGH, HIGH};
  static byte stable[2] = {HIGH, HIGH};
  static unsigned long lastChange[2] = {0, 0};

  byte current = digitalRead(BUTTON_PINS[index]);

  if (current != previous[index]) {
    lastChange[index] = millis();
  }

  previous[index] = current;

  if (millis() - lastChange[index] >= 10UL &&
      current != stable[index]) {
    stable[index] = current;
    return current == HIGH;
  }

  return false;
}

void setup()
{
  lcd.init();
  lcd.backlight();
  initButtons();
  startTime = millis();
}

void printTime()
{
  unsigned long currentTime = elapsedTime;

  if (running) {
    currentTime += millis() - startTime;
  }

  static unsigned long previousTick = 0;
  static bool firstDisplay = true;

  unsigned long tick = currentTime / LCD_REFRESH;

  if (!firstDisplay && tick == previousTick) {
    return;
  }

  firstDisplay = false;
  previousTick = tick;

  unsigned long minutes = currentTime / 60000UL;
  unsigned long seconds = (currentTime / 1000UL) % 60UL;
  unsigned long milliseconds = (currentTime % 1000UL) / 100;

  lcd.setCursor(0, 0);
  if (minutes < 10) lcd.print("0");
  lcd.print(minutes);
  lcd.print(":");

  if (seconds < 10) lcd.print("0");
  lcd.print(seconds);
  lcd.print(".");

  lcd.print(milliseconds);
  lcd.print(" ");
}


void loop()
{
  bool redClicked = isButtonClicked(0);
  bool greenClicked = isButtonClicked(1);
  if (redClicked) {
    running = false;
    elapsedTime = 0;
  }
  else if (greenClicked) {
    if (running) {
      elapsedTime += millis() - startTime;
      running = false;
    }
    else {
      startTime = millis();
      running = true;
    }
  }
  printTime();
}


