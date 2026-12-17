// Bench diagnostic. Keep both cartridge slots empty.
const uint8_t addressPins[] = {A0, A8, 49};

void setup() {
  Serial.begin(115200);
  Serial.println(F("C100 ADDRESS TEST: 0=input, 1=low, 2=high"));
}

void loop() {
  const int command = Serial.read();
  if (command < '0' || command > '2') {
    return;
  }

  for (const uint8_t pin : addressPins) {
    if (command == '0') {
      pinMode(pin, INPUT);
    } else {
      digitalWrite(pin, command == '2' ? HIGH : LOW);
      pinMode(pin, OUTPUT);
    }
  }

  Serial.print(F("OK "));
  Serial.println(static_cast<char>(command));
}
