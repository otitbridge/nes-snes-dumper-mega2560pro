// Bench diagnostic. Keep both cartridge slots empty.
constexpr uint8_t data0Pin = 37;
constexpr uint8_t data7Pin = 30;

void setup() {
  Serial.begin(115200);
  pinMode(data0Pin, INPUT_PULLUP);
  pinMode(data7Pin, INPUT_PULLUP);
}

void loop() {
  if (Serial.read() != '?') {
    return;
  }
  Serial.print(F("D0="));
  Serial.print(digitalRead(data0Pin));
  Serial.print(F(" D7="));
  Serial.println(digitalRead(data7Pin));
}
