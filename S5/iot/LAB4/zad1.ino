
#define RED_BUTTON 2
#define GREEN_BUTTON 4

int BUTTON_PINS[2] = {RED_BUTTON, GREEN_BUTTON};

void initButtons() {
  for (int i = 0; i < 2; i++) {
    pinMode(BUTTON_PINS[i], INPUT_PULLUP);
  }
}

void setup() {
  initButtons();
  Serial.begin(9600);
}

void loop() {
  Serial.print("Red:");
  Serial.print(digitalRead(RED_BUTTON));

  Serial.print("\tGreen:");
  Serial.println(digitalRead(GREEN_BUTTON));

  delay(20);
}

