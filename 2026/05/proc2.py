test_lines = """
[9] [*9] [/2] [1->9] [oct] [bksp]
"""
expected_test_result = 35332647


def fg_append(base):
    """Append base to the displayed value. If displayed value was 0, it is replaced with base.

    0 : [3] -> 3
    3 : [3] -> 33
    """

    def func(value):
        if value == 0:
            return base
        return int(str(value) + str(base))

    return func


def fg_multiply(base):
    """Multiply the displayed value by base.

    0 : 11 -> 0
    123 : 11 -> 1353
    """

    def func(value):
        return value * base

    return func


def fg_divide(base):
    """Divide the displayed value by base, rounded down.

    118 : 7 -> 16
    16: 7 -> 2
    """

    def func(value):
        return value // base

    return func


def fg_replace(b1, b2):
    """ Replace all instances of b1 in the displayed value with b2.

    101 : 1, 8 -> 808.
    0 : 0, 8 -> 8.
    """
    b1, b2 = str(b1), str(b2)

    def func(value):
        return int(str(value).replace(b1, b2))

    return func


def fg_backspace():
    """Remove the rightmost digit of the displayed value.

    ? -> 0
    26 -> 2
    """

    def func(value):
        trimmed = str(value)[:-1]
        return int(trimmed) if trimmed else 0

    return func


def fg_octal():
    """Replace the displayed value with the digits of its octal representation.

    123 -> 173
    173 -> 255
    """

    def func(value):
        return int(oct(value)[2:])

    return func


def generate_funcs(items):
    funcs = []
    for item in items:
        assert item[0] == "[" and item[-1] == "]"
        code = item[1:-1]

        if code == "oct":
            func = fg_octal()
        elif code == "bksp":
            func = fg_backspace()
        elif code[0] == "/":
            func = fg_divide(int(code[1:]))
        elif code[0] == "*":
            func = fg_multiply(int(code[1:]))
        elif "->" in code:
            func = fg_replace(*map(int, code.split("->")))
        else:
            func = fg_append(int(code))

        func.name = code
        funcs.append(func)

    return funcs


def run(lines):
    (line,) = lines
    items = line.split()

    all_functions = generate_funcs(items)
    results = set()
    pending = [0]

    # a graph, apply all the functions on every node... if the resulting new is new, we
    # call all the functions there, but if it was old we ignore it (as it was visited
    # before)... each node is a result, so we just have that to cache
    while pending:
        node = pending.pop()
        for func in all_functions:
            print("======= applying", node, repr(func.name))
            val = func(node)
            if val > 9999:
                # out of display, ignore this result
                continue

            exists = val in results
            print("=======      val", val, exists)
            if not exists:
                results.add(val)
                pending.append(val)

    return sum(results)
