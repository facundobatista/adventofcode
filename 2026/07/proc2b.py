import re

from sympy import Symbol, parse_expr, solve


test_lines = """
A is at 10606,13707
B is +17,-161 from A
C is -91,+60 from D
E is at 10379,13888
G is +0,-0 from H
SHOVEL is between F and C
F is at 9960,13817
D is between E and B
"""
expected_test_result = "10185,13797"
_extra_data_test = "SHOVEL"
_extra_data_real = "X"
extra_data = None


RE_POSITION = r"([A-Z]+) is at (\d+),(\d+)"
RE_DELTA = r"([A-Z]+) is ([+-])(\d+),([+-])(\d+) from ([A-Z]+)"
RE_BETWEEN = r"([A-Z]+) is between ([A-Z]+) and ([A-Z]+)"


parsers = [
    (RE_POSITION, "position"),
    (RE_DELTA, "delta"),
    (RE_BETWEEN, "between"),
]


def _parse_lines(lines):
    world = []
    for line in lines:
        for regex, action in parsers:
            if m := re.match(regex, line):
                node_id, *rest = m.groups()
                world.append((node_id, action, tuple(rest)))
                break
    return world


def _get_statement_nodes(node, action, rest):
    """Return all the nodes in the statement."""
    if action == "position":
        # no other nodes
        return {node}

    if action == "between":
        id1, id2 = rest
        return {node, id1, id2}

    if action == "delta":
        relative = rest[-1]
        return {node, relative}

    raise RuntimeError("bad statement")


def _build_equation(node, action, rest):
    """Return all the nodes in the statement."""
    print("======== build", (node, action, rest))
    if action == "position":
        # n = (x,y)
        x, y = rest
        explicit_plus = "+" if int(y) >= 0 else ""
        coord = f"{x}{explicit_plus}{y}j"
        equation = f"{node} - ({coord})"

    elif action == "between":
        # n = (id1 + id2) / 2
        id1, id2 = rest
        equation = f"(2 * {node}) - {id1} - {id2}"

    elif action == "delta":
        # n = relative + (dx,dy)
        sx, vx, sy, vy, relative = rest
        coord = "".join((sx, vx, sy, vy)) + "j"
        equation = f"{node} - {relative} - ({coord})"

    else:
        raise RuntimeError("bad statement")
    print("========== built", repr(equation))
    return equation


def run(lines):
    world = _parse_lines(lines)
    print("======== len full world:", len(world))

    # create a graph starting from where we search to collect the useful sub-world
    useful = set()
    walked = set()
    remaining = [extra_data]
    while remaining:
        searching = remaining.pop()
        if searching in walked:
            # done before
            continue
        walked.add(searching)
        print("\n====== useful? searching", searching)

        new_nodes = set()
        for item in world:
            nodes = _get_statement_nodes(*item)
            if searching in nodes:
                useful.add(item)
                print("====== found!", item, len(useful))
                new_nodes.update(nodes - walked)
                print("====== new nodes", new_nodes)

        remaining.extend(new_nodes)
        print("======= len remaining", len(remaining))

    print("====== len full useful", len(useful))
    # for x in useful:
    #     print(x)
    print("==== nodes", walked)
    symbols = [Symbol(n, complex=True) for n in walked]
    namespace = {s.name: s for s in symbols}
    equations = [_build_equation(*item) for item in useful]
    parsed = [parse_expr(eq, local_dict=namespace) for eq in equations]
    results = solve(parsed, symbols)
    print("========= all R", results)

    # get result
    key_symbol = namespace[extra_data]
    coords_c = complex(results[key_symbol])
    x, y = coords_c.real, coords_c.imag
    assert x.is_integer()
    x = int(x)
    assert y.is_integer()
    y = int(y)
    return f"{x},{y}"
