"""C65 compact lower-part positions before the common (+56, +13) shift."""

def c65_position(ref, x, y):
    if ref in {'R5', 'R6', 'JP1', 'JP2'}:
        return x, 26
    if ref == 'R7':
        return x, 32
    if ref.startswith('TP'):
        index = int(ref[2:]) - 1
        return 12 + (index % 9) * 3.5, 36 + (index // 9) * 4
    return x, y
