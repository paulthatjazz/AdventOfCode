from collections import defaultdict, deque

example_instruction_manual = [
    "7-8",
    "6-9,8",
    "1-4,6",
    "5-7,6,2",
    "9-2,4",
    "3-1",
    "8-3"
]

instruction_manual = open("input.txt").read().strip().splitlines()


class Graph:
    def __init__(self):
        self.graph = defaultdict(set)

    def add_node(self, node: int, children: list[int]):
        for child in children:
            self.graph[child].add(node)
        self.graph[node].update(children)
    
def bfs_distances(graph: Graph, start: int) -> dict[int, int]:
    dist = {start: 0}
    q = deque([start])
    while q:
        node = q.popleft()
        for neighbor in graph.graph[node]:
            if neighbor not in dist:
                dist[neighbor] = dist[node] + 1
                q.append(neighbor)
    return dist

def find_middle(graph: Graph) -> int:
    corners = [node for node, neighbors in graph.graph.items() if len(neighbors) == 2]
    side = int(len(graph.graph) ** 0.5)
    target = side - 1
    distances = [bfs_distances(graph, corner) for corner in corners]
    for node in graph.graph:
        if all(dist[node] == target for dist in distances):
            return node


def place_lights(graph: Graph) -> dict[int, tuple[int, int]]:
    corners = [node for node, neighbors in graph.graph.items() if len(neighbors) == 2]
    side = int(len(graph.graph) ** 0.5)
    from_first = bfs_distances(graph, corners[0])
    adjacent = next(corner for corner in corners if from_first[corner] == side - 1)
    from_second = bfs_distances(graph, adjacent)
    coords = {}
    for light in graph.graph:
        x = (from_first[light] - from_second[light] + side - 1) // 2
        y = from_first[light] - x
        coords[light] = (x, y)
    return coords


def align_grid(coords: dict[int, tuple[int, int]]) -> dict[int, tuple[int, int]]:
    targets = {1: (47, 30), 2: (29, 59), 3: (56, 35)}
    for swap in (False, True):
        for sign_x in (1, -1):
            for sign_y in (1, -1):
                facing = {}
                for light, (x, y) in coords.items():
                    if swap:
                        x, y = y, x
                    facing[light] = (sign_x * x, sign_y * y)
                x1, y1 = facing[1]
                dx, dy = targets[1][0] - x1, targets[1][1] - y1
                shifted = {light: (x + dx, y + dy) for light, (x, y) in facing.items()}
                if shifted[2] == targets[2] and shifted[3] == targets[3]:
                    return shifted


def build_tree(instruction_manual: list[str]):
    graph = Graph()
    for i in instruction_manual:
        id, children = i.split("-")
        id = int(id)
        children = [int(c) for c in children.split(",")]
        graph.add_node(id, children)
    return graph

graph = build_tree(instruction_manual)
middle = find_middle(graph)
coords = place_lights(graph)
aligned = align_grid(coords)
x, y = aligned[2026]
print(middle)
print(f"{x},{y}")

