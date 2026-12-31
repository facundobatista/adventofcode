import math

from safe_map import SafeMap

test_lines = """
###################
#@#...#@....#@....#
#.#.#.#.###.#.#####
#...#.#.#.#.#.#...#
#.#####.#.#.#.#.#.#
#....S#...#S#...#S#
###################

#########################
#@..#.#@....#@..#.#@....#
#.###.#.#####.#.#.#####.#
#.....#.#...#.#.#.#.#...#
#####.#.#.###.###.#.#.###
#....S#....S#....S#....S#
#########################

#########################
#@..#...#@....#.#@......#
#.#.#.#.#.#####.#.#.#####
#.#...#.#.#.....#.#.....#
#.#######.#.###.#.#####.#
#...#...#.#...#.#.#...#.#
#.#.#.###.###.#.#.###.#.#
#.#....S#.....#S#...#..S#
#########################
"""
expected_test_result = 48384

PATH = "."
CRYSTAL = "#"
ROBOT = "@"
SHELTER = "S"


def _parse_lines(lines):
    smaps = []
    region = []
    for line in lines:
        if line:
            region.append(line)
        else:
            sm = SafeMap(region)
            smaps.append(sm)
            region = []

    sm = SafeMap(region)
    smaps.append(sm)
    return smaps


def _validate_isolation(sm):
    """Check that every robot is isolated from the other one.

    By visual inspection, this should happen as every robot has a complete wall/column of
    crystals at their left.
    """
    robots_coords = []
    for coord, value in sm.walk():
        if value == ROBOT:
            robots_coords.append(coord)

    for coord in robots_coords:
        wall_x = coord.x - 1
        for y in range(sm.max_y):
            assert sm[(wall_x, y)] == CRYSTAL


def _get_min_path_length(sm, coord):
    paths_found = []
    walked = set()

    def _explore(coord, lenpath):
        # print("===== explore", coord, walked)
        walked.add(coord)

        for delta in sm.RECT_DELTAS:
            maybe = coord + delta
            next_val = sm[maybe]
            if next_val == PATH and maybe not in walked:
                # we can go there!
                _explore(maybe, lenpath + 1)

            if next_val == SHELTER:
                # print("============== shelter!!!", coord)
                paths_found.append(lenpath + 1)

    _explore(coord, 0)
    return paths_found


def run(lines):
    smaps = _parse_lines(lines)
    for sm in smaps:
        _validate_isolation(sm)

    regionlens = []
    for sm in smaps:
        print(sm)

        robots_coords = []
        for coord, value in sm.walk():
            if value == ROBOT:
                robots_coords.append(coord)

        minpathlens = []
        for coord in robots_coords:
            print("\n========== ROBOT", coord)
            pathlens = _get_min_path_length(sm, coord)
            print("============= pathlens", pathlens)
            minpathlens.append(min(pathlens))

        regionlens.append(sum(minpathlens))

    return math.prod(regionlens)
