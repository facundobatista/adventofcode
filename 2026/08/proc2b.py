import time
from datetime import datetime, timedelta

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


def run(lines):
    seed, password_start, password_length = _parse_lines(lines)
    password_start -= 1  # we start from 0
    password_end = password_start + password_length
    to_find_positions = set(range(password_start, password_end))
    to_find_result = {k: None for k in range(password_start, password_end)}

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
        find_from = 0
        consumables = []
        consume_from = 0
        prev_time = time.time()
        prev_lseq = lseq

        while True:
            # print("======== loop found seq", found, lseq)
            # print("======== loop start wid", start, width, find_from)
            # print("======== loop consumables", consumables, consume_from)
            if lseq % 10000 == 0:
                tdelta = time.time() - prev_time
                done = lseq - prev_lseq
                speed = done / tdelta
                remaining_time = (password_end - lseq) / speed
                eta = datetime.now() + timedelta(seconds=remaining_time)
                print(
                    "======== loop len_found lseq consum",
                    len(found), lseq, len(consumables) - consume_from, eta,
                )
                prev_time = time.time()
                prev_lseq = lseq

            limit_from = start
            limit_to = start + width - 1

            x = found[find_from]
            if limit_from <= x <= limit_to:
                # "consume" it
                extra = limit_to - x
                # print("======= consume!", x, extra)
                find_from += 1
                consumables.append((x, extra))

            for idx in range(len(consumables) - 1, consume_from - 1, -1):
                x, extra = consumables[idx]
                # print("======= consum", idx, x, extra)
                value = lseq + extra

                # print("================= extra value", x, extra, value)
                if value <= store_limit:
                    found.append(value)
                if value >= password_start and value in to_find_positions:
                    # breakpoint()
                    to_find_result[value] = char
                    to_find_positions.remove(value)

                if extra >= x:
                    # consumable done!
                    # print("============ done!!!!")
                    consume_from += 1
                else:
                    consumables[idx] = (x, extra + 2)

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
