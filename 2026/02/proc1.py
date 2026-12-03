# test_lines = """
# obbvb
# """
# expected_test_result = 16

# test_lines = """
# roygbv
# """
# expected_test_result = 11

# test_lines = """
# vbgyor
# """
# expected_test_result = 30

test_lines = """
vvvvvv
"""
expected_test_result = 35


class LoopingSeq:
    def __init__(self, waypoints):
        self._max = len(waypoints)
        self._items = waypoints

    def __getitem__(self, pos):
        return self._items[pos % self._max]


def run(lines):
    (program,) = lines
    ls = LoopingSeq("roygbv")

    pos = 0
    for waypoint in program:
        print("==== wp", waypoint, pos)
        pos += 1
        while ls[pos] != waypoint:
            pos += 1
        print("==== found", pos)

    return pos
