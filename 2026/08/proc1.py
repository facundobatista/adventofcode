test_lines = """
Seed: abcde
Password start: 60
Password length: 8
"""
expected_test_result = "dceacbed"


def _parse_lines(lines):
    seed = lines[0].split()[-1]
    password_start = int(lines[1].split()[-1])
    password_length = int(lines[2].split()[-1])
    return seed, password_start, password_length


def run(lines):
    seed, password_start, password_length = _parse_lines(lines)
    password_start -= 1  # we start from 0
    sequence = list(seed)
    idx = 1
    while len(sequence) <= (password_start + password_length):
        sequence.extend(sequence[idx - 1: idx * 2 - 1][::-1])
        idx += 1

    print("========seed", repr(seed))
    for char in sorted(seed):
        positions = [idx for idx, c in enumerate(sequence) if c == char]
        print(char, positions)
        pp = positions[0]
        deltas = []
        for p in positions[1:]:
            deltas.append(p - pp)
            pp = p
        print("=====", deltas)

    return "".join(sequence[password_start:password_start + password_length])
