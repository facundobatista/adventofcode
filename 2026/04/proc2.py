
test_lines_1 = """
o??v???y
"""
expected_test_result_1 = 5
test_lines_2 = """
??bg?v??
"""
expected_test_result_2 = 4
test_lines_3 = """
rro??
?g
?g???
??r?????
??g?
??
yy?v?o
???v
b?g??
?y??v?or
????r?o
??
?????
?r??v?r
"""
expected_test_result_3 = 16


def cut_parts(line, size):
    """Return parts of the line of indicated size (last may be smaller)."""
    parts = []
    start = 0
    while start < len(line):
        parts.append(line[start:start + size])
        start += size

    # complete last part to the length of the others
    parts[-1] += "?" * (len(parts[0]) - len(parts[-1]))
    return parts


def calc_line(line):
    """Get the value for line."""
    print("\n========= calc?", repr(line))
    for n in range(1, len(line)):
        parts = cut_parts(line, n)
        print("checking", n, parts)
        for column in zip(*parts):
            print("====== column", column)
            items = set(column)
            items.discard("?")
            if len(items) >= 2:
                # more than one non-? color; not useful
                break
        else:
            # got them all in good shape
            return n


def run(lines):
    return calc_line("".join(lines))
