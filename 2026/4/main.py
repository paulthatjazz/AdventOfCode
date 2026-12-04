import sys


example_barcodes = [
    "rgbrgbrgbr",
    "?rv",
    "o??v???y",
    "??bg?v??",
    "??b?????",
    "???"
]

example_barcodes_p2 = [
    "rro??",
    "?g",
    "?g???",
    "??r?????",
    "??g?",
    "??",
    "yy?v?o",
    "???v",
    "b?g??",
    "?y??v?or",
    "????r?o",
    "??",
    "?????",
    "?r??v?r"
]

example_barcodes_results = [
    3,
    2,
    5,
    4,
    1,
    1
]

real_barcodes = open("input.txt", "r").read().splitlines()


def find_shortest_instruction(barcode):
    for l in range(1, len(barcode) + 1):
        chunks = [barcode[k:k + l] for k in range(0, len(barcode), l)]
        matches = True
        for n in range(l):
            nth_letters = [chunk[n] for chunk in chunks if len(chunk) > n]
            if len(set(nth_letters) - {"?"}) > 1:
                matches = False
                break

        if matches:
            return l

    return len(barcode)

def partOne(test = True):
    barcodes = example_barcodes if test else real_barcodes
    i = 0
    for n, barcode in enumerate(barcodes):
        result = find_shortest_instruction(barcode)
        if test:
            if result != example_barcodes_results[n]:
                print(f"Test failed for barcode {barcode}, expected length: {example_barcodes_results[n]} got length: {result}")
                return
        i += result

    print(f"Part one: {i}")

def partTwo(test = True):
    barcodes = example_barcodes_p2 if test else real_barcodes
    BARCODE = "".join(barcodes)
    result = find_shortest_instruction(BARCODE)
    print(f"Part two: {result}")

if __name__ == "__main__":
    args = sys.argv[1:]
    if "-t" in args:
        test = True
    else:
        test = False
    if "-p1" in args:
        partOne(test = test)
    if "-p2" in args:
        partTwo(test = test)