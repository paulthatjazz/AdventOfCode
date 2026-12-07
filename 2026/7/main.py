import re
from math import gcd
import matplotlib.pyplot as plt
import tqdm

example_instructions = [
    "A is at 10606,13707",
    "B is +17,-161 from A",
    "C is -91,+60 from D",
    "E is at 10379,13888",
    "G is +0,-0 from H",
    "SHOVEL is between F and C",
    "F is at 9960,13817",
    "D is between E and B"
]

instructions = open("input.txt", "r").read().splitlines()

def parse_instructions(instructions: list[str]):
    ## tqdm is an iterator, not a list, so copy before calling remove.
    instructions = list(instructions)
    coords = {}
    ## First wave, certain coords.
    ## Iterate a copy: removing from the live list during a for-loop skips the next line.
    for instruction in tqdm.tqdm(list(instructions), desc="absolute"):
        match = re.match(r"(\w+) is at (\d+),(\d+)", instruction)
        if match:
            coords[match.group(1)] = (int(match.group(2)), int(match.group(3)))
            instructions.remove(instruction)


    while instructions != []:
        progress = False
        for instruction in tqdm.tqdm(list(instructions), desc="resolve", leave=False):
            match = re.match(r"(\w+) is ([+-]\d+),([+-]\d+) from (\w+)", instruction)
            if match:
                name, dx, dy, ref = match.group(1), int(match.group(2)), int(match.group(3)), match.group(4)
                if ref in coords and name not in coords:
                    base = coords[ref]
                    coords[name] = (base[0] + dx, base[1] + dy)
                    instructions.remove(instruction)
                    progress = True
                elif name in coords and ref not in coords:
                    base = coords[name]
                    coords[ref] = (base[0] - dx, base[1] - dy)
                    instructions.remove(instruction)
                    progress = True
                elif name in coords and ref in coords:
                    instructions.remove(instruction)
                    progress = True
                continue
            match2 = re.match(r"(\w+) is between (\w+) and (\w+)", instruction)
            if match2:
                name, left, right = match2.group(1), match2.group(2), match2.group(3)
                if left in coords and right in coords:
                    if name not in coords:
                        coords[name] = ((coords[left][0] + coords[right][0]) / 2, (coords[left][1] + coords[right][1]) / 2)
                    instructions.remove(instruction)
                    progress = True
                elif name in coords and left in coords and right not in coords:
                    mid, other = coords[name], coords[left]
                    coords[right] = (2 * mid[0] - other[0], 2 * mid[1] - other[1])
                    instructions.remove(instruction)
                    progress = True
                elif name in coords and right in coords and left not in coords:
                    mid, other = coords[name], coords[right]
                    coords[left] = (2 * mid[0] - other[0], 2 * mid[1] - other[1])
                    instructions.remove(instruction)
                    progress = True
        if not progress:
            print(f"{len(instructions)} unresolved instructions left")
            break
    
    return coords

def _normalize(coeffs, rx, ry):
    g = 0
    for value in list(coeffs.values()) + [rx, ry]:
        g = gcd(g, abs(value))
    if g == 0:
        return {}, 0, 0
    return {name: value // g for name, value in coeffs.items() if value // g}, rx // g, ry // g

def _eliminate(eq, pivot, pivot_eq):
    coeffs, rx, ry = eq
    pivot_coeffs, pivot_rx, pivot_ry = pivot_eq
    a = coeffs.get(pivot, 0)
    b = pivot_coeffs.get(pivot, 0)
    g = gcd(a, b)
    scale = b // g
    pivot_scale = a // g
    combined = {}
    for name in set(coeffs) | set(pivot_coeffs):
        value = coeffs.get(name, 0) * scale - pivot_coeffs.get(name, 0) * pivot_scale
        if value:
            combined[name] = value
    return _normalize(combined, rx * scale - pivot_rx * pivot_scale, ry * scale - pivot_ry * pivot_scale)

def locate(instructions, target):
    ## Each instruction is one linear equation. Offsets and midpoints share the same coefficients for x and y.
    equations = []
    for instruction in instructions:
        match = re.match(r"(\w+) is at (\d+),(\d+)", instruction)
        if match:
            equations.append(_normalize({match.group(1): 1}, int(match.group(2)), int(match.group(3))))
            continue
        match = re.match(r"(\w+) is ([+-]\d+),([+-]\d+) from (\w+)", instruction)
        if match:
            equations.append(_normalize({match.group(1): 1, match.group(4): -1}, int(match.group(2)), int(match.group(3))))
            continue
        match = re.match(r"(\w+) is between (\w+) and (\w+)", instruction)
        if match:
            equations.append(_normalize({match.group(1): 2, match.group(2): -1, match.group(3): -1}, 0, 0))

    basis = {}
    for coeffs, rx, ry in equations:
        while True:
            pivot = next((name for name in coeffs if name in basis), None)
            if pivot is None:
                break
            coeffs, rx, ry = _eliminate((coeffs, rx, ry), pivot, basis[pivot])
        if not coeffs:
            continue
        pivot = next((name for name in coeffs if name != target), None)
        basis[pivot or target] = (coeffs, rx, ry)

    if target not in basis:
        return None
    coeffs, rx, ry = basis[target]
    if set(coeffs) != {target}:
        return None
    scale = coeffs[target]
    return (rx // scale, ry // scale)

def plot_coords(coords: dict[str, tuple[int, int]]):
    for coord in coords:
        plt.scatter(coords[coord][0], coords[coord][1])
    plt.show()

coords = parse_instructions(instructions)
coords["X"] = locate(instructions, "X")
print(coords["X"])
plot_coords(coords)

