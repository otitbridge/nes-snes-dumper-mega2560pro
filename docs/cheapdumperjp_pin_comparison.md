# CheapDumperJPとC100：スロット端子ごとの比較

2026-11-30。[比較の結論・固定出典・ライセンス](cheapdumperjp_comparison.md)。CheapDumperJPのPCBから抽出したネット名を、回路図ネットリストと照合。C100は発注版の `hardware/fc_sfc/pinmap.csv` を使用。機械的な挿入向きやフットプリント互換性を示す表ではない。

CheapDumperJPのD番号/A番号はMega端子名。CLK0～2は外部クロック用。NCは未接続。C100のJPは初期開放。

## FC

| 接点 | C100の信号名 | CheapDumperJP接続 | C100接続／Mega端子 |
|---|---|---|---|
| 1 | GND | GND | power |
| 2 | CPU_A11 | D25 | gpio：A11 / PK3 |
| 3 | CPU_A10 | D24 | gpio：A10 / PK2 |
| 4 | CPU_A9 | D23 | gpio：A9 / PK1 |
| 5 | CPU_A8 | D22 | gpio：A8 / PK0 |
| 6 | CPU_A7 | D42 | gpio：A7 / PF7 |
| 7 | CPU_A6 | D43 | gpio：A6 / PF6 |
| 8 | CPU_A5 | D44 | gpio：A5 / PF5 |
| 9 | CPU_A4 | D45 | gpio：A4 / PF4 |
| 10 | CPU_A3 | D46 | gpio：A3 / PF3 |
| 11 | CPU_A2 | D47 | gpio：A2 / PF2 |
| 12 | CPU_A1 | D48 | gpio：A1 / PF1 |
| 13 | CPU_A0 | D49 | gpio：A0 / PF0 |
| 14 | CPU_RW | A7 | gpio：D3 / PE5 |
| 15 | IRQ_N | A6 | gpio：D18 / PD3 |
| 16 | GND | GND | power |
| 17 | PPU_RD_N | A5 | gpio：D41 / PG0 |
| 18 | CIRAM_A10 | D35 | gpio：D19 / PD2 |
| 19 | PPU_A6 | D43 | gpio：D43 / PL6 |
| 20 | PPU_A5 | D44 | gpio：D44 / PL5 |
| 21 | PPU_A4 | D45 | gpio：D45 / PL4 |
| 22 | PPU_A3 | D46 | gpio：D46 / PL3 |
| 23 | PPU_A2 | D47 | gpio：D47 / PL2 |
| 24 | PPU_A1 | D48 | gpio：D48 / PL1 |
| 25 | PPU_A0 | D49 | gpio：D49 / PL0 |
| 26 | PPU_D0 | A8 | gpio：D22 / PA0 |
| 27 | PPU_D1 | A9 | gpio：D23 / PA1 |
| 28 | PPU_D2 | A10 | gpio：D24 / PA2 |
| 29 | PPU_D3 | A11 | gpio：D25 / PA3 |
| 30 | +5V | VCC | power |
| 31 | +5V | VCC | power |
| 32 | M2 | A0 | gpio：D5 / PE3 |
| 33 | CPU_A12 | D26 | gpio：A12 / PK4 |
| 34 | CPU_A13 | D27 | gpio：A13 / PK5 |
| 35 | CPU_A14 | D28 | gpio：A14 / PK6 |
| 36 | CPU_D7 | A15 | gpio：D30 / PC7 |
| 37 | CPU_D6 | A14 | gpio：D31 / PC6 |
| 38 | CPU_D5 | A13 | gpio：D32 / PC5 |
| 39 | CPU_D4 | A12 | gpio：D33 / PC4 |
| 40 | CPU_D3 | A11 | gpio：D34 / PC3 |
| 41 | CPU_D2 | A10 | gpio：D35 / PC2 |
| 42 | CPU_D1 | A9 | gpio：D36 / PC1 |
| 43 | CPU_D0 | A8 | gpio：D37 / PC0 |
| 44 | ROMSEL_N | A1 | gpio：D2 / PE4 |
| 45 | AUDIO_IN | NC | nc |
| 46 | AUDIO_OUT | NC | nc |
| 47 | PPU_WR_N | A2 | gpio：D40 / PG1 |
| 48 | CIRAM_CE_N | A3 | gpio：D38 / PD7 |
| 49 | PPU_A13_N | A4 | gpio：D12 / PB6 |
| 50 | PPU_A7 | D42 | gpio：D42 / PL7 |
| 51 | PPU_A8 | D22 | gpio：D53 / PB0 |
| 52 | PPU_A9 | D23 | gpio：D52 / PB1 |
| 53 | PPU_A10 | D24 | gpio：D51 / PB2 |
| 54 | PPU_A11 | D25 | gpio：D50 / PB3 |
| 55 | PPU_A12 | D26 | gpio：D10 / PB4 |
| 56 | PPU_A13 | D27 | gpio：D11 / PB5 |
| 57 | PPU_D7 | A15 | gpio：D29 / PA7 |
| 58 | PPU_D6 | A14 | gpio：D28 / PA6 |
| 59 | PPU_D5 | A13 | gpio：D27 / PA5 |
| 60 | PPU_D4 | A12 | gpio：D26 / PA4 |

## SFC

| 接点 | C100の信号名 | CheapDumperJP接続 | C100接続／Mega端子 |
|---|---|---|---|
| 1 | MASTER_CLK | CLK0 | reserved（TP12） |
| 2 | EXPAND | D4 | nc |
| 3 | PA6 | D28 | nc |
| 4 | PARD_N | D15 | nc |
| 5 | GND | GND | power |
| 6 | CART_A11 | A11 | gpio：A11 / PK3 |
| 7 | CART_A10 | A10 | gpio：A10 / PK2 |
| 8 | CART_A9 | A9 | gpio：A9 / PK1 |
| 9 | CART_A8 | A8 | gpio：A8 / PK0 |
| 10 | CART_A7 | A7 | gpio：A7 / PF7 |
| 11 | CART_A6 | A6 | gpio：A6 / PF6 |
| 12 | CART_A5 | A5 | gpio：A5 / PF5 |
| 13 | CART_A4 | A4 | gpio：A4 / PF4 |
| 14 | CART_A3 | A3 | gpio：A3 / PF3 |
| 15 | CART_A2 | A2 | gpio：A2 / PF2 |
| 16 | CART_A1 | A1 | gpio：A1 / PF1 |
| 17 | CART_A0 | A0 | gpio：A0 / PF0 |
| 18 | IRQ_N | D7 | nc |
| 19 | CART_D0 | D37 | gpio：D37 / PC0 |
| 20 | CART_D1 | D36 | gpio：D36 / PC1 |
| 21 | CART_D2 | D35 | gpio：D35 / PC2 |
| 22 | CART_D3 | D34 | gpio：D34 / PC3 |
| 23 | CART_RD_N | D9 | gpio：D9 / PH6 |
| 24 | CIC_DATA_1 | CIC DATA 0 | reserved（TP15） |
| 25 | CIC_RESET | CIC RESET | fixed（TP16） |
| 26 | CART_RESET_N | D17 | gpio：D17 / PH0 |
| 27 | +5V | VCC | power |
| 28 | PA0 | D22 | nc |
| 29 | PA2 | D24 | nc |
| 30 | PA4 | D26 | nc |
| 31 | AUDIO_L | NC | nc |
| 32 | WRAM_N | D2 | nc |
| 33 | REFRESH | D3 | reserved（JP2:2） |
| 34 | PA7 | D29 | nc |
| 35 | PAWR_N | D14 | nc |
| 36 | GND | GND | power |
| 37 | CART_A12 | A12 | gpio：A12 / PK4 |
| 38 | CART_A13 | A13 | gpio：A13 / PK5 |
| 39 | CART_A14 | A14 | gpio：A14 / PK6 |
| 40 | CART_A15 | A15 | gpio：A15 / PK7 |
| 41 | CART_A16 | D49 | gpio：D49 / PL0 |
| 42 | CART_A17 | D48 | gpio：D48 / PL1 |
| 43 | CART_A18 | D47 | gpio：D47 / PL2 |
| 44 | CART_A19 | D46 | gpio：D46 / PL3 |
| 45 | CART_A20 | D45 | gpio：D45 / PL4 |
| 46 | CART_A21 | D44 | gpio：D44 / PL5 |
| 47 | CART_A22 | D43 | gpio：D43 / PL6 |
| 48 | CART_A23 | D42 | gpio：D42 / PL7 |
| 49 | CART_CS_N | D6 | gpio：D6 / PH3 |
| 50 | CART_D4 | D33 | gpio：D33 / PC4 |
| 51 | CART_D5 | D32 | gpio：D32 / PC5 |
| 52 | CART_D6 | D31 | gpio：D31 / PC6 |
| 53 | CART_D7 | D30 | gpio：D30 / PC7 |
| 54 | CART_WR_N | D8 | fixed（JP1:2） |
| 55 | CIC_DATA_0 | CIC DATA 0 | reserved（TP17） |
| 56 | CIC_CLK | CLK2 | fixed（TP14） |
| 57 | CPU_CLK | CLK1 | fixed（TP13） |
| 58 | +5V | VCC | power |
| 59 | PA1 | D23 | nc |
| 60 | PA3 | D25 | nc |
| 61 | PA5 | D27 | nc |
| 62 | AUDIO_R | NC | nc |
