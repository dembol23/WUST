#define LED_RED 6
#define LED_GREEN 5
#define LED_BLUE 3

#define RED_BUTTON 2
#define GREEN_BUTTON 4

int LED_PINS[3] = {LED_RED, LED_GREEN, LED_BLUE};
int BUTTON_PINS[2] = {RED_BUTTON, GREEN_BUTTON};

int ledIndex = 0;

void initRGB()
{
  for (int i = 0; i < 3; i++) {
    pinMode(LED_PINS[i], OUTPUT);
    digitalWrite(LED_PINS[i], LOW);
  }
  digitalWrite(LED_PINS[0], HIGH);
}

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

void nextColor() {
  digitalWrite(LED_PINS[ledIndex], LOW);
  ledIndex = (ledIndex + 1) % 3;
  digitalWrite(LED_PINS[ledIndex], HIGH);
}

void setup() {
  initRGB();
  initButtons();
}

void loop() {
  bool redClicked = isButtonClicked(0);
  bool greenClicked = isButtonClicked(1);

  if (redClicked || greenClicked) {
    nextColor();
  }
}
