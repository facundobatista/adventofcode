"""Done using this solution:

https://www.reddit.com/r/adventofcode/comments/1yg8atm/2026_day_8_part_2_im_missing_what_the_pattern_is/
"""  # noqa

test_lines = """
Seed: abcde
Password start: 60
Password length: 8
"""
expected_test_result = "dceacbed"  # simple
expected_test_result = "edebcaac"  # with extra trillion


def _parse_lines(lines):
    seed = lines[0].split()[-1]
    password_start = int(lines[1].split()[-1]) + 100000000000000
    password_length = int(lines[2].split()[-1])
    return seed, password_start, password_length


def _get_triangular(end):
    step = 1
    while True:
        triangular_number = step * (step + 1) // 2
        if triangular_number >= end:
            break
        step += 1
    return step, triangular_number


def run(lines):
    seed, password_start, password_length = _parse_lines(lines)
    print("======= orig", seed, password_start, password_length)
    seed_len = len(seed)

    found = []
    for target in range(password_start, password_start + password_length):
        print("n========== searching!!", target)

        while target > seed_len:
            print("====== target?", target)
            step, triangular_number = _get_triangular(target - seed_len)
            last_position = triangular_number + seed_len
            print("==== last position", last_position)
            print("====== step", step)

            # letter in last_position is same than step, last_position-1 is step+1 (as it's copied
            # backwards)... so, letter in target is the same than in new_target
            new_target = (last_position - target) + step
            print(f"======== meaning {target} is a copy of {new_target}")
            if new_target <= seed_len:
                break
            target = new_target

        # so far, the problem talks about the Nth position, but to reference the string by
        # position we start from 0, so that's why the '- 1'
        pos = new_target - 1
        print("============ found!!", repr(seed[pos]))
        found.append(seed[pos])

    return "".join(found)
