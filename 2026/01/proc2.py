from collections import Counter

test_lines = """
57
57
55
57
76
78
57
45
43
78
43
76
43
78
57
45
57
76
43
43
76
"""
expected_test_result = 193050


def _parse_lines(lines):
    return [int(x) for x in lines]


def run(lines):
    items = _parse_lines(lines)
    cnt = Counter(items)
    bottom_3_items = cnt.most_common()[-3:]
    result = 1
    for value, _ in bottom_3_items:
        result *= value
    return result
