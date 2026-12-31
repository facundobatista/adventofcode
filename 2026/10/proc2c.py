import copy
import itertools
import math
from collections import defaultdict

from safe_map import SafeMap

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


def _get_dead_end_extension(sm, coords):
    """Walk from a dead end until the path diverges."""
    sm = copy.deepcopy(sm)
    extensions = []
    while True:
        # print("======= dext coords", coords)

        next_coords = []
        for coord in coords:
            # occupy the current position so path walking is simpler
            sm[coord] = CRYSTAL

            # validate we have only one path forward in the 4 corners, and annotate the exit coord
            maybes = [coord + delta for delta in sm.RECT_DELTAS]
            values = [sm[maybe] for maybe in maybes]
            # print("======= dext values", values)
            if values.count(CRYSTAL) < 3:
                # this coordinates present a divergence, bail out
                return extensions

            for value, coord in zip(values, maybes):
                if value != CRYSTAL:
                    next_coords.append(coord)
                    break
            else:
                raise RuntimeError("4 crystals")

        extensions.append(tuple(coords))
        coords = next_coords


def _get_poisoned(sm):
    """Finds the combination of poisoned places.

    That is, the combination of coordinates that takes to dead ends. When exploring, if we get
    into any of this combinations, we should go back, as it only will take (the N robots moving
    together) to a dead end.

    As part of the process checks that every robot is isolated from the other one.

    By visual inspection, this should happen as every robot has a complete wall/column of
    crystals at their left.
    """
    robots_coords = []
    for coord, value in sm.walk():
        if value == ROBOT:
            robots_coords.append(coord)

    walls = []
    for coord in robots_coords:
        wall_x = coord.x - 1
        for y in range(sm.max_y):
            assert sm[(wall_x, y)] == CRYSTAL
        walls.append(wall_x)
    walls.append(sm.max_x)
    print(walls)

    # find the dead ends, and group them by sectors (each sector belongs to a robot)
    dead_ends = defaultdict(list)
    for coord, value in sm.walk():
        if value != PATH:
            continue
        maybes = [coord + delta for delta in sm.RECT_DELTAS]
        print("======== de maybes", maybes)
        values = [sm[maybe] for maybe in maybes]
        print("======== de vals", values)

        if values.count(CRYSTAL) >= 3:
            print("============== FOUND", coord, values)
            for idx in range(len(robots_coords)):
                if walls[idx] < coord.x < walls[idx + 1]:
                    dead_ends[idx].append(coord)

    print("==== dead ends", dead_ends)
    dead_ends = [dead_ends[idx] for idx in range(len(robots_coords))]
    print("==== dead ends", dead_ends)

    poisoned = set()
    for de_combination in itertools.product(*dead_ends):
        print("========= de comb", de_combination)
        extensions = _get_dead_end_extension(sm, de_combination)
        print("========= extensions", extensions)
        poisoned.update(extensions)
    return poisoned


def _get_graph_nodes(sm, robots_coords, shelters_coords, poisoned):
    nodes = {}
    all_shelters = [SHELTER] * len(robots_coords)
    pp = PeriodicPrinter(1000)

    coords_queue = [robots_coords]
    while coords_queue:
        all_coords = coords_queue.pop()
        if all_coords in poisoned:
            # print("================= found poisoned!!!")
            continue

        vals = [sm[c] for c in all_coords]
        pp("===== explore", all_coords, vals, len(nodes))
        if vals == all_shelters:
            # print("============== shelter!!!")
            nodes[all_coords] = [shelters_coords]
            continue

        possibles = []
        for delta in sm.RECT_DELTAS:
            all_maybes = tuple(coord + delta for coord in all_coords)
            # print("======== poss delta", delta, all_maybes)
            all_values = [sm[maybe] for maybe in all_maybes]
            # print("======== poss vals", all_values)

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

            if new_coords == all_coords:
                # can't really move
                # print("============== all crystals")
                continue

            # print("======= effective new coords", new_coords)
            possibles.append(new_coords)

        nodes[tuple(all_coords)] = possibles
        # print("=========== possibles", len(possibles))
        for new_coords in possibles:
            if new_coords in nodes:
                # print("=============== nop! walked")
                continue
            coords_queue.append(new_coords)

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
        poisoned = _get_poisoned(sm)  # implies validating isolation
        nodes = _get_graph_nodes(sm, robots_coords, shelters_coords, poisoned)
        print("============= found nodes", len(nodes))

        # get the shortest path in those nodes from the start (robot coords) to
        # the end (shelters)
        shortest_path = get_shortest_path(nodes, robots_coords, shelters_coords)
        print("======== shortesT!!", shortest_path)
        minpaths.append(shortest_path)

    return math.prod(minpaths)
