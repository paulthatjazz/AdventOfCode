# waypoints 
waypoints = ["r", "o", "y", "g", "b", "v"]

# Read the program from input.txt
program = open("input.txt", "r").readlines()[0].strip()

# function to get cost of step
def get_cost(a, b):
    cost = waypoints.index(b) - waypoints.index(a)
    if cost <= 0:
        cost += len(waypoints)
    return cost

# get highest cost move
def get_best_move(c, moves):
    move = ""
    max_cost = 0
    for waypoint in waypoints:
        if moves[waypoint] > 0:
            cost = get_cost(c, waypoint)
            if cost > max_cost:
                max_cost = cost
                move = waypoint
    return move

def part1():
    # Part 1 simply runs the program and calculates the cost of each step
    cost = 0
    curr = "r"
    for i in program:
        cost += get_cost(curr, i)
        curr = i

    print(cost)

## PART 2

def part2():
    # Part 2 first counts how many unique moves the program contains and it's length then it calculates the cost of the best move for each step
    prog_l = len(program)

    moves = {
        "r": program.count("r"),
        "o": program.count("o"),
        "y": program.count("y"),
        "g": program.count("g"),
        "b": program.count("b"),
        "v": program.count("v"),
    }

    new_program = ""
    cost = 0
    curr = "r"

    for i in range(prog_l):
        move = get_best_move(curr, moves)
        new_program += move
        cost += get_cost(curr, move)
        curr = move
        moves[move] -= 1

    print(new_program)
    print(cost)

part1()
part2()