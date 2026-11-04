
#define LED_RED 6
#define LED_GREEN 5
#define LED_BLUE 3

int LED_PINS[3] = {LED_RED, LED_GREEN, LED_BLUE};

int selectedLed = -1;

void initRGB() {
  for (int i = 0; i < 3; i++) {
    pinMode(LED_PINS[i], OUTPUT);
    digitalWrite(LED_PINS[i], LOW);
  }
}

void setup() {
  initRGB();
  Serial.begin(9600);
  Serial.println("Choose led (R,G,B):");
}

void loop() {
  if (Serial.available() == 0) {
    return;
  }

  String command = Serial.readStringUntil('\n');
  command.trim();
  command.toLowerCase();

  // Etap 1: wybór diody
  if (selectedLed == -1) {
    if (command == "r") selectedLed = 0;
    else if (command == "g") selectedLed = 1;
    else if (command == "b") selectedLed = 2;
    else {
      Serial.println("Unknown LED!");
      return;
    }

    Serial.println("Give power (0-255):");
    return;
  }

  // Etap 2: podanie jasności
  if (command.length() == 0 || command.length() > 3) {
    Serial.println("Invalid value! Enter 0-255:");
    return;
  }

  for (int i = 0; i < command.length(); i++) {
    if (!isDigit(command[i])) {
      Serial.println("Invalid value! Enter 0-255:");
      return;
    }
  }

  int value = command.toInt();

  if (value > 255) {
    Serial.println("Invalid value! Enter 0-255:");
    return;
  }

  analogWrite(LED_PINS[selectedLed], value);

  Serial.print("LED brightness set to ");
  Serial.println(value);

  selectedLed = -1;
  Serial.println("Choose led (R,G,B):");
}

