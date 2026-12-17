// C100 SFC LoROM header probe. Insert only the SFC cartridge.
constexpr uint8_t chipSelect = 6;
constexpr uint8_t readStrobe = 9;
constexpr uint8_t cartReset = 17;

void setup() {
  Serial.begin(115200);
  Serial.println(F("C100 SFC DUMP READY (d)"));
}

void loop() {
  if (Serial.read() != 'd') {
    return;
  }

  digitalWrite(chipSelect, HIGH);
  digitalWrite(readStrobe, HIGH);
  pinMode(chipSelect, OUTPUT);
  pinMode(readStrobe, OUTPUT);
  DDRC = 0;
  PORTC = 0;
  PORTF = PORTK = PORTL = 0;
  DDRF = DDRK = DDRL = 0xFF;
  digitalWrite(cartReset, HIGH);
  pinMode(cartReset, OUTPUT);
  delay(2);

  Serial.println(F("DUMP 524288"));
  uint8_t block[128];
  for (uint8_t bank = 0; bank < 16; ++bank) {
    PORTL = bank;
    for (uint32_t start = 0x8000; start < 0x10000; start += sizeof(block)) {
      for (uint16_t i = 0; i < sizeof(block); ++i) {
        const uint16_t address = start + i;
        PORTF = address;
        PORTK = address >> 8;
        digitalWrite(chipSelect, LOW);
        digitalWrite(readStrobe, LOW);
        delayMicroseconds(2);
        block[i] = PINC;
        digitalWrite(readStrobe, HIGH);
        digitalWrite(chipSelect, HIGH);
      }
      Serial.write(block, sizeof(block));
    }
  }

  pinMode(cartReset, INPUT);
  digitalWrite(cartReset, LOW);
  DDRF = DDRK = DDRL = 0;
  PORTF = PORTK = PORTL = 0;
  pinMode(chipSelect, INPUT);
  digitalWrite(chipSelect, LOW);
  pinMode(readStrobe, INPUT);
  digitalWrite(readStrobe, LOW);

  Serial.println(F("END"));
}
