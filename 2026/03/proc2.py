from safe_map import SafeMap

test_lines_1 = """
#...#
.....
.....
.....
#...#
"""
expected_test_result_1 = 1

test_lines_2 = """
.#...
....#
.....
#....
...#.
"""
expected_test_result_2 = 1

test_lines_3 = """
..#..
.....
#...#
.....
..#..
"""
expected_test_result_3 = 1

test_lines_4 = """
....#..
.......
#......
.......
......#
.......
..#....
"""
expected_test_result_4 = 1

test_lines_5 = """
#..#..#
.......
.......
#..#..#
.......
.......
#..#..#
"""
expected_test_result_5 = 6

test_lines_6 = """
..#....
....#..
.#....#
...#...
#....#.
..#....
....#..
"""
expected_test_result_6 = 6

test_lines_7 = """
#.###
.##.#
##.##
.#.#.
.##.#
"""
expected_test_result_7 = 5

test_lines_8 = """
#######
#######
#######
#######
#######
#######
#######
"""
expected_test_result_8 = 196


TREE = "#"


def find_squares(sf, pivot_x, pivot_y):
    """Find squares from a position to right/down."""
    print("\n==================== fs", pivot_x, pivot_y)
    count = 0

    # walk through rows, starting in the received ones (as we're exploring it to the right),
    # finishing in the previous-to-last one, as we would need lower corners
    for y in range(pivot_y, sf.max_y - 1):

        # walk to the right of received pivot (it doesn't matter the row, the "upper right" corner
        # will always be to the right
        for x in range(pivot_x + 1, sf.max_x):

            if sf[(x, y)] == TREE:
                # found a potential upper-right corner, validate if there's a square
                print("======= potential upper-right", x, y)
                dx = x - pivot_x
                dy = y - pivot_y
                print("======= potential dx dy", dx, dy)
                lower_left = (pivot_x - dy, pivot_y + dx)
                lower_right = (x - dy, y + dx)
                if sf[lower_right] == TREE and sf[lower_left] == TREE:
                    print("=============== FOUND", dx, dy, lower_left, lower_right)
                    count += 1
    return count


def run(lines):
    sf = SafeMap(lines, out_of_map="x")

    # check each line, each char, squares can be formed only to right/down, so no repetitions
    result = 0
    for y in range(sf.max_y):
        for x in range(sf.max_x - 1):  # ignore last column, at least space for a tree at the right
            item = sf[(x, y)]
            print("======== x, y, ?", x, y, item)
            if item == TREE:
                result += find_squares(sf, x, y)
            print("======== res", result)
    return result
