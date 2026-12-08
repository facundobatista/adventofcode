import itertools

test_lines = """
rgbrgbrgbr
?rv
o??v???y
??bg?v??
??b?????
???
"""
expected_test_result = 16


def investigate(line):
    """Try all the combinations filling '?' with something that may trigger a repetition."""
    chars = list(set(line.replace("?", "")))
    places = line.count("?")
    print("======= investigate", repr(line), places, chars)
    best_value = 9999999999999999999
    for sequence in itertools.product(chars, repeat=places):
        print("============== seq", sequence)
        sequence = iter(sequence)
        option = "".join(orig if orig != "?" else next(sequence) for orig in line)
        print("============== opt", repr(option))
        value = un_repeat(option)
        print("============== val", value)
        if value == 1:
            # unbeatable
            return 1
        best_value = min(best_value, value)
    return best_value


def un_repeat(line):
    """Find the length of the shortest token that repeats itself."""
    print("=============== un repeat", repr(line))
    for tokenlen in range(1, len(line)):
        token = line[:tokenlen]
        print("====== token len", tokenlen, repr(token))
        start = tokenlen
        while start < len(line):
            attempt = line[start:start + tokenlen]
            print("===== try", repr(attempt))
            if len(attempt) < tokenlen:
                token = token[:len(attempt)]
            if attempt != token:
                # different
                break
            start += tokenlen
        else:
            # went through the whole line and the token repeated itself!
            print("====== found!", tokenlen)
            return tokenlen

    # at this point all the substrings where checked
    print("============ no repeat", len(line))
    return len(line)


def calc_line(line):
    """Get the value for line."""
    print("\n========= calc?", repr(line))
    line = line.strip("?")
    if not line:
        result = 1
    elif "?" not in line:
        result = un_repeat(line)
    else:
        result = investigate(line)
    print("========= calc!", result)
    return result


def run(lines):
    return sum(calc_line(line) for line in lines)
