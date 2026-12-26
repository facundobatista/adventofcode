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


def _fill_obvius(sm):
    """Fill the obvius pieces from current state."""
    filled = set()
    while True:
        # print("==== obvius", len(filled))
        prev_filled = len(filled)

        for coord, val in sm.walk():
            if sm[coord] != sm.EMPTY:
                continue

            possibles = _get_possibles(sm, coord)
            if len(possibles) == 1:
                # only one! fill it!
                filled.add(coord)
                sm[coord] = possibles[0]
            elif len(possibles) == 0:
                # broken, revert changes and return None
                for coord in filled:
                    sm[coord] = sm.EMPTY
                return

        if len(filled) == prev_filled:
            # nothing new in the last pass, we're done
            return filled


def _get_loop(sm, starting_coord):
    """Get the loop size starting from the indicated coordinate."""
    # print("======= loop???", starting_coord)
    # the first "next" one is not important (decides the direction we walk the loop)
    trace = sm[starting_coord]
    direction_delta = connection_sides[trace][0]

    coming_from = starting_coord
    coord = starting_coord + direction_delta
    elements = {coming_from, coord}
    while coord != starting_coord:
        trace = sm[coord]
        # print("======== loop trace", coming_from, coord, trace)
        if trace == sm.EMPTY:
            # interrupted!
            return False, elements

        side1, side2 = connection_sides[trace]
        coord1 = coord + side1
        coord2 = coord + side2
        if coord1 == coming_from:
            next_coord = coord2
        else:
            assert coord2 == coming_from
            next_coord = coord1

        elements.add(next_coord)
        coming_from = coord
        coord = next_coord

    return True, elements


def run(lines):
    sm = SafeMap(lines, out_of_map=obstruction)
    print("Start!", sm)
    _fill_obvius(sm)

    # start from first trace, go building a path...
    # - if we get back to the start trace....
    #      - if len of path is the traces quantity, we're done!
    #      - if not, go back one position
    # - on each position, if there's a trace already, use it, else try all possible combinations
    #      - on each combination, go forward
    #      - if no remaining combinations, go back
    traces_quantity = len([coord for coord, value in sm.walk() if value != obstruction])
    print("======= Aiming to traces_quantity", traces_quantity)
    all_empties = [coord for coord, value in sm.walk() if value == sm.EMPTY]
    print("======= Total empties:", len(all_empties))
    print("Full!", sm)
    status = ["?"] * len(all_empties)
    sample_print = 10

    def _fill(idx):
        nonlocal sample_print

        coord = all_empties[idx]
        # print(sm)

        possibles = _get_possibles(sm, coord)
        status[idx] = len(possibles)
        # print("===== _fill", "--" * idx, idx, coord, len(possibles), possibles)
        for possible in possibles:
            status[idx] -= 1
            sample_print -= 1
            if sample_print == 0:
                print()
                print("".join(map(str, status)))
                sample_print = 10

            # print(sm)
            sm[coord] = possible
            filled = _fill_obvius(sm)
            # print("============ trying poss", idx, possible, len(filled))
            if filled is None:
                # ended up in an invalid scenario, this possible is not a real possibility
                sm[coord] = sm.EMPTY
                continue

            # check if we have premature loops
            bad_loop_situation = False
            _new_coords = filled | {coord}
            while _new_coords:
                _new_coord = _new_coords.pop()
                loop_found, loop_elements = _get_loop(sm, _new_coord)
                # print("======== check loop", _new_coord, loop_found, loop_elements)
                if loop_found:
                    # we do have a loop!
                    if len(loop_elements) == traces_quantity:
                        # the loop covers all the traces! we're done!
                        return True

                    # the loop is a small one
                    bad_loop_situation = True
                    break

                _new_coords -= loop_elements

            if bad_loop_situation:
                # this scenario is also not good, this possible is not a real possibility
                sm[coord] = sm.EMPTY
                for _new_coord in filled:
                    sm[_new_coord] = sm.EMPTY
                continue

            # this possible is good, go for the next one
            done = _fill(idx + 1)

            if done:
                return True

            # going deeper didn't work out, restore before going up
            sm[coord] = sm.EMPTY
            for _new_coord in filled:
                sm[_new_coord] = sm.EMPTY

        status[idx] = "?"

    # as we start from one stripe end, we don't care where we come from (as direction is
    # determined by the stripe itself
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
