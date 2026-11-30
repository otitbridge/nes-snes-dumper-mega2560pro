# FC60 logical connection table (adopted GPIO assignment)

Not a physical footprint orientation. See [review](fc_stage1_connections.md).

> GPIO assignment adopted on 2026-11-28: `cpu_trio_sfc_ph`. See the [decision and timing review](fc_gpio_timing_review.md). Schematic and bias components implemented in [hardware/fc_sfc](../hardware/fc_sfc/README.md); physical FC footprint and PCB remain pending.

54 FC GPIO; 31 shared with the SFC core; 62 occupied including SFC reservations and USART0; 8 free.

**SFC reservation change:** JP2-1 moves from Mega D3 to D7; JP2-2 remains REFRESH. JP1-1 remains D8. Both jumpers stay open. D3 is now FC CPU R/W.

| FC pin | Signal | Mega | AVR | NROM direction | SFC shared signal | Bias proposal |
|---|---|---|---|---|---|---|
| 1 | GND | - | - | N/A | - | - |
| 2 | CPU_A11 | A11 | PK3 | output | CART_A11 | - |
| 3 | CPU_A10 | A10 | PK2 | output | CART_A10 | - |
| 4 | CPU_A9 | A9 | PK1 | output | CART_A9 | - |
| 5 | CPU_A8 | A8 | PK0 | output | CART_A8 | - |
| 6 | CPU_A7 | A7 | PF7 | output | CART_A7 | - |
| 7 | CPU_A6 | A6 | PF6 | output | CART_A6 | - |
| 8 | CPU_A5 | A5 | PF5 | output | CART_A5 | - |
| 9 | CPU_A4 | A4 | PF4 | output | CART_A4 | - |
| 10 | CPU_A3 | A3 | PF3 | output | CART_A3 | - |
| 11 | CPU_A2 | A2 | PF2 | output | CART_A2 | - |
| 12 | CPU_A1 | A1 | PF1 | output | CART_A1 | - |
| 13 | CPU_A0 | A0 | PF0 | output | CART_A0 | - |
| 14 | CPU_RW | D3 | PE5 | output | FC only | R9 10k to +5V |
| 15 | IRQ_N | D18 | PD3 | input | FC only | R13 10k to +5V |
| 16 | GND | - | - | N/A | - | - |
| 17 | PPU_RD_N | D41 | PG0 | output | FC only | R10 10k to +5V |
| 18 | CIRAM_A10 | D19 | PD2 | input | FC only | - |
| 19 | PPU_A6 | D43 | PL6 | output | CART_A22 | - |
| 20 | PPU_A5 | D44 | PL5 | output | CART_A21 | - |
| 21 | PPU_A4 | D45 | PL4 | output | CART_A20 | - |
| 22 | PPU_A3 | D46 | PL3 | output | CART_A19 | - |
| 23 | PPU_A2 | D47 | PL2 | output | CART_A18 | - |
| 24 | PPU_A1 | D48 | PL1 | output | CART_A17 | - |
| 25 | PPU_A0 | D49 | PL0 | output | CART_A16 | - |
| 26 | PPU_D0 | D22 | PA0 | input | FC only | - |
| 27 | PPU_D1 | D23 | PA1 | input | FC only | - |
| 28 | PPU_D2 | D24 | PA2 | input | FC only | - |
| 29 | PPU_D3 | D25 | PA3 | input | FC only | - |
| 30 | +5V | - | - | N/A | - | - |
| 31 | +5V | - | - | N/A | - | - |
| 32 | M2 | D5 | PE3 | output | FC only | R12 10k to GND |
| 33 | CPU_A12 | A12 | PK4 | output | CART_A12 | - |
| 34 | CPU_A13 | A13 | PK5 | output | CART_A13 | - |
| 35 | CPU_A14 | A14 | PK6 | output | CART_A14 | - |
| 36 | CPU_D7 | D30 | PC7 | input | CART_D7 | - |
| 37 | CPU_D6 | D31 | PC6 | input | CART_D6 | - |
| 38 | CPU_D5 | D32 | PC5 | input | CART_D5 | - |
| 39 | CPU_D4 | D33 | PC4 | input | CART_D4 | - |
| 40 | CPU_D3 | D34 | PC3 | input | CART_D3 | - |
| 41 | CPU_D2 | D35 | PC2 | input | CART_D2 | - |
| 42 | CPU_D1 | D36 | PC1 | input | CART_D1 | - |
| 43 | CPU_D0 | D37 | PC0 | input | CART_D0 | - |
| 44 | ROMSEL_N | D2 | PE4 | output | FC only | R8 10k to +5V |
| 45 | AUDIO_IN | - | - | N/A | - | - |
| 46 | AUDIO_OUT | - | - | N/A | - | - |
| 47 | PPU_WR_N | D40 | PG1 | output | FC only | R11 10k to +5V |
| 48 | CIRAM_CE_N | D38 | PD7 | input | FC only | - |
| 49 | PPU_A13_N | D12 | PB6 | output | FC only | - |
| 50 | PPU_A7 | D42 | PL7 | output | CART_A23 | - |
| 51 | PPU_A8 | D53 | PB0 | output | FC only | - |
| 52 | PPU_A9 | D52 | PB1 | output | FC only | - |
| 53 | PPU_A10 | D51 | PB2 | output | FC only | - |
| 54 | PPU_A11 | D50 | PB3 | output | FC only | - |
| 55 | PPU_A12 | D10 | PB4 | output | FC only | - |
| 56 | PPU_A13 | D11 | PB5 | output | FC only | - |
| 57 | PPU_D7 | D29 | PA7 | input | FC only | - |
| 58 | PPU_D6 | D28 | PA6 | input | FC only | - |
| 59 | PPU_D5 | D27 | PA5 | input | FC only | - |
| 60 | PPU_D4 | D26 | PA4 | input | FC only | - |
