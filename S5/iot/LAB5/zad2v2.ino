#include <LiquidCrystal_I2C.h>
#include <util/atomic.h>
#include <RGBLed.h>
#include <Button.h>

#define ENCODER1 A2
#define ENCODER2 A3

RGBLed led;
Button redButton;

LiquidCrystal_I2C lcd(0x27, 16, 2);

const unsigned long ENCODER_DEBOUNCING = 100UL;

const char* names[] = {"RED  ", "GREEN", "BLUE "};
bool ledStates[] = {false, false, false};

int selected = 0;

volatile int encoderMove = 0;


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

  unsigned long now = millis();

  if (previous == HIGH && en1 == LOW &&
      now - lastChange >= ENCODER_DEBOUNCING) {

    if (en2 == HIGH) {
      encoderMove++;
    } else {
      encoderMove--;
    }

    lastChange = now;
  }

  previous = en1;
}


int getEncoderMovement() {
  int movement;

  ATOMIC_BLOCK(ATOMIC_RESTORESTATE) {
    movement = encoderMove;
    encoderMove = 0;
  }

  return movement;
}


void updateRGB() {
  led.setColor(
    ledStates[0] ? 255 : 0,
    ledStates[1] ? 255 : 0,
    ledStates[2] ? 255 : 0
  );
}


void printMenu() {
  int first = selected == 2 ? 1 : 0;

  for (int row = 0; row < 2; row++) {
    int index = first + row;

    lcd.setCursor(0, row);
    lcd.print(index == selected ? "> " : "  ");
    lcd.print(names[index]);
    lcd.print(ledStates[index] ? " ON " : " OFF");
  }
}


void setup() {
  led.init(6, 5, 3);
  redButton.init(2);
  initEncoder();

  lcd.init();
  lcd.backlight();

  printMenu();
}


void loop() {
  int movement = getEncoderMovement();

  if (movement != 0) {
    selected = constrain(selected + movement, 0, 2);
    printMenu();
  }

  if (redButton.isClicked()) {
    ledStates[selected] = !ledStates[selected];

    updateRGB();
    printMenu();
  }
}