"""Exact KenKen batch solver for orders 4 to 6."""
import os


# A set bit at index j represents the tuple whose digits, minus one, are
# the base-six digits of j (least significant first). The same tables serve
# all board sizes. Initial row and column domains exclude digits above N.
def fillings(k, op, t, cache={}):
    key = k, op, t
    if key not in cache:
        bits = 0
        if op in (b'-', b'/'):
            for a in range(1, 7):
                b = a + t if op == b'-' else a * t
                if b <= 6:
                    # Both orders of the pair satisfy the cage.
                    bits |= (1 << (6*a+b-7)) | (1 << (6*b+a-7))
        else:
            step = 6**(k-1)
            for i, block in enumerate(blocks(k, op, t)):
                bits |= block << (i*step)
        cache[key] = bits
    return cache[key]


def blocks(k, op, t):
    # Slice the table by the digit in the last position.
    if op == b'+':
        residuals = range(t-1, t-7, -1)
    else:
        residuals = [0 if t % d else t//d for d in range(1, 7)]
    if k == 2:
        return [1 << (v-1) if 1 <= v <= 6 else 0 for v in residuals]
    return [fillings(k-1, op, v) if v > 0 else 0 for v in residuals]


def add_position(filters, different, digits):
    # Build all 64 unions of the six single-digit masks for this position.
    masks = [0]
    for bit in digits:
        masks += [m | bit for m in masks]
    # For each earlier position, exclude exactly the equal-digit pairs.
    for j, row in enumerate(filters):
        allowed = masks[-1]
        for bit in (1, 2, 4, 8, 16, 32):
            allowed ^= masks[bit] & row[bit]
        different[len(filters), j] = allowed
    filters.append(masks)


def table(k, spec, cache={}):
    op, target = spec[-1:], int(spec[:-2])
    width = k if k < 5 else k-1
    if width not in cache:
        length = 6**width
        full = (1 << length)-1
        filters, different = [], {}
        for i in range(width):
            stride = 6**i
            # Repeat a run of 'stride' ones every 6*stride bits.
            pattern = (full // ((1 << (6*stride))-1)) * ((1 << stride)-1)
            add_position(filters, different, [pattern << (stride*d) for d in range(6)])
        cache[width] = filters, different
    filters, different = cache[width]
    if k >= 5:
        # The target determines the last digit. Indexing only the prefix
        # reduces a six-cell table from 46,656 to 7,776 bits per mask.
        filters, different = filters.copy(), different.copy()
        add_position(filters, different, blocks(k, op, target))
        bits = filters[-1][-1]
    else:
        bits = fillings(k, op, target)
        if k == 2:
            # A connected pair always shares a row or a column.
            bits &= different[1, 0]
    return filters, different, bits


def search(free, cages, grid):
    decode = ((1, 49), (2, 50), (4, 51), (8, 52), (16, 53), (32, 54))
    while cages:
        best = 1 << 20  # Above the maximum possible score, 36 * 6**5.
        for cage in cages:
            k, cells, masks, choices, a, b, c, d, first, second = cage
            live = choices & first[free[a] & free[b]] & second[free[c] & free[d]]
            if k >= 3:
                a, b, _ = cells[2]
                live &= masks[2][free[a] & free[b]]
                if k >= 4:
                    a, b, _ = cells[3]
                    live &= masks[3][free[a] & free[b]]
                    if k >= 5:
                        a, b, _ = cells[4]
                        live &= masks[4][free[a] & free[b]]
                        if k == 6:
                            a, b, _ = cells[5]
                            live &= masks[5][free[a] & free[b]]
            if not live:
                return False
            # Prefer few alternatives, discounting those that fill more cells.
            score = (live.bit_count()-1) * (0, 0, 36, 17, 10, 7, 5)[k]
            if score < best:
                best, chosen, options = score, cage, live
                if not score:
                    break
        cages.remove(chosen)
        cells = chosen[1]
        more = best != 0
        while True:
            idx = options.bit_length()-1
            if more:
                options ^= 1 << idx
                more = options != 0
            state = free.copy() if more else free
            if chosen[0] >= 5:
                marker = 1 << idx
                last = chosen[2][-1]
                for i in range(6):
                    if marker & last[1 << i]:
                        idx += i * 6**(chosen[0]-1)
                        break
            for r, c, p in cells:
                v, digit = decode[idx % 6]
                idx //= 6
                state[r] ^= v
                state[c] ^= v
                grid[p] = digit
            # Reuse the current state on a forced move or the last option.
            # Failed branches only wrote cells a successful path overwrites.
            if not more:
                break
            if search(state, cages.copy(), grid):
                return True
    return True


def solve(n, lines, coords, lookups, template):
    grid = template.copy()
    left = n*n
    cages = []
    free = [(1 << n)-1] * (2*n)
    while left:
        line = next(lines)
        if len(line) == 5:
            r, c, p = coords[line[2]][line[4]]
            grid[p] = line[0]
            v = 1 << (line[0]-49)
            free[r] ^= v
            free[c] ^= v
            left -= 1
            continue

        # Each coordinate pair takes four bytes. The target and operator
        # take 3..6 bytes, or seven for a five-digit product (six cells).
        k = (len(line)-3)//4
        if k == 7:
            k = 6
        left -= k
        spec = line[:-4*k]
        lookup = lookups[k]
        if spec not in lookup:
            lookup[spec] = table(k, spec)
        masks, different, bits = lookup[spec]
        x = coords[line[-7]][line[-5]]
        y = coords[line[-3]][line[-1]]
        if k == 2:
            cells = (x, y)
        elif k == 3:
            z = coords[line[-11]][line[-9]]
            cells = (z, x, y)
            if x[0] == y[0] or x[1] == y[1]:
                bits &= different[2, 1]
            if z[0] == x[0] or z[1] == x[1]:
                bits &= different[1, 0]
            if z[0] == y[0] or z[1] == y[1]:
                bits &= different[2, 0]
        else:
            cells = [coords[line[i]][line[i+2]] for i in range(1-4*k, 0, 4)]
            for i in range(1, k):
                r, c, _ = cells[i]
                for j in range(i):
                    if cells[j][0] == r or cells[j][1] == c:
                        bits &= different[i, j]
        # Keep the first two positions directly available in the search loop.
        a, b, _ = cells[0]
        c, d, _ = cells[1]
        cages.append((k, cells, masks, bits, a, b, c, d, masks[0], masks[1]))
    cages.sort(key=lambda item: item[3].bit_count())
    if not search(free, cages, grid):
        raise ValueError("No solution")
    return grid


def main():
    source = os.environ.get('MAKEFUN_INPUT_DIR', '/input')
    dest = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
    name, = os.listdir(source)
    with open(source + '/' + name, 'rb') as f:
        lines = iter(f.read().splitlines())
    configs = {}
    lookups = [{} for _ in range(7)]
    for n in (4, 5, 6):
        # Index directly by ASCII coordinate bytes. Rows and columns have
        # disjoint indices. The third field is the digit's output offset.
        coords = [None]*48 + [[None]*48 + [(r, c+n, 2*(r*n+c)) for c in range(n)]
                              for r in range(n)]
        template = bytearray((b'  '*(n-1) + b' \n') * n)
        configs[n] = coords, template
    results = []
    for _ in range(int(next(lines))):
        n = int(next(lines))
        coords, template = configs[n]
        results.append(solve(n, lines, coords, lookups, template))
    with open(dest + '/' + name[:-3] + '.out', 'wb') as f:
        f.write(b''.join(results))


main()
