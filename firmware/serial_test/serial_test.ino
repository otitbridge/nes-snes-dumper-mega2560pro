void setup() {
  Serial.begin(115200);
  Serial.println(F("C100 SERIAL READY"));
}

void loop() {
  if (Serial.available() > 0) {
    Serial.write(static_cast<uint8_t>(Serial.read()));
  }
}
