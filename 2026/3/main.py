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


def findSquares():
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

    return squares


def partTwo():
    squares = findSquares()
    print("Found", len(squares), "squares")
    return squares


def squareCorners(x, y, dx, dy):
    # (dx, dy) and that vector turned 90 degrees anticlockwise.
    return (
        (x, y),
        (x + dx, y + dy),
        (x + dx - dy, y + dx + dy),
        (x - dy, y + dx),
    )


def visualise(squares, record=False):
    import math
    import os
    import random
    import pygame
    from PIL import Image

    if not squares:
        print("No squares to draw")
        return

    pygame.init()
    pygame.display.set_caption("Advent of Code 2026 day 3 — finding squares")
    try:
        screen = pygame.display.set_mode((1040, 980), pygame.RESIZABLE)
    except pygame.error as error:
        print("Could not open a window:", error)
        pygame.quit()
        return

    font = pygame.font.SysFont("consolas", 20)
    clock = pygame.time.Clock()

    prepared = []
    for x, y, dx, dy in squares:
        prepared.append({
            "corners": squareCorners(x, y, dx, dy),
            "dx": dx,
            "dy": dy,
            "length": math.hypot(dx, dy),
        })

    trees = [(tree.x, tree.y) for tree in tree_map.trees]

    def fit_camera():
        width, height = screen.get_size()
        scale = min(width, height) / max(tree_map.w - 1, 1) * 0.90
        ox = (width - (tree_map.w - 1) * scale) / 2
        oy = (height - (tree_map.h - 1) * scale) / 2
        return ox, oy, scale

    ox, oy, scale = fit_camera()
    found = 0
    spawned = 0
    particles = []
    latest = None
    hold_ms = 320
    fade_ms = 220
    flakes = []
    for _ in range(900):
        flakes.append({
            "x": random.uniform(-2, tree_map.w + 1),
            "y": random.uniform(-2, tree_map.h + 1),
            "vx": random.uniform(-0.45, 0.45),
            "vy": random.uniform(1.4, 3.6),
            "sway": random.uniform(0.35, 1.4),
            "phase": random.random() * math.tau,
            "size": random.uniform(0.7, 2.1),
            "color": random.choice(((236, 244, 252), (255, 255, 255), (214, 228, 240))),
        })
    min_len = 0
    playing = True
    delay = 30
    elapsed = 0
    dragging = False
    drag_from = (0, 0)
    down_at = (0, 0)
    moved = False
    fill_layer = None

    cell = 6
    tex_w = (tree_map.w - 1) * cell + 1
    tex_h = (tree_map.h - 1) * cell + 1
    def make_tree(tip, leaf, shade, trunk):
        art = (
            "....c....",
            "...aba...",
            "..ababa..",
            "...aba...",
            "..abbba..",
            ".abbbbba.",
            "..abbba..",
            "....d....",
            "....d....",
        )
        colors = {"a": shade, "b": leaf, "c": tip, "d": trunk}
        sprite = pygame.Surface((len(art[0]), len(art)), pygame.SRCALPHA)
        for y, row in enumerate(art):
            for x, pixel in enumerate(row):
                if pixel != ".":
                    sprite.set_at((x, y), colors[pixel])
        return sprite

    pines = {
        1: make_tree((118, 186, 84, 255), (52, 132, 56, 255), (24, 78, 38, 255), (132, 84, 48, 255)),
    }
    bright_pines = {
        1: make_tree((236, 244, 176, 255), (150, 210, 96, 255), (70, 140, 62, 255), (214, 168, 96, 255)),
    }
    pine_anchor = (4, 4)

    def tree_sprite(cache, step):
        step = max(1, step)
        if step not in cache:
            base = cache[1]
            cache[step] = pygame.transform.scale(
                base,
                (base.get_width() * step, base.get_height() * step),
            )
        return cache[step]

    def stamp_tree(cache, pos, step):
        sprite = tree_sprite(cache, step)
        screen.blit(
            sprite,
            (pos[0] - pine_anchor[0] * step, pos[1] - pine_anchor[1] * step),
        )

    def project(point):
        dest_w = max(1, int(round(tex_w * scale / cell)))
        dest_h = max(1, int(round(tex_h * scale / cell)))
        return (
            int(ox) + int(round(point[0] * cell * dest_w / tex_w)),
            int(oy) + int(round(point[1] * cell * dest_h / tex_h)),
        )

    def edge_distance(px, py, corners):
        best = None
        count = len(corners)
        for i in range(count):
            ax, ay = project(corners[i])
            bx, by = project(corners[(i + 1) % count])
            vx, vy = bx - ax, by - ay
            length_sq = vx * vx + vy * vy
            if length_sq == 0:
                distance = math.hypot(px - ax, py - ay)
            else:
                t = max(0, min(1, ((px - ax) * vx + (py - ay) * vy) / length_sq))
                distance = math.hypot(px - (ax + t * vx), py - (ay + t * vy))
            if best is None or distance < best:
                best = distance
        return best

    def pick(px, py):
        best_i = None
        best_d = max(12, scale * 0.55)
        for i, square in enumerate(prepared):
            if square["length"] < min_len:
                continue
            distance = edge_distance(px, py, square["corners"])
            if distance <= best_d:
                best_d = distance
                best_i = i
        return best_i

    snow_colors = (
        (255, 255, 255),
        (236, 244, 255),
        (255, 250, 245),
        (210, 226, 242),
        (248, 252, 255),
    )

    def snow(square, index):
        corners = square["corners"]
        ax, ay = corners[0]
        bx, by = corners[1]
        dxv, dyv = bx - ax, by - ay
        ex, ey = corners[3][0] - ax, corners[3][1] - ay
        side = math.hypot(dxv, dyv)
        per_side = min(72, max(12, int(side / 1.15)))
        interior = min(160, max(20, int((side / 4.0) ** 2)))
        life = hold_ms + fade_ms

        def add(x, y, big, on_edge):
            particles.append({
                "i": index,
                "x": x,
                "y": y,
                "vx": random.uniform(-0.35, 0.35) if on_edge else random.uniform(-0.7, 0.7),
                "vy": random.uniform(0.4, 1.6) if on_edge else random.uniform(1.6, 5.5),
                "sway": random.uniform(0.15, 0.6) if on_edge else random.uniform(0.5, 2.2),
                "phase": random.random() * math.tau,
                "age": 0.0,
                "life": life + random.uniform(-30, 70),
                "color": (255, 255, 255) if on_edge else random.choice(snow_colors),
                "size": random.uniform(2.2, 3.4) if big else random.uniform(0.7, 1.9),
            })

        for _ in range(interior):
            u = random.random()
            v = random.random()
            add(ax + u * dxv + v * ex, ay + u * dyv + v * ey, random.random() < 0.28, False)
        for start, end in zip(corners, corners[1:] + corners[:1]):
            span_x = end[0] - start[0]
            span_y = end[1] - start[1]
            length = math.hypot(span_x, span_y) or 1
            nx, ny = -span_y / length, span_x / length
            for k in range(per_side):
                t = (k + random.random() * 0.85) / per_side
                offset = random.uniform(-0.7, 0.7)
                add(
                    start[0] + span_x * t + nx * offset,
                    start[1] + span_y * t + ny * offset,
                    random.random() < 0.65,
                    True,
                )

    print("Finding", len(prepared), "squares. Each one appears as snow and fades quickly.")
    if record:
        print("Recording a gif. It will be saved when the search finishes.")
    else:
        print("space pauses or replays, arrows step, home restarts, end skips to the last square")
        print("click selects, drag pans, wheel zooms, [ ] filters by size, -/= changes speed, r resets, s saves")

    gif_frames = []
    gif_elapsed = 0
    gif_tail = 0
    gif_every = 70
    running = True
    while running:
        dt = clock.tick(60)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.VIDEORESIZE:
                screen = pygame.display.set_mode(event.size, pygame.RESIZABLE)
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE or event.key == pygame.K_q:
                    running = False
                elif event.key == pygame.K_LEFT:
                    found = max(0, found - 1)
                    playing = False
                elif event.key == pygame.K_RIGHT:
                    found = min(len(prepared), found + 1)
                    playing = False
                elif event.key == pygame.K_UP:
                    found = max(0, found - 25)
                    playing = False
                elif event.key == pygame.K_DOWN:
                    found = min(len(prepared), found + 25)
                    playing = False
                elif event.key == pygame.K_HOME:
                    found = 0
                    playing = False
                elif event.key == pygame.K_END or event.key == pygame.K_a:
                    found = len(prepared)
                    playing = False
                elif event.key == pygame.K_SPACE:
                    if found >= len(prepared):
                        found = 0
                    playing = not playing
                    elapsed = 0
                elif event.key == pygame.K_LEFTBRACKET:
                    min_len = max(0, min_len - 5)
                elif event.key == pygame.K_RIGHTBRACKET:
                    min_len = min(longest, min_len + 5)
                elif event.key == pygame.K_MINUS:
                    delay = min(800, delay + 40)
                elif event.key == pygame.K_EQUALS:
                    delay = max(30, delay - 40)
                elif event.key == pygame.K_r:
                    ox, oy, scale = fit_camera()
                    min_len = 0
                    found = 0
                    playing = True
                    elapsed = 0
                elif event.key == pygame.K_s:
                    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "part2.png")
                    pygame.image.save(screen, path)
                    print("Saved", path)
            elif event.type == pygame.MOUSEWHEEL:
                mx, my = pygame.mouse.get_pos()
                factor = 1.12 if event.y > 0 else 1 / 1.12
                world_x = (mx - ox) / scale
                world_y = (my - oy) / scale
                scale = max(2, min(48, scale * factor))
                ox = mx - world_x * scale
                oy = my - world_y * scale
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                dragging = True
                moved = False
                down_at = event.pos
                drag_from = event.pos
            elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
                dragging = False
                if not moved:
                    chosen = pick(*event.pos)
                    if chosen is not None:
                        found = chosen + 1
                        playing = False
            elif event.type == pygame.MOUSEMOTION and dragging:
                if math.hypot(event.pos[0] - down_at[0], event.pos[1] - down_at[1]) > 4:
                    moved = True
                ox += event.pos[0] - drag_from[0]
                oy += event.pos[1] - drag_from[1]
                drag_from = event.pos

        if playing:
            elapsed += min(dt, delay * 4)
            while elapsed >= delay and found < len(prepared):
                elapsed -= delay
                found += 1
            if found >= len(prepared):
                playing = False

        now = pygame.time.get_ticks()
        if found < spawned:
            if found == 0:
                particles.clear()
                latest = None
            else:
                particles = [particle for particle in particles if particle["i"] < found]
                if latest is not None and latest["i"] >= found:
                    latest = None
            spawned = found
        elif found > spawned:
            start = spawned if found - spawned <= 40 else found - 40
            for i in range(start, found):
                square = prepared[i]
                if square["length"] < min_len:
                    continue
                snow(square, i)
                latest = {"i": i, "born": now}
            spawned = found

        width, height = screen.get_size()
        screen.fill((12, 16, 20))

        if fill_layer is None or fill_layer.get_size() != (width, height):
            fill_layer = pygame.Surface((width, height), pygame.SRCALPHA)

        step_ms = min(dt, 50)
        step_s = step_ms / 1000
        fill_layer.fill((0, 0, 0, 0))
        for flake in flakes:
            drift = math.sin(now * 0.001 + flake["phase"]) * flake["sway"]
            flake["x"] += (flake["vx"] + drift) * step_s
            flake["y"] += flake["vy"] * step_s
            if flake["y"] > tree_map.h + 3:
                flake["y"] = -3
                flake["x"] = random.uniform(-2, tree_map.w + 1)
            elif flake["x"] < -6:
                flake["x"] = tree_map.w + 3
            elif flake["x"] > tree_map.w + 6:
                flake["x"] = -3
            pos = project((flake["x"], flake["y"]))
            if pos[1] >= height or pos[1] < -6 or pos[0] < -6 or pos[0] > width + 6:
                continue
            radius = max(1, int(round(flake["size"] * max(1.0, scale / 6))))
            color = (*flake["color"], 200)
            pygame.draw.circle(fill_layer, color, pos, radius)
            if flake["size"] > 1.55 and radius >= 2:
                x, y = int(pos[0]), int(pos[1])
                pygame.draw.line(fill_layer, color, (x - radius, y), (x + radius, y))
                pygame.draw.line(fill_layer, color, (x, y - radius), (x, y + radius))
        alive = []
        for particle in particles:
            particle["age"] += step_ms
            if particle["age"] >= particle["life"]:
                continue
            sway = math.sin(particle["age"] * 0.007 + particle["phase"]) * particle["sway"]
            particle["x"] += (particle["vx"] + sway) * step_s
            particle["y"] += particle["vy"] * step_s
            alive.append(particle)
            if particle["age"] <= hold_ms:
                fade = 1.0
            else:
                fade = max(0.0, 1 - (particle["age"] - hold_ms) / fade_ms)
            pos = project((particle["x"], particle["y"]))
            if pos[1] >= height or pos[1] < -8 or pos[0] < -8 or pos[0] > width + 8:
                continue
            alpha = int(240 * fade)
            color = (*particle["color"], alpha)
            radius = max(1, int(round(particle["size"] * max(1.0, scale / 6))))
            pygame.draw.circle(fill_layer, color, pos, max(1, radius - 1))
            if particle["size"] > 1.7 and radius >= 2:
                x, y = int(pos[0]), int(pos[1])
                arm = radius + 1
                pygame.draw.line(fill_layer, color, (x - arm, y), (x + arm, y))
                pygame.draw.line(fill_layer, color, (x, y - arm), (x, y + arm))
        particles = alive

        screen.set_clip(pygame.Rect(0, 0, width, height))
        step = max(1, int(round(scale / 6)))
        for tree in trees:
            pos = project(tree)
            if pos[1] >= height or pos[1] < -20 or pos[0] < -20 or pos[0] > width + 20:
                continue
            stamp_tree(pines, pos, step)
        screen.blit(fill_layer, (0, 0))

        if latest is not None and now - latest["born"] <= hold_ms:
            points = [project(corner) for corner in prepared[latest["i"]]["corners"]]
            for point in points:
                stamp_tree(bright_pines, point, step)
        hover = None
        if not dragging:
            mx, my = pygame.mouse.get_pos()
            if my < height:
                hover = pick(mx, my)
        if hover is not None and hover != found - 1:
            hover_points = [project(corner) for corner in prepared[hover]["corners"]]
            pygame.draw.lines(screen, (230, 230, 220), True, hover_points, 1)
        screen.set_clip(None)

        counter = font.render(str(found), True, (236, 242, 236))
        shadow = font.render(str(found), True, (8, 12, 16))
        screen.blit(shadow, (15, 13))
        screen.blit(counter, (14, 12))

        pygame.display.flip()

        if record:
            gif_elapsed += dt
            while gif_elapsed >= gif_every:
                gif_elapsed -= gif_every
                raw = pygame.image.tobytes(screen, "RGB")
                frame = Image.frombytes("RGB", screen.get_size(), raw)
                frame = frame.resize((640, 603), Image.Resampling.BOX)
                gif_frames.append(frame)
            if found >= len(prepared) and not playing and not particles:
                gif_tail += dt
                if gif_tail >= 800:
                    running = False
            else:
                gif_tail = 0

    if record and gif_frames:
        path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "part2.gif")
        print("Writing", len(gif_frames), "frames to", path)
        palette = gif_frames[0].quantize(colors=96)
        encoded = [palette]
        for frame in gif_frames[1:]:
            encoded.append(frame.quantize(palette=palette, dither=Image.Dither.NONE))
        encoded[0].save(
            path,
            save_all=True,
            append_images=encoded[1:],
            duration=gif_every,
            loop=0,
            optimize=True,
        )
        print("Saved", path)

    pygame.quit()


if __name__ == "__main__":
    args = sys.argv[1:]
    if "p1" in args:
        partOne()
    if "p2" in args or "viz" in args or "gif" in args:
        found = partTwo()
        if "viz" in args or "gif" in args:
            visualise(found, record="gif" in args)