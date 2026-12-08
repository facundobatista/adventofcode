from sympy import factorint

test_lines = """
7-8
6-9,8
1-4,6
5-7,6,2
9-2,4
3-1
8-3
"""
expected_test_result = 6


def _parse_lines(lines):
    data = {}
    for line in lines:
        lid_str, rest_raw = line.split("-")
        lid = int(lid_str)
        rest = set(map(int, rest_raw.split(",")))
        data[lid] = rest

    # make it bidirectional
    for lid, connections in list(data.items()):
        for conn in connections:
            if conn in data:
                data[conn].add(lid)
            else:
                data[conn] = {lid}
    return data


def get_center_distance(data):
    lights_quantity = len(data.keys())
    print("====== quant", lights_quantity)
    primes = factorint(lights_quantity)
    assert len(primes) == 1
    ((k, v),) = primes.items()
    assert v == 2  # square
    center_distance = k // 2 + 1
    return center_distance


def get_edges(data, corner):
    # extend both sides from it
    edge1 = []
    edge2 = []
    l1, l2 = data[corner]
    edge1.append(l1)
    edge2.append(l2)
    print("========== layer init", corner, l1, l2)

    for edge in (edge1, edge2):
        while True:
            print("======= extending edge", edge)
            last_light = edge[-1]
            connections = data[last_light]
            if len(connections) == 2:
                # it's the other corner!
                break

            for conn in connections:
                print("====== search next", conn)
                if conn in edge or conn == corner:
                    # coming from there
                    continue
                if len(data[conn]) == 4:
                    # don't go "inside"
                    continue
                print("====== found!")
                break
            else:
                raise ValueError("bad next")
            edge.append(conn)

    return edge1, edge2


def run(lines):
    data = _parse_lines(lines)

    # understand that it's a square with an odd quantity of nodes in the edge, so we have a
    # simple concept of "center"

    # to reason with:
    #
    #      a b c d e
    #      f g h i j
    #      k l m n o
    #      p q r s t
    #      u v w x y

    # Algorithm: we'll go concentrically in, layer by layer of rings; when get to "center
    # distance" we achieved the center; the "center distance" is "len(edge) // 2 + 1"... in
    # the letters square above is 3.
    # We don't need the whole ring, just half of it:
    #     - first semi-ring:
    #            a b c d e
    #            f
    #            k
    #            p
    #            u
    #     - second semi-ring:
    #            g h i j
    #            l
    #            q
    #            v
    #     - third semi-ring
    #            m n o
    #            r
    #            w
    #  ...but center distance was 3, so in the third semi ring we get the pivot: *the center is m*

    center_distance = get_center_distance(data)
    print("======== center distance", center_distance)

    # pick one corner
    for light, connections in data.items():
        if len(connections) == 2:
            corner = light
            break
    else:
        raise ValueError("bad corner")

    # peel off N times, to reach the center
    for layer in range(center_distance - 1):
        print(f"======== peeling {layer=} {corner=}")
        # find edges
        edge1, edge2 = get_edges(data, corner)
        print("===== edge 1", edge1)
        print("===== edge 2", edge2)

        # next corner: intersection between connections of first light from both edges are last
        # and next corners
        incommon = data[edge1[0]] & data[edge2[0]]
        assert len(incommon) == 2
        incommon.remove(corner)

        # actually peel off the apple
        to_remove = {corner, *edge1, *edge2}
        print("====== torem", to_remove)
        for light in to_remove:
            del data[light]
        for connections in data.values():
            connections.difference_update(to_remove)
        print("======= peeled", data)

        # next corner is the one remaining in common
        (corner,) = incommon

    # got to the center!!
    return corner
