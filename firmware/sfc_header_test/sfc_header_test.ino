// C100 SFC LoROM header probe. Insert only the SFC cartridge.
constexpr uint8_t chipSelect = 6;
constexpr uint8_t readStrobe = 9;
constexpr uint8_t cartReset = 17;

void setup() {
  Serial.begin(115200);
  Serial.println(F("C100 SFC HEADER READY (h)"));
}

void loop() {
  if (Serial.read() != 'h') {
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

  uint8_t header[64];
  for (uint8_t offset = 0; offset < sizeof(header); ++offset) {
    // LoROM file offset 0x7FC0 maps to bus address 00:FFC0.
    PORTF = 0xC0 + offset;
    PORTK = 0xFF;
    digitalWrite(chipSelect, LOW);
    digitalWrite(readStrobe, LOW);
    delayMicroseconds(2);
    header[offset] = PINC;
    digitalWrite(readStrobe, HIGH);
    digitalWrite(chipSelect, HIGH);
  }

  pinMode(cartReset, INPUT);
  digitalWrite(cartReset, LOW);
  DDRF = DDRK = DDRL = 0;
  PORTF = PORTK = PORTL = 0;
  pinMode(chipSelect, INPUT);
  digitalWrite(chipSelect, LOW);
  pinMode(readStrobe, INPUT);
  digitalWrite(readStrobe, LOW);

  Serial.print(F("HEADER "));
  for (const uint8_t value : header) {
    if (value < 16) {
      Serial.print('0');
    }
    Serial.print(value, HEX);
  }
  Serial.println();
}
