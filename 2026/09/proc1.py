from safe_map import SafeMap

test_lines_1 = """
...#..
......
F...F.
L..7..
......
...#..
"""
expected_test_result_1 = 290521

test_lines_2 = """
F-7
|#|
L-J
"""
expected_test_result_2 = 50104

test_lines_3 = """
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
expected_test_result_3 = 1853455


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
has_roof = (obstruction, "7", "F", "-")
has_wall_right = (obstruction, "J", "7", "|")
has_wall_left = (obstruction, "L", "F", "|")
has_floor = (obstruction, "L", "J", "-")
has_pipe_right = ("F", "L", "-")
has_pipe_left = ("J", "7", "-")
has_pipe_up = ("J", "L", "|")
has_pipe_dn = ("F", "7", "|")


def run(lines):
    sm = SafeMap(lines, out_of_map=obstruction)
    print("Start!\n", sm)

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

            # corners with pipes

            if sm[coord.up] in has_pipe_dn:
                if sm[coord.right] in has_pipe_left:
                    sm[coord] = "L"
                elif sm[coord.left] in has_pipe_right:
                    sm[coord] = "J"

            if sm[coord.down] in has_pipe_up:
                if sm[coord.right] in has_pipe_left:
                    sm[coord] = "F"
                elif sm[coord.left] in has_pipe_right:
                    sm[coord] = "7"

            # middles between constraints

            if sm[coord.up] in has_floor and sm[coord.down] in has_roof:
                sm[coord] = "-"

            if sm[coord.left] in has_wall_right and sm[coord.right] in has_wall_left:
                sm[coord] = "|"

            # middles between connections

            if sm[coord.up] in has_pipe_dn and sm[coord.down] in has_pipe_up:
                sm[coord] = "|"

            if sm[coord.left] in has_pipe_right and sm[coord.right] in has_pipe_left:
                sm[coord] = "-"

    print("Full!\n", sm)

    # sum cost of all parts
    total_cost = 0
    for coord, value in sm.walk():
        if value in (sm.EMPTY, obstruction):
            continue

        cost = shape_cost[value] * (1 + coord.x * width_factor + coord.y * height_factor)
        total_cost += cost

    return total_cost
