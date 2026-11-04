#define LED_RED 6
#define LED_GREEN 5
#define LED_BLUE 3

const byte LED_PINS[3] = {LED_RED, LED_GREEN, LED_BLUE};
const unsigned long RGB_INTERVALS[3] = {900UL, 1000UL, 1100UL};

void initRGB()
{
  for (int i = 0; i < 3; i++) {
    pinMode(LED_PINS[i], OUTPUT);
    digitalWrite(LED_PINS[i], LOW);
  }
}

void steerRGB(int ledIndex)
{
  static unsigned long rgbTimes[3] = {0, 0, 0};
  static byte rgbStates[3] = {LOW, LOW, LOW};

  if (millis() - rgbTimes[ledIndex] >= RGB_INTERVALS[ledIndex]) {
    rgbStates[ledIndex] = !rgbStates[ledIndex];

    digitalWrite(LED_PINS[ledIndex], rgbStates[ledIndex]);

    rgbTimes[ledIndex] += RGB_INTERVALS[ledIndex];
  }
}

void setup()
{
  initRGB();
}

void loop()
{
  for (int i = 0; i < 3; i++) {
    steerRGB(i);
  }
}

