import re
import sys

example_buttons_text = "[9] [*9] [/2] [1->9] [oct] [bksp]"
buttons_text = open("input.txt", "r").read().splitlines()[0]

buttons = buttons_text.split(" ")

def pressBtn(button, display):
    print(button, display)
    ## [A]
    if re.match(r"\[(\d+)\]", button):
        return int(display * 10 + int(button[1:-1]))
    ## [*A]
    if re.match(r"\[(\*)\d+\]", button):
        return display * int(button[2:-1])
    ## [/A]
    if re.match(r"\[(\/)\d+\]", button):
        return display // int(button[2:-1])
    ## [A->B]
    if re.match(r"\[(\d+)->(\d+)\]", button):
        return int(str(display).replace(re.match(r"\[(\d+)->(\d+)\]", button).group(1), re.match(r"\[(\d+)->(\d+)\]", button).group(2)))
    ## [oct]
    if button == "[oct]":
        return int(str(oct(display))[2:])
    ## [bksp]
    if button == "[bksp]":
        return 0 if display < 10 else int(str(display)[:-1])

def partOne():
    # Ugly brute force solution
    display = 0
    results = []

    for button in buttons:
        display = 0
        # one press of the button
        display = pressBtn(button, display)
        x1 = display
        results.append(display)
        for button in buttons:
            display = x1
            # two presses of the button
            display = pressBtn(button, display)
            x2 = display
            results.append(display)
            for button in buttons:
                display = x2
                # three presses of the button
                display = pressBtn(button, display)
                results.append(display)

    print(sum(set(results)))

def partTwo():
    # Chad elegant recursive solution
    sys.setrecursionlimit(20000)
    results = set()

    def search(display):
        if display > 9999 or display in results:
            return
        results.add(display)
        for button in buttons:
            search(pressBtn(button, display))

    search(0)
    print(sum(results))


partTwo()