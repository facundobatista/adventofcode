import copy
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

    # start from first trace, go building a path...
    # - if we get back to the start trace....
    #      - if len of path is the traces quantity, we're done!
    #      - if not, go back one position
    # - on each position, if there's a trace already, use it, else try all possible combinations
    #      - on each combination, go forward
    #      - if no remaining combinations, go back
    traces_quantity = len([coord for coord, value in sm.walk() if value != obstruction])
    print("Full!", sm)

    def _walk_stripe(sm, prev_coord, delta):
        middles = []
        # print("========= _walk", prev_coord, delta)
        # print(sm)
        while True:
            coord = prev_coord + delta
            trace = sm[coord]
            print("====== next", coord, trace)
            if trace == sm.EMPTY:
                return middles, prev_coord, coord

            middles.append(coord)
            side1, side2 = connection_sides[trace]
            coord1 = coord + side1
            coord2 = coord + side2
            # print("================== poss", coord1, coord2)
            if coord1 == prev_coord:
                delta = side2
            else:
                assert coord2 == prev_coord
                delta = side1
            prev_coord = coord

    # pre-calculate stripes so we don't need to walk them everytime; just store the ends, so
    # we can jump between them
    tempsm = copy.deepcopy(sm)
    precalculated_stripes = {}
    while True:
        # if all empty, we're done
        for coord, value in tempsm.walk():
            if value not in (SafeMap.EMPTY, obstruction):
                break
        else:
            break

        # walk both sides of the found trace
        side1, side2 = connection_sides[value]
        middles1, end1, exit1 = _walk_stripe(tempsm, coord, side1)
        middles2, end2, exit2 = _walk_stripe(tempsm, coord, side2)
        length = len(middles1) + len(middles2) + 1  # 1: only coord; middles include ends

        if length == 1:
            # no middles, can't store proper exits as end1 and end2 are the same coord!
            assert end1 == end2
            trace = tempsm[end1]
            side1, side2 = connection_sides[trace]
            coord1 = end1 + side1
            coord2 = end1 + side2
            precalculated_stripes[end1] = (True, coord1, coord2)
        else:
            # not simple jump
            precalculated_stripes[end1] = (False, end2, length, exit2)
            precalculated_stripes[end2] = (False, end1, length, exit1)

        # remove this strip from temp map
        for coord in itertools.chain(middles1, middles2, [coord]):
            tempsm[coord] = SafeMap.EMPTY
    print(sm)
    print("========= precalc stripes", precalculated_stripes)

    # we start from one stripe end, so we don't need to check loops in the middle
    start_trace_coord = next(coord for coord in precalculated_stripes.keys())

    print("======= start and total traces", start_trace_coord, traces_quantity)
    print_delay = 0

    def _fill(coming_from, coord, path_len):
        nonlocal print_delay
        print_delay += 1
        if print_delay > 10000:  # or True:
            print("===== _fill", coming_from, coord, path_len)
            print_delay = 0
        # print(sm)

        if coord in precalculated_stripes:
            jump_simple, *jump_data = precalculated_stripes[coord]
            if jump_simple:
                # stripe of length one, we need to calculate the exit coord
                coord1, coord2 = jump_data
                if coord1 == coming_from:
                    exit_coord = coord2
                else:
                    assert coord2 == coming_from
                    exit_coord = coord1

                # print("============= stripe len one!", coord, exit_coord)
                path_len += 1
            else:
                (coord, jumped, exit_coord) = jump_data
                # print("============= stripe pre calc!", coord, jumped, exit_coord)
                path_len += jumped
            if coord == start_trace_coord:
                # closed a loop! do we have a winner?
                print("=========== LOOOOOOOOOOOOP current", path_len)
                if path_len == traces_quantity:
                    return True  # done!!!!
                return  # keep going

            # leave it as we're exiting the stripe
            coming_from = coord
            coord = exit_coord

        possibles = _get_possibles(sm, coord)
        # print("========== possibles", coord, possibles)
        for possible in possibles:
            sm[coord] = possible

            side1, side2 = connection_sides[possible]
            coord1 = coord + side1
            coord2 = coord + side2
            # print("================== poss", coord, possible, coord1, coord2)
            if coord1 == coming_from:
                next_coord = coord2
            else:
                assert coord2 == coming_from
                next_coord = coord1

            if next_coord == start_trace_coord:
                # closed a loop! do we have a winner?
                print("=========== LOOOOOOOOOOOOP standard", path_len)
                if path_len == traces_quantity:
                    return True  # done!!!!
                return  # keep going

            done = _fill(coord, next_coord, path_len + 1)
            if done:
                return True
        sm[coord] = sm.EMPTY

    # as we start from one stripe end, we don't care where we come from (as direction is
    # determined by the stripe itself
    done = _fill(None, start_trace_coord, 1)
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
