#include <util/crc16.h>

// C100 NROM-128 bench read. Commands 0-3: PRG, 4-7: PRG mirror, 8-9: CHR.
constexpr uint8_t m2 = 5;
constexpr uint8_t romSelect = 2;
constexpr uint8_t cpuReadWrite = 3;
constexpr uint8_t ppuRead = 41;

void setup() {
  Serial.begin(250000);
}

void drive(uint8_t pin, uint8_t level) {
  digitalWrite(pin, level);
  pinMode(pin, OUTPUT);
}

void release(uint8_t pin) {
  pinMode(pin, INPUT);
  digitalWrite(pin, LOW);
}

void loop() {
  const int command = Serial.read();
  if (command < '0' || command > '9') {
    return;
  }
  const uint8_t block = command - '0';
  const bool chr = block >= 8;
  const uint16_t base = uint16_t(chr ? block - 8 : block) << 12;
  DDRA = DDRC = 0;
  PORTA = PORTC = 0;
  drive(m2, LOW);
  drive(romSelect, HIGH);
  drive(cpuReadWrite, HIGH);
  drive(ppuRead, HIGH);
  PORTF = PORTK = PORTL = 0;
  PORTB = (PORTB & 0x80) | _BV(PB6);
  if (chr) {
    DDRL = 0xFF;
    DDRB |= 0x7F;
  } else {
    DDRF = 0xFF;
    DDRK |= 0x7F;
  }

  Serial.print(F("FC "));
  Serial.println(block);
  uint16_t crc = 0;
  uint8_t buffer[128];
  for (uint16_t offset = 0; offset < 4096; offset += sizeof(buffer)) {
    for (uint8_t i = 0; i < sizeof(buffer); ++i) {
      const uint16_t address = base + offset + i;
      if (chr) {
        PORTL = address;
        // CHR ROM is in PPU $0000-$1FFF, so /A13 is high.
        PORTB = (PORTB & 0x80) | _BV(PB6) | (address >> 8);
        digitalWrite(ppuRead, LOW);
        delayMicroseconds(2);
        buffer[i] = PINA;
        digitalWrite(ppuRead, HIGH);
      } else {
        PORTF = address;
        PORTK = address >> 8;
        digitalWrite(m2, HIGH);
        digitalWrite(romSelect, LOW);
        delayMicroseconds(2);
        buffer[i] = PINC;
        digitalWrite(romSelect, HIGH);
        digitalWrite(m2, LOW);
      }
      crc = _crc_xmodem_update(crc, buffer[i]);
    }
    Serial.write(buffer, sizeof(buffer));
  }
  DDRF = DDRL = 0;
  DDRK &= 0x80;
  DDRB &= 0x80;
  PORTF = PORTL = 0;
  PORTK &= 0x80;
  PORTB &= 0x80;
  release(m2);
  release(romSelect);
  release(cpuReadWrite);
  release(ppuRead);
  Serial.write(static_cast<uint8_t>(crc));
  Serial.write(static_cast<uint8_t>(crc >> 8));
  Serial.println(F("END"));
}
