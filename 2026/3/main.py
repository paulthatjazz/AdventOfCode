import sys

class Cell:
    def __init__(self, x, y, v):
        self.x = x
        self.y = y
        self.value = v

class TreeMap:
    def __init__(self, m):
        self.map = m
        self.w = len(m[0])
        self.h = len(m)
        print("Tree map created with width", self.w, "and height", self.h)
        self.trees = self.recordTrees()
        print("Recorded", len(self.trees), "trees")
    def get(self, x, y):
        return Cell(x, y, self.map[y][x])
    def isTree(self, x, y):
        return self.get(x, y).value == '#'
    def recordTrees(self) -> list[Cell]:
        trees = []
        for y in range(self.h):
            for x in range(self.w):
                if self.isTree(x, y):
                    trees.append(Cell(x, y, '#'))
        return trees

tree_map = TreeMap(open('input.txt').read().splitlines())

def partOne():
    squares = []

    for tree in tree_map.trees:
        nbyn = 1
        while nbyn + tree.x < tree_map.w and nbyn + tree.y < tree_map.h:
            tr = tree_map.get(tree.x + nbyn, tree.y)
            bl = tree_map.get(tree.x, tree.y + nbyn)
            br = tree_map.get(tree.x + nbyn, tree.y + nbyn)
            if tr.value == '#' and bl.value == '#' and br.value == '#':
                squares.append((tree.x, tree.y, nbyn))
            nbyn += 1

    print("Found", len(squares), "squares")


def partTwo():   
    squares = []

    for tree in tree_map.trees:
        x, y = tree.x, tree.y
        for dx in range(1, tree_map.w - x):
            max_dy = min(x, tree_map.h - y - dx - 1)
            for dy in range(0, max_dy + 1):
                tr = tree_map.get(x + dx, y + dy)
                if tr.value != '#':
                    continue
                bl = tree_map.get(x - dy, y + dx)
                if bl.value != '#':
                    continue
                br = tree_map.get(x + dx - dy, y + dx + dy)
                if br.value == '#':
                    squares.append((x, y, dx, dy))

    print("Found", len(squares), "squares")


if __name__ == "__main__":
    args = sys.argv[1:]
    if "p1" in args:
        partOne()
    if "p2" in args:
        partTwo()