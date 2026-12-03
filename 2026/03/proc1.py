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
.#..#
.....
.....
.#..#
.....
"""
expected_test_result_2 = 1

test_lines_3 = """
.....
.....
.##..
.##..
.....
"""
expected_test_result_3 = 1

test_lines_4 = """
#.###
.##.#
##.##
.#.#.
.##.#
"""
expected_test_result_4 = 1

test_lines_5 = """
#..#
.##.
.##.
#..#
"""
expected_test_result_5 = 2

test_lines_6 = """
#...#
.....
..#.#
.....
#.#.#
"""
expected_test_result_6 = 2

test_lines_7 = """
#...#..
.......
..#...#
.......
#...#..
.......
..#...#
"""
expected_test_result_7 = 2

test_lines_8 = """
.##..
.##.#
.....
#.##.
..##.
"""
expected_test_result_8 = 2

test_lines_9 = """
#.#.#
.....
#.#.#
.....
#.#.#
"""
expected_test_result_9 = 5

test_lines_10 = """
#####
#####
#####
#####
#####
"""
expected_test_result_10 = 30


TREE = "#"


def find_squares(sf, pivot_x, pivot_y):
    """Find squares from a position to right/down."""
    print("======= fs", pivot_x, pivot_y)

    count = 0
    for x in range(pivot_x + 1, sf.max_x):
        if sf[(x, pivot_y)] == TREE:
            # found a potential upper-right corner, validate if there's a square
            edge = x - pivot_x
            lower_left = (pivot_x, pivot_y + edge)
            lower_right = (x, pivot_y + edge)
            if sf[lower_right] == TREE and sf[lower_left] == TREE:
                print("=============== FOUND", edge, lower_left, lower_right)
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
