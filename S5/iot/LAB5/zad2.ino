#include <LiquidCrystal_I2C.h>
#include <util/atomic.h>

#define LED_RED 6
#define LED_GREEN 5
#define LED_BLUE 3

#define RED_BUTTON 2

#define ENCODER1 A2
#define ENCODER2 A3

const unsigned long BUTTON_DEBOUNCING = 10UL;
const unsigned long ENCODER_DEBOUNCING = 100UL;

LiquidCrystal_I2C lcd(0x27, 16, 2);

int LED_PINS[3] = {LED_RED, LED_GREEN, LED_BLUE};
const char* LED_NAMES[3] = {"RED  ", "GREEN", "BLUE "};

bool ledStates[3] = {false, false, false};

int selectedLed = 0;

volatile int encoderMove = 0;

void initRGB() {
  for (int i = 0; i < 3; i++) {
    pinMode(LED_PINS[i], OUTPUT);
    digitalWrite(LED_PINS[i], LOW);
  }
}

bool isButtonClicked() {
  static byte previous = HIGH;
  static byte stable = HIGH;
  static unsigned long lastChange = 0;
  byte current = digitalRead(RED_BUTTON);
  if (current != previous) {
    lastChange = millis();
  }
  previous = current;
  if (millis() - lastChange >= BUTTON_DEBOUNCING &&
      current != stable) {
    stable = current;
    return current == HIGH;
  }
  return false;
}

void initEncoder() {
  pinMode(ENCODER1, INPUT_PULLUP);
  pinMode(ENCODER2, INPUT_PULLUP);
  PCICR |= (1 << PCIE1);
  PCMSK1 |= (1 << PCINT10);
}

ISR(PCINT1_vect) {
  static byte previous = HIGH;
  static unsigned long lastChange = 0;
  byte en1 = digitalRead(ENCODER1);
  byte en2 = digitalRead(ENCODER2);
  unsigned long currentTime = millis();
  if (previous == HIGH && en1 == LOW && currentTime - lastChange >= ENCODER_DEBOUNCING) {
    if (en2 == HIGH) {
      encoderMove++;
    } else {
      encoderMove--;
    }
    lastChange = currentTime;
  }
  previous = en1;
}

void printMenu() {
  int first = selectedLed == 2 ? 1 : 0;
  for (int row = 0; row < 2; row++) {
    int index = first + row;
    lcd.setCursor(0, row);
    lcd.print(index == selectedLed ? "> " : "  ");
    lcd.print(LED_NAMES[index]);
    lcd.print(ledStates[index] ? " ON " : " OFF");
  }
}

void toggleLed() {
  ledStates[selectedLed] = !ledStates[selectedLed];
  digitalWrite(LED_PINS[selectedLed], ledStates[selectedLed]);
}

void setup() {
  initRGB();
  initEncoder();
  pinMode(RED_BUTTON, INPUT_PULLUP);
  lcd.init();
  lcd.backlight();
  printMenu();
}

void loop() {
  int movement;
  ATOMIC_BLOCK(ATOMIC_RESTORESTATE) {
    movement = encoderMove;
    encoderMove = 0;
  }

  if (movement != 0) {
    selectedLed = constrain(selectedLed + movement, 0, 2);
    printMenu();
  }

  if (isButtonClicked()) {
    toggleLed();
    printMenu();
  }
}