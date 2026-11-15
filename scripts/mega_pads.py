"""Approved 86-pad naming basis; ICSP pads remain isolated on the carrier."""
PADS = tuple([f'D{i}' for i in range(54)] + [f'A{i}' for i in range(16)] +
             ['AREF', '3V31', '3V32', '5V1', '5V2', '5V3',
              'GND1', 'GND2', 'GND4', 'RST1', 'RST2', 'VIN1', 'VIN2',
              'MISO', 'MOSI', 'SCK'])
POWER = {'5V1': '+5V', '5V3': '+5V', 'GND1': 'GND', 'GND2': 'GND'}
