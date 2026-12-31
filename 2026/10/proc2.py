import itertools
import math
import sys

from safe_map import SafeMap

sys.setrecursionlimit(1000000)

test_lines = """
###################
#@#...#@....#@....#
#.#.#.#.###.#.#####
#...#.#.#.#.#.#...#
#.#####.#.#.#.#.#.#
#....S#...#S#...#S#
###################

#########################
#@..#.#@....#@..#.#@....#
#.###.#.#####.#.#.#####.#
#.....#.#...#.#.#.#.#...#
#####.#.#.###.###.#.#.###
#....S#....S#....S#....S#
#########################

#########################
#@..#...#@....#.#@......#
#.#.#.#.#.#####.#.#.#####
#.#...#.#.#.....#.#.....#
#.#######.#.###.#.#####.#
#...#...#.#...#.#.#...#.#
#.#.#.###.###.#.#.###.#.#
#.#....S#.....#S#...#..S#
#########################
"""
expected_test_result = 21 * 16 * 34

PATH = "."
CRYSTAL = "#"
ROBOT = "@"
SHELTER = "S"


def _parse_lines(lines):
    smaps = []
    region = []
    for line in lines:
        if line:
            region.append(line)
        else:
            sm = SafeMap(region)
            smaps.append(sm)
            region = []

    sm = SafeMap(region)
    smaps.append(sm)
    return smaps


def _validate_isolation(sm):
    """Check that every robot is isolated from the other one.

    By visual inspection, this should happen as every robot has a complete wall/column of
    crystals at their left.
    """
    robots_coords = []
    for coord, value in sm.walk():
        if value == ROBOT:
            robots_coords.append(coord)

    for coord in robots_coords:
        wall_x = coord.x - 1
        for y in range(sm.max_y):
            assert sm[(wall_x, y)] == CRYSTAL


def _get_graph_nodes(sm, robots_coords, shelters_coords):
    nodes = {}
    all_shelters = [SHELTER] * len(robots_coords)
    all_crystals = [CRYSTAL] * len(robots_coords)
    pp = PeriodicPrinter(1000)

    def _explore(all_coords, lenpath):
        vals = [sm[c] for c in all_coords]
        pp("===== explore", lenpath, all_coords, vals, len(nodes))
        if vals == all_shelters:
            print("============== shelter!!!")
            nodes[all_coords] = [shelters_coords]
            return

        possibles = []
        for delta in sm.RECT_DELTAS:
            all_maybes = tuple(coord + delta for coord in all_coords)
            # print("======== poss delta", lenpath, delta, all_maybes)
            all_values = [sm[maybe] for maybe in all_maybes]
            # print("======== poss vals", all_values)

            if all_values == all_crystals:
                # can't really move
                # print("============== all crystals")
                continue

            # at least one can move, recalculate effective moves and go deeper
            new_coords = []
            for value, prev_coord, maybe_coord in zip(all_values, all_coords, all_maybes):
                # print("======= effective?", value, prev_coord, maybe_coord)
                if value == CRYSTAL:
                    # can't really move, stay put
                    new_coords.append(prev_coord)
                else:
                    new_coords.append(maybe_coord)
            new_coords = tuple(new_coords)
            # print("======= effective new coords", new_coords)
            possibles.append(new_coords)

        nodes[tuple(all_coords)] = possibles
        # print("=========== possibles", len(possibles))
        for new_coords in possibles:
            if new_coords in nodes:
                # print("=============== nop! walked")
                continue
            _explore(new_coords, lenpath + 1)

    _explore(robots_coords, 0)
    return nodes


class PeriodicPrinter:
    def __init__(self, period):
        self._period = period
        self._counter = self._period

    def __call__(self, *args, **kwargs):
        self._counter -= 1
        if self._counter == 0:
            self._counter = self._period
            print(*args, **kwargs)


def get_shortest_path(graph_nodes, start_node, end_node):
    """Pseudo Dijkstra."""
    # get all nodes, and set them in "dist" and "prev" structures
    dist = {}
    prev = {}
    valued_nodes = set()
    infinity_nodes = set()
    for k, vals in graph_nodes.items():
        for node in itertools.chain([k], vals):
            if node == start_node:
                dist[node] = 0
                valued_nodes.add(node)
            else:
                dist[node] = math.inf
                infinity_nodes.add(node)

            prev[node] = None

    pp = PeriodicPrinter(1000)
    while valued_nodes and infinity_nodes:
        pp("======= checking", len(valued_nodes), len(infinity_nodes))
        node = min(valued_nodes, key=lambda node: dist[node])
        if node == end_node:
            break
        valued_nodes.remove(node)

        for next_node in graph_nodes.get(node, []):
            # print("========= next", next_node)
            alt = dist[node] + 1  # 1 is distance between nodes, which in this exercise is always 1
            if alt < dist[next_node]:
                dist[next_node] = alt
                prev[next_node] = node

                # now the node has a non-infinity value, move it to the useful pool
                valued_nodes.add(next_node)
                infinity_nodes.discard(next_node)

    return dist[end_node]


def run(lines):
    smaps = _parse_lines(lines)
    for sm in smaps:
        _validate_isolation(sm)

    minpaths = []
    for sm in smaps:
        print(sm)

        robots_coords = []
        shelters_coords = []
        for coord, value in sm.walk():
            if value == ROBOT:
                robots_coords.append(coord)
            if value == SHELTER:
                shelters_coords.append(coord)
        robots_coords = tuple(robots_coords)
        shelters_coords = tuple(shelters_coords)

        print("\n========== ROBOT", robots_coords)
        nodes = _get_graph_nodes(sm, robots_coords, shelters_coords)
        print("============= found nodes", len(nodes))

        # get the shortest path in those nodes from the start (robot coords) to
        # the end (shelters)
        shortest_path = get_shortest_path(nodes, robots_coords, shelters_coords)
        print("======== shortesT!!", shortest_path)
        minpaths.append(shortest_path)

    return math.prod(minpaths)
