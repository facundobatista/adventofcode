test_lines = """
Seed: abcde
Password start: 60
Password length: 8
"""
expected_test_result = "dceacbed"  # simple
#expected_test_result = "edebcaac"  # with extra trillion


def _parse_lines(lines):
    seed = lines[0].split()[-1]
    password_start = int(lines[1].split()[-1]) #+ 100000000000000
    password_length = int(lines[2].split()[-1])
    return seed, password_start, password_length


def run(lines):
    seed, password_start, password_length = _parse_lines(lines)
    password_start -= 1  # we start from 0
    password_end = password_start + password_length
    to_find_positions = set(range(password_start, password_end))
    to_find_result = {k: None for k in range(password_start, password_end)}

    # ---- para el primero ("a" en 0)
    # start = 0
    # width = 1
    # lseq = len(seed) 5

    # aes = [0]

    # lseq = len(seed) 5

    # 0)
    # start = 0
    # width = 1
    # [0 al 0 + 1 - 1 = 0]: encontramos un 0, extra 0
    # lseq += width 6


    # 1)
    # np = start + lseq + width - 1
    # aes = [5]
    # lseq += width  6

    # 2)
    # start = 1
    # width = 2
    # (no llego)
    # aes = [5]
    # lseq 8

    # 3)
    # start = 2
    # width = 3
    # (2 al 2 + 3 - 1 = 4, nada)
    # aes = [5]
    # lseq 11

    # 4)
    # start = 3
    # width = 4
    # (3 al 3 + 4 - 1 = 6, encontramos un 5 (extra 1)
    #     np = lseq(ant) + extra = 12
    #     aes = [5, 12]
    # lseq 15

    # 5)
    # start = 4
    # width = 5
    # (4 al 4 + 5 -1 = 8, encontramos un 5 (extra 3)
    #     np = lseq(ant) + extra = 18
    #     aes = [5, 12, 18]
    # lseq = 20

    # 6)
    # start = 5
    # width = 6
    # (5 al 5 + 6 -1 = 10, encontramos un 5 (extra 5)
    #     np = lseq(ant) + extra = 25
    #     aes = [5, 12, 18, 25]
    # lseq = 26

    # 7)
    # start = 6
    # width = 7
    # [6 al 6 + 7 -1 = 12], encontramos un 12 (extra 0)
    #     np = lseq(ant) + extra = 26
    #     aes = [5, 12, 18, 25, 26]
    # lseq 33

    # 7)
    # start = 7
    # width = 8
    # [7 al 7 + 8 -1 = 14], encontramos un 12 (extra 2)
    #     np = lseq(ant) + extra = 35
    #     aes = [5, 12, 18, 25]
    # lseq 33


    # ---- para el primero ("b" en 1)
    # bes = [1]
    # lseq = len(seed) 5
    # start = 0
    # width = 1

    # 0)
    # [0 al 0 + 1 - 1 = 0]: nada
    # lseq += width 6

    # 1)
    # start = 1
    # width = 2
    # [1 al 1 + 2 -1 = 2], encontramos un 1 (extra 1)
    #     np = lseq(ant) + extra = 7
    #     bes = [1, 7]
    # lseq 8

    # 2)
    # start = 2
    # width = 3
    # [2 al 2 + 3 -1 = 4], nada
    # lseq 11

    # 2)
    # start = 2
    # width = 3
    # [2 al 2 + 3 -1 = 4], nada
    # lseq 11

    # 3)
    # start = 3
    # width = 4
    # [3 al 3 + 4 -1 = 6], nada
    # lseq 15

    # 4)
    # start = 4
    # width = 5
    # [4 al 4 + 5 -1 = 8], extra 1
    #     np = lseq(ant) + extra = 16
    #     bes = [1, 7, 16]
    # lseq 20

    # after this, we'll stop storing in find, as we'll never get to use them (only use them with
    # start -> start+width, and lseq grows much faster to get to the password positions)
    # iow
    #   1+2+ ...... + n
    # means that n and n+1 will get values together with lseq big enough ... but as we search
    # between n-1 and (n-1 + n), we double n
    x = 0
    store_limit = 1
    while x < password_end:
        x += store_limit
        store_limit += 1
    store_limit *= 2
    print("====== store limit", store_limit)


    for idx, char in enumerate(seed):
        assert seed.count(char) == 1
        print("\n============ search!", idx, repr(char))
        found = [idx]
        lseq = len(seed)
        start = 0
        width = 1
        check_find_from = 0

        while True:
            if start % 1000 == 0:
                print("======== loop", len(found), found[-1], lseq, start, width, check_find_from)
            print("======== loop found seq", found, found[-1], lseq)
            print("======== loop start wid", start, width, check_find_from)

            limit_from = start
            limit_to = start + width - 1

            in_the_range = []
            for idx in range(check_find_from, len(found)):
                x = found[idx]
                if x < limit_from:
                    check_find_from += 1
                    continue
                if x > limit_to:
                    break
                in_the_range.append(x)

            print("============= in the range", in_the_range)
            for x in reversed(in_the_range):
                extra = limit_to - x
                value = lseq + extra
                print("================= extra value", x, extra, value)
                if value <= store_limit:
                    found.append(value)
                # print("===== detected", x, extra, len(found))
                if value >= password_start and value in to_find_positions:
                    # breakpoint()
                    to_find_result[value] = char
                    to_find_positions.remove(value)

            lseq += width
            start += 1
            width += 1
            if lseq > password_end:
                break

    print("=========== to_find_result", to_find_result)
    assert not to_find_positions

    result = "".join(
        to_find_result[k]
        for k in range(password_start, password_end)
    )
    return result

"""
    ---- para el primero ("b" en 1)
    bes = [1]
    lseq = len(seed) 5
    start = 0
    width = 1

    0)
    [0 al 0 + 1 - 1 = 0]: nada
    lseq += width 6

    1)
    start = 1
    width = 2
    [1 al 1 + 2 -1 = 2], encontramos un 1 (extra 1)
        np = lseq(ant) + extra = 7
        bes = [1, 7]
    lseq 8

    2)
    start = 2
    width = 3
    [2 al 2 + 3 -1 = 4], nada
    lseq 11

    2)
    start = 2
    width = 3
    [2 al 2 + 3 -1 = 4], nada
    lseq 11

    3)
    start = 3
    width = 4
    [3 al 3 + 4 -1 = 6], nada
    lseq 15

    4)
    start = 4
    width = 5
    [4 al 4 + 5 -1 = 8], extra 1
        np = lseq(ant) + extra = 16
        bes = [1, 7, 16]
    lseq 20
"""
