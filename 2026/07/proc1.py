import re

test_lines = """
A is at 10606,13707
B is +17,-161 from A
C is -91,+60 from D
E is at 10379,13888
G is +0,-0 from H
SHOVEL is between F and C
F is at 9960,13817
D is between E and B
"""
expected_test_result = "10185,13797"


RE_POSITION = r"([A-Z]+) is at (\d+),(\d+)"
RE_DELTA = r"([A-Z]+) is ([+-])(\d+),([+-])(\d+) from ([A-Z]+)"
RE_BETWEEN = r"([A-Z]+) is between ([A-Z]+) and ([A-Z]+)"

world = {}


def get(node_id):
    print("======== get node id", repr(node_id))
    action, data = world[node_id]
    print("======== current", action, data)
    if action == "defined":
        x, y = data
    else:
        x, y = action(*data)
        print("===== new", x, y)
        world[node_id] = ("defined", x, y)
    return x, y


def f_position(x, y):
    print("====== f_pos inp", (x, y))
    result = (int(x), int(y))
    print("====== f_pos res", result)
    return result


def f_delta(sign_dx, val_dx, sign_dy, val_dy, relative_id):
    print("====== f_del inp", (sign_dx, val_dx, sign_dy, val_dy, relative_id))
    x, y = get(relative_id)

    dx = int(val_dx)
    if sign_dx == "-":
        dx *= -1
    else:
        assert sign_dx == "+"
    dy = int(val_dy)
    if sign_dy == "-":
        dy *= -1
    else:
        assert sign_dy == "+"
    result = (x + dx, y + dy)
    print("====== f_del res", result)
    return result


def f_between(id1, id2):
    print("====== f_bet inp", (id1, id2))
    x1, y1 = get(id1)
    x2, y2 = get(id2)

    mid_x = (x1 + x2) / 2
    assert mid_x.is_integer()
    mid_x = int(mid_x)

    mid_y = (y1 + y2) / 2
    assert mid_y.is_integer()
    mid_y = int(mid_y)

    result = mid_x, mid_y
    print("====== f_bet res", result)
    return result


parsers = [
    (RE_POSITION, f_position),
    (RE_DELTA, f_delta),
    (RE_BETWEEN, f_between),
]


def _parse_lines(lines):
    for line in lines:
        for regex, func in parsers:
            if m := re.match(regex, line):
                node_id, *rest = m.groups()
                world[node_id] = (func, rest)
                break


def run(lines):
    _parse_lines(lines)
    print("===== world", world)

    x, y = get("SHOVEL")
    result = f"{x},{y}"
    return result
