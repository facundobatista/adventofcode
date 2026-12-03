from collections import Counter

test_lines_1 = """
rybryb
"""
expected_test_result_1 = 32

test_lines_2 = """
vrvbvg
"""
expected_test_result_2 = 33

test_lines_3 = """
groovyyoyo
"""
expected_test_result_3 = 55

test_lines_4 = """
roygbvroygbvroygbv
"""
expected_test_result_4 = 103


class LoopingSeq:
    def __init__(self, waypoints):
        self._max = len(waypoints)
        self._items = waypoints

    def __getitem__(self, pos):
        return self._items[pos % self._max]


def run(lines):
    (program,) = lines

    # original waypoints sequence "roygbv" ordered so the jump is longest between them (5)
    farthest = iter("rvbgyo")

    colors_count = Counter(program)
    print("======= count", colors_count)
    distance = 0
    for waypoint in farthest:
        print("======= waypoint 0", waypoint)
        if distance == 0:
            # no jump if just started
            jump = 0
        else:
            jump = 5
            while waypoint not in colors_count:
                jump -= 1
                try:
                    waypoint = next(farthest)
                except StopIteration:
                    waypoint = None
                    break
        if waypoint is None:
            break
        print("======= waypoint 1", waypoint, jump)
        distance += jump
        print("======= dist (jump)", distance)
        movements = colors_count[waypoint]
        if jump:
            movements -= 1  # consumed in the jump
        distance += movements * 6
        print("======= dist (move)", distance)

    return distance
