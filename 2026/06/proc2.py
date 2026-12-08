import math

from sympy import factorint

from safe_map import SafeMap

test_lines = """
7-8
6-9,8
1-4,6
5-7,6,2
9-2,4
3-1
8-3
"""
expected_test_result = "12,22"

# to be selected by runner
_extra_data_test = {
    "coord_light_1": (11, 20),
    "coord_light_2": (10, 22),
    "coord_light_3": (12, 20),
    "light_to_find": 7,
}
_extra_data_real = {
    "coord_light_1": (47, 30),
    "coord_light_2": (29, 59),
    "coord_light_3": (56, 35),
    "light_to_find": 2026,
}
extra_data = None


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


def ensure_square(data):
    lights_quantity = len(data.keys())
    print("====== quant", lights_quantity)
    primes = factorint(lights_quantity)
    assert len(primes) == 1
    ((k, v),) = primes.items()
    assert v == 2  # square
    return k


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

    # understand that it's a square, because we traverse it diagonally
    edge_size = ensure_square(data)
    sm = SafeMap(size=(edge_size, edge_size), empty=0)

    # to reason with:
    #
    #      a b c d
    #      f g h i
    #      k l m n
    #      p q r s

    # Algorithm: we'll go concentrically in, layer by layer of half rings, until we only have
    # one corner left
    #     - first semi-ring:
    #            a b c d
    #            f
    #            k
    #            p
    #     - second semi-ring:
    #            g h i
    #            l
    #            q
    #     - third semi-ring
    #            m n
    #            r
    #     - fourth, finished
    #            s

    # pick one corner
    for light, connections in data.items():
        if len(connections) == 2:
            corner = light
            break
    else:
        raise ValueError("bad corner")
    sm[(0, 0)] = corner

    # we keep the relationships of second item of each collected edge, so we don't mix horizontal
    # and vertical edges
    edge_horizontal_item_connections = None

    # peel off N times, to consume it
    for diagidx in range(edge_size - 1):
        print(f"======== peeling layer={diagidx} {corner=}")
        # find edges
        edge1, edge2 = get_edges(data, corner)
        print("===== edge 1", edge1)
        print("===== edge 2", edge2)

        # accomodate the edges in the safe map; first layer have no constraints in
        # which edge is which
        if diagidx == 0:
            to_place_h = edge1
            to_place_v = edge2
        else:
            # find if edge 1 is horizontal
            if edge1[0] in edge_horizontal_item_connections:
                # yes!
                to_place_h = edge1
                to_place_v = edge2
            else:
                # the other way around, let's just confirm
                assert edge2[0] in edge_horizontal_item_connections
                to_place_h = edge2
                to_place_v = edge1
        for x, light in zip(range(diagidx + 1, edge_size), to_place_h, strict=True):
            sm[(x, diagidx)] = light
        for y, light in zip(range(diagidx + 1, edge_size), to_place_v, strict=True):
            sm[(diagidx, y)] = light

        # next corner: intersection between connections of first light from both edges are last
        # and next corners
        incommon = data[edge1[0]] & data[edge2[0]]
        assert len(incommon) == 2
        incommon.remove(corner)

        # store the connections to not mix edges (if size == 1 it means we're done anyway)
        if len(to_place_h) > 1:
            edge_horizontal_item_connections = data[to_place_h[1]]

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
        sm[(diagidx + 1, diagidx + 1)] = corner
        sm.show(separator=" ", formatter="4d")

    # validate formed grid! check with original data all the connections
    data = _parse_lines(lines)
    sm.out_of_map = lambda: None
    for x, y, val in sm.walk():
        print("====== validating", (x, y, val))
        grid_conns = set()
        for dx, dy in SafeMap.RECT_DELTAS:
            conn = sm[(x + dx, y + dy)]
            if conn is not None:
                grid_conns.add(conn)
        assert data[val] == grid_conns, (val, data[val], grid_conns)

    # we have coordinates of where ligths 1, 2 and 3 should be; to put them in place we may need
    # to rotate/flip the grid, translate it, or scale it

    # to find which rotation/flipping is the one that we need, we consider a triangle between the
    # three lights, when vector matches, the grid is correct
    should_cl1x, should_cl1y = extra_data["coord_light_1"]
    should_cl2x, should_cl2y = extra_data["coord_light_2"]
    should_cl3x, should_cl3y = extra_data["coord_light_3"]
    should_vectors = (
        math.atan2(should_cl1x - should_cl2x, should_cl1y - should_cl2y),
        math.atan2(should_cl1x - should_cl3x, should_cl1y - should_cl3y),
        math.atan2(should_cl2x - should_cl3x, should_cl2y - should_cl3y),
    )
    print("======== should vecs", should_vectors)

    # search "the triangle" on all possible configurations
    configuration_modifiers = [
        [],  # current
        ["rotate_clockwise"],
        ["rotate_clockwise"],
        ["rotate_clockwise"],
        ["rotate_clockwise", "flip_vertically"],
        ["rotate_clockwise"],
        ["rotate_clockwise"],
        ["rotate_clockwise"],
    ]
    for modifiers in configuration_modifiers:
        for modif in modifiers:
            getattr(sm, modif)()
        print("==== modified after", modifiers)
        sm.show(separator=" ", formatter="4d")

        cl1x, cl1y = sm.find(1)
        cl2x, cl2y = sm.find(2)
        cl3x, cl3y = sm.find(3)
        this_vectors = (
            math.atan2(cl1x - cl2x, cl1y - cl2y),
            math.atan2(cl1x - cl3x, cl1y - cl3y),
            math.atan2(cl2x - cl3x, cl2y - cl3y),
        )
        if this_vectors == should_vectors:
            # found it!
            break
    else:
        raise ValueError("bad matrix")

    # confirm we don't need to scale checking the length of one segment of that triangle
    current_cl1x, current_cl1y = sm.find(1)
    current_cl2x, current_cl2y = sm.find(2)
    should_distance_1_to_2 = (should_cl2x - should_cl1x, should_cl2y - should_cl1y)
    current_distance_1_to_2 = (current_cl2x - current_cl1x, current_cl2y - current_cl1y)
    assert should_distance_1_to_2 == current_distance_1_to_2

    # no need to translate the whole matrix, we just do that to the coords to find
    found_x, found_y = sm.find(extra_data["light_to_find"])
    delta_x = should_cl1x - current_cl1x
    delta_y = should_cl1y - current_cl1y
    result = f"{found_x + delta_x},{found_y + delta_y}"

    return result
