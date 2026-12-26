import itertools
import sys

from safe_map import SafeMap

sys.setrecursionlimit(10000)

test_lines_1 = """
...#..
......
F...F.
L..7..
......
...#..
"""
expected_test_result_1 = 662985

test_lines_2 = """
..........
.|.F..|...
..|....-..
...L.F-..J
L...#...-.
.....-...|
..7#L..|..
|.........
..||..-.-.
..........
"""
expected_test_result_2 = 2663193


shape_cost = {
    "|": 2,
    "-": 3,
    "F": 5,
    "7": 7,
    "L": 11,
    "J": 13,
}
height_factor = 1
width_factor = 1000

obstruction = "#"
has_roof = [obstruction, "7", "F", "-"]
has_wall_right = [obstruction, "J", "7", "|"]
has_wall_left = [obstruction, "L", "F", "|"]
has_floor = [obstruction, "L", "J", "-"]
has_conn_right = ["F", "L", "-"]
has_conn_left = ["J", "7", "-"]
has_conn_up = ["J", "L", "|"]
has_conn_dn = ["F", "7", "|"]

# build a combination of possible trace on the basis of restrictions around (clockwise), the bool
# indicates if it provides a connection)
possibles_combinations = {
    # up    right  down   left
    (False, False, False, False): None,  # no connections all around
    (False, False, False, True): None,  # can't have only one connection
    (False, False, True, False): None,  # can't have only one connection
    (False, False, True, True): "7",
    (False, True, False, False): None,  # can't have only one connection
    (False, True, False, True): "-",
    (False, True, True, False): "F",
    (False, True, True, True): None,  # can't have three connections
    (True, False, False, False): None,  # can't have only one connection
    (True, False, False, True): "J",
    (True, False, True, False): "|",
    (True, False, True, True): None,  # can't have three connections
    (True, True, False, False): "L",
    (True, True, False, True): None,  # can't have three connections
    (True, True, True, False): None,  # can't have three connections
    (True, True, True, True): None,  # all connected! we don't have a '+'
}

possibles_cache = {}


def _get_possibles(sm, coord):
    """Get the possible traces in the indicated empty coordinate."""
    print("======= get possible", coord)
    traces = tuple(sm[coord + delta] for delta in SafeMap.RECT_DELTAS)  # clockwise
    if traces in possibles_cache:
        return possibles_cache[traces]

    fingerprints_parts = []
    for trace, has_conns in zip(traces, [has_conn_dn, has_conn_left, has_conn_up, has_conn_right]):
        if trace == sm.EMPTY:
            fingerprints_parts.append([True, False])
        else:
            fingerprints_parts.append([trace in has_conns])

    possibles = []
    for fingerprint in itertools.product(*fingerprints_parts):
        trace = possibles_combinations[fingerprint]
        if trace is not None:
            possibles.append(trace)

    possibles_cache[traces] = possibles
    return possibles


# deltas for connection sides
connection_sides = {
    "|": [SafeMap.DELTA_DOWN, SafeMap.DELTA_UP],
    "-": [SafeMap.DELTA_RIGHT, SafeMap.DELTA_LEFT],
    "F": [SafeMap.DELTA_DOWN, SafeMap.DELTA_RIGHT],
    "7": [SafeMap.DELTA_LEFT, SafeMap.DELTA_DOWN],
    "L": [SafeMap.DELTA_UP, SafeMap.DELTA_RIGHT],
    "J": [SafeMap.DELTA_UP, SafeMap.DELTA_LEFT],
}


def _get_loop(sm, starting_coord):
    """Get the loop size starting from the indicated coordinate."""
    print("======= loop???", starting_coord)
    # the first "next" one is not important (decides the direction we walk the loop)
    trace = sm[starting_coord]
    direction_delta = connection_sides[trace][0]

    coming_from = starting_coord
    coord = starting_coord + direction_delta
    count = 1  # already starting in the next one
    while coord != starting_coord:
        count += 1
        trace = sm[coord]
        side1, side2 = connection_sides[trace]
        coord1 = coord + side1
        coord2 = coord + side2
        if coord1 == coming_from:
            next_coord = coord2
        else:
            assert coord2 == coming_from
            next_coord = coord1

        coming_from = coord
        coord = next_coord

    print("===== count", count)
    return count


def run(lines):
    sm = SafeMap(lines, out_of_map=obstruction)
    print("Start!", sm)

    prev_hash = None
    n = 0
    while True:
        print("==== fix", n)
        n += 1
        # keep iterating until we don't change the map
        if hash(sm) == prev_hash:
            break

        prev_hash = hash(sm)

        for coord, val in sm.walk():
            if sm[coord] != sm.EMPTY:
                continue

            # corners with constraints

            if sm[coord.up] in has_floor:
                if sm[coord.right] in has_wall_left:
                    sm[coord] = "7"
                elif sm[coord.left] in has_wall_right:
                    sm[coord] = "F"

            if sm[coord.down] in has_roof:
                if sm[coord.right] in has_wall_left:
                    sm[coord] = "J"
                elif sm[coord.left] in has_wall_right:
                    sm[coord] = "L"

            if sm[coord.left] in has_wall_right:
                if sm[coord.up] in has_floor:
                    sm[coord] = "F"
                elif sm[coord.down] in has_roof:
                    sm[coord] = "L"

            if sm[coord.right] in has_wall_left:
                if sm[coord.up] in has_floor:
                    sm[coord] = "7"
                elif sm[coord.down] in has_roof:
                    sm[coord] = "J"

            # corners with connections

            if sm[coord.up] in has_conn_dn:
                if sm[coord.right] in has_conn_left:
                    sm[coord] = "L"
                elif sm[coord.left] in has_conn_right:
                    sm[coord] = "J"

            if sm[coord.down] in has_conn_up:
                if sm[coord.right] in has_conn_left:
                    sm[coord] = "F"
                elif sm[coord.left] in has_conn_right:
                    sm[coord] = "7"

            # middles between constraints

            if sm[coord.up] in has_floor and sm[coord.down] in has_roof:
                sm[coord] = "-"

            if sm[coord.left] in has_wall_right and sm[coord.right] in has_wall_left:
                sm[coord] = "|"

            # middles between connections

            if sm[coord.up] in has_conn_dn and sm[coord.down] in has_conn_up:
                sm[coord] = "|"

            if sm[coord.left] in has_conn_right and sm[coord.right] in has_conn_left:
                sm[coord] = "-"

    # get empties (the ones we can try)
    empties = [coord for coord, value in sm.walk() if value == sm.EMPTY]
    print("======= total empties:", len(empties))

    # go filling each empty one with a possible connection
    # - if we get to the end and we filled everything, we verify that there's only one big loop
    #      - if yes, we're done!
    #      - if not, go back one position
    # - on each position, try all possible combinations
    #      - on each combination, go forward
    #      - if no remaining combinations, go back
    traces_quantity = len([_ for _, value in sm.walk() if value != obstruction])

    def _fill(idx):
        if idx == len(empties):
            # no more empties! do we have a winner?
            loop_size = _get_loop(sm, empties[0])
            if loop_size == traces_quantity:
                return True  # done!!!!
            return  # keep going

        coord = empties[idx]
        possibles = _get_possibles(sm, coord)
        print("========== empty", idx, coord, possibles)
        for possible in possibles:
            sm[coord] = possible
            done = _fill(idx + 1)
            if done:
                return True
        sm[coord] = sm.EMPTY

    done = _fill(0)
    assert done
    print("======== Done!\n", sm)

    # sum cost of all parts
    total_cost = 0
    for coord, value in sm.walk():
        if value in (sm.EMPTY, obstruction):
            continue

        cost = shape_cost[value] * (1 + coord.x * width_factor + coord.y * height_factor)
        total_cost += cost

    return total_cost
