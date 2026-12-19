// C100 SFC LoROM header probe. Insert only the SFC cartridge.
constexpr uint8_t chipSelect = 6;
constexpr uint8_t readStrobe = 9;
constexpr uint8_t cartReset = 17;

void setup() {
  Serial.begin(250000);
  Serial.println(F("C100 SFC DUMP READY (d/i=dump, l/h=header, c/b=block)"));
}

void loop() {
  const int command = Serial.read();
  const bool chunk = command == 'b' || command == 'c';
  if (command != 'd' && command != 'i' && command != 'h' && command != 'l' && !chunk) {
    return;
  }

  uint8_t request[2];
  if (chunk && (Serial.readBytes(request, sizeof(request)) != sizeof(request) ||
                request[0] >= 32 || request[1] >= (command == 'c' ? 8 : 16))) {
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

  const bool hirom = command == 'i' || command == 'h' || command == 'b';
  const bool headerOnly = command == 'h' || command == 'l';
  const uint8_t banks = headerOnly || chunk ? 1 : (hirom ? 32 : 16);
  const uint32_t firstAddress = chunk ? (hirom ? 0UL : 0x8000UL) + 4096UL * request[1]
      : (headerOnly ? 0xFFC0UL : (hirom ? 0UL : 0x8000UL));
  const uint32_t endAddress = chunk ? firstAddress + 4096UL : 0x10000UL;
  uint16_t checksum = 0;
  Serial.print(F("DUMP "));
  Serial.println(chunk ? 4096UL : (headerOnly ? 64UL : (hirom ? 2097152UL : 524288UL)));
  uint8_t block[128];
  const uint8_t blockSize = headerOnly ? 64 : sizeof(block);
  for (uint8_t bank = 0; bank < banks; ++bank) {
    PORTL = (hirom ? 0xC0 : 0) + (chunk ? request[0] : bank);
    for (uint32_t start = firstAddress; start < endAddress; start += blockSize) {
      for (uint8_t i = 0; i < blockSize; ++i) {
        const uint16_t address = start + i;
        PORTF = address;
        PORTK = address >> 8;
        digitalWrite(chipSelect, LOW);
        digitalWrite(readStrobe, LOW);
        delayMicroseconds(2);
        block[i] = PINC;
        if (chunk) {
          checksum += block[i];
        }
        digitalWrite(readStrobe, HIGH);
        digitalWrite(chipSelect, HIGH);
      }
      Serial.write(block, blockSize);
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

  if (chunk) {
    Serial.write(static_cast<uint8_t>(checksum));
    Serial.write(static_cast<uint8_t>(checksum >> 8));
  }
  Serial.println(F("END"));
}
