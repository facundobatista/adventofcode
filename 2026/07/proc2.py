import itertools
import re
from collections import Counter

test_lines = """
A is at 10606,13707
Z is +17,-161 from A
Z is +1,-61 from X
B is +1,-61 from X
R is -91,+60 from D
E is at 10379,13888
G is +0,-0 from H
C is between S and T
R is between S and T
SHOVEL is between F and C
Q is +0,-0 from F
Q is at 9960,13817
D is between E and B
"""
expected_test_result = "10185,13797"
_extra_data_test = "SHOVEL"
_extra_data_real = "X"
extra_data = None


RE_POSITION = r"([A-Z]+) is at (\d+),(\d+)"
RE_DELTA = r"([A-Z]+) is ([+-])(\d+),([+-])(\d+) from ([A-Z]+)"
RE_BETWEEN = r"([A-Z]+) is between ([A-Z]+) and ([A-Z]+)"


def delta(sign_dx, val_dx, sign_dy, val_dy, relative_coords):
    x, y = relative_coords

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
    return result


parsers = [
    (RE_POSITION, "position"),
    (RE_DELTA, "delta"),
    (RE_BETWEEN, "between"),
]


def _parse_lines(lines):
    world = []
    for line in lines:
        for regex, action in parsers:
            if m := re.match(regex, line):
                node_id, *rest = m.groups()
                world.append((node_id, action, rest))
                break
    return world


def run(lines):
    world = _parse_lines(lines)
    print("===== world", world)

    # load extra relationships
    only_between = [(node_id, act, rest) for node_id, act, rest in world if act == "between"]
    for relat1, relat2 in itertools.combinations(only_between, 2):
        node1, _, (id11, id12) = relat1
        node2, _, (id21, id22) = relat2
        if node1 == node2 and id11 == id21:
            world.append((id12, "identity", id22))
        if node1 == node2 and id12 == id22:
            world.append((id11, "identity", id21))
        if id11 == id21 and id12 == id22:
            world.append((node1, "identity", node2))

    mapped = {}

    def _calculate(node_id, action, rest):
        if action == "identity":
            # one is the other
            other = rest
            if node_id in mapped:
                return other, mapped[node_id]
            if other in mapped:
                return node_id, mapped[other]

            # not calculable
            return

        if action == "position":
            # simple and direct
            x, y = rest
            result = (int(x), int(y))
            return node_id, result

        if action == "delta":
            # one from the other, we can choose which one
            sign_dx, val_dx, sign_dy, val_dy, relative_id = rest

            if relative_id in mapped:
                # direct
                coords = mapped[relative_id]
                return node_id, delta(sign_dx, val_dx, sign_dy, val_dy, coords)

            if node_id in mapped:
                # reverse
                sign_dx = "-" if sign_dx == "+" else "+"
                sign_dy = "-" if sign_dy == "+" else "+"
                coords = mapped[node_id]
                return relative_id, delta(sign_dx, val_dx, sign_dy, val_dy, coords)

            # not calculable
            return

        if action == "between":
            id1, id2 = rest

            if id1 in mapped and id2 in mapped:
                # direct
                x1, y1 = mapped[id1]
                x2, y2 = mapped[id2]
                mid_x = (x1 + x2) / 2
                mid_y = (y1 + y2) / 2
                return node_id, (mid_x, mid_y)

            if id1 in mapped and node_id in mapped:
                # id2 is unknown
                x1, y1 = mapped[id1]
                xn, yn = mapped[node_id]
                dx = xn - x1
                dy = yn - y1
                x2 = xn + dx
                y2 = yn + dy
                return id2, (x2, y2)

            if id2 in mapped and node_id in mapped:
                # id1 is unknown
                x2, y2 = mapped[id2]
                xn, yn = mapped[node_id]
                dx = xn - x2
                dy = yn - y2
                x1 = xn + dx
                y1 = yn + dy
                return id1, (x1, y1)

            # not calculable
            return

        raise RuntimeError("can't get here")

    # consume the world by using the information that is calculable
    while True:
        print("========= consume world", len(world))
        for idx, (node_id, action, rest) in enumerate(world):
            print("======== trying", node_id, action, rest)
            result = _calculate(node_id, action, rest)
            if result is not None:
                print("======== YES!", result)
                found_node_id, coords = result
                mapped[found_node_id] = coords
                del world[idx]
                break
        else:
            print("======= world rest", world)
            cnt = Counter()
            for node_id, action, rest in world:
                if action == "identity":
                    other = rest
                    if node_id in mapped:
                        cnt["identity_node"] += 1
                    if other in mapped:
                        cnt["identity_other"] += 1
                elif action == "between":
                    id1, id2 = rest
                    print("======= between", node_id, id1, id2)
                    if node_id in mapped:
                        cnt["between_node"] += 1
                    if id1 in mapped:
                        cnt["between_id1"] += 1
                    if id2 in mapped:
                        cnt["between_id2"] += 1
                elif action == "delta":
                    relative = rest[-1]
                    if node_id in mapped:
                        cnt["delta_node"] += 1
                    if relative in mapped:
                        cnt["delta_relative"] += 1
                else:
                    raise ValueError(f"bad world remaining: {(node_id, action, rest)}")
            print("=== world summary", cnt)
            breakpoint()

            break


    x, y = mapped[extra_data]
    print("========= final", x, y)
    result = f"{int(x)},{int(y)}"
    return result

    # Drawing points is not a solution :(
    #
    # import arcade
    #
    # # remove unnecessary bias
    # translated = {}
    # min_x = min_y = 9999999999999999999
    # for x, y in mapped.values():
    #     min_x = min(min_x, x)
    #     min_y = min(min_y, y)
    # for k, (x, y) in mapped.items():
    #     x -= min_x
    #     y -= min_y
    #     translated[k] = (x, y)

    # # normalize to canvas size
    # canvas_size = 1000
    # normalized = {}
    # max_xy = 0
    # for x, y in translated.values():
    #     max_xy = max(max_xy, x, y)
    # for k, (x, y) in translated.items():
    #     x = x / max_xy * canvas_size
    #     y = y / max_xy * canvas_size
    #     normalized[k] = (x, y)
    # breakpoint()

    # print("===== norm", normalized)
    # arcade.open_window(canvas_size, canvas_size, "Advent of code")
    # arcade.set_background_color(arcade.color.WHITE)
    # arcade.start_render()

    # for x, y in normalized.values():
    #     arcade.draw_circle_filled(x, canvas_size - y, 2, arcade.color.BLUE)
    # arcade.finish_render()
    # arcade.run()
