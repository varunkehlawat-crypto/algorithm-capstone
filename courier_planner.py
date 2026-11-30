import heapq
import random
import time
from dataclasses import dataclass

class Parcel:
    pid: int          
    weight: int       
    value: int          
    deadline: int     
    dest: int         

    def __repr__(self):
        return (f"P{self.pid}(w={self.weight}, v={self.value}, "
                f"dl={self.deadline}h, dest={self.dest})")


def generate_parcels(n, num_nodes, seed=42):
    rng = random.Random(seed)
    return [Parcel(pid=i + 1,
                   weight=rng.randint(1, 15),
                   value=rng.randint(10, 100),
                   deadline=rng.randint(1, 24),
                   dest=rng.randint(1, num_nodes - 1))
            for i in range(n)]


def generate_graph(num_nodes, seed=7):
    rng = random.Random(seed)
    graph = {i: [] for i in range(num_nodes)}
    nodes = list(range(num_nodes))
    rng.shuffle(nodes)

    def add_edge(u, v, w):
        graph[u].append((v, w))
        graph[v].append((u, w))

    for i in range(1, num_nodes):                      
        add_edge(nodes[i - 1], nodes[i], rng.randint(2, 20))
    for _ in range(num_nodes * 2):                     
        u, v = rng.sample(range(num_nodes), 2)
        add_edge(u, v, rng.randint(2, 25))
    return graph


def merge_sort(items, key):
    """Stable merge sort, O(n log n). `key` extracts the sort value."""
    if len(items) <= 1:
        return items
    mid = len(items) // 2
    left = merge_sort(items[:mid], key)
    right = merge_sort(items[mid:], key)

    merged, i, j = [], 0, 0
    while i < len(left) and j < len(right):
        if key(left[i]) <= key(right[j]):
            merged.append(left[i]); i += 1
        else:
            merged.append(right[j]); j += 1
    merged.extend(left[i:])
    merged.extend(right[j:])
    return merged


def prioritize(parcels):
    return merge_sort(parcels, key=lambda p: (p.deadline, -p.value))


def knapsack(parcels, capacity):
    n = len(parcels)
    dp = [[0] * (capacity + 1) for _ in range(n + 1)]

    for i in range(1, n + 1):
        p = parcels[i - 1]
        for w in range(capacity + 1):
            dp[i][w] = dp[i - 1][w]                           
            if p.weight <= w:                                
                dp[i][w] = max(dp[i][w], dp[i - 1][w - p.weight] + p.value)

    selected, w = [], capacity
    for i in range(n, 0, -1):
        if dp[i][w] != dp[i - 1][w]:
            selected.append(parcels[i - 1])
            w -= parcels[i - 1].weight
    selected.reverse()
    return dp[n][capacity], selected, dp


def dijkstra(graph, source):
    dist = {node: float("inf") for node in graph}
    prev = {node: None for node in graph}
    dist[source] = 0
    heap = [(0, source)]

    while heap:
        d, u = heapq.heappop(heap)
        if d > dist[u]:
            continue                                         
        for v, w in graph[u]:
            nd = d + w
            if nd < dist[v]:
                dist[v] = nd
                prev[v] = u
                heapq.heappush(heap, (nd, v))
    return dist, prev


def build_path(prev, target):
    path = []
    while target is not None:
        path.append(target)
        target = prev[target]
    return path[::-1]


def shortest_path_matrix(graph, stops):
    dist, prevs = {}, {}
    for s in stops:
        dist[s], prevs[s] = dijkstra(graph, s)
    return dist, prevs


def nearest_neighbor_tsp(dist, depot, stops):
    unvisited = set(stops) - {depot}
    route, current, total = [depot], depot, 0
    while unvisited:
        nxt = min(unvisited, key=lambda s: dist[current][s])
        total += dist[current][nxt]
        route.append(nxt)
        unvisited.remove(nxt)
        current = nxt
    total += dist[current][depot]
    route.append(depot)
    return route, total



def plan_delivery(parcels, graph, capacity, depot=0, verbose=True):
    sorted_parcels = prioritize(parcels)
    best_value, chosen, dp = knapsack(sorted_parcels, capacity)

    stops = sorted({p.dest for p in chosen} | {depot})
    dist, prevs = shortest_path_matrix(graph, stops)
    route, total = nearest_neighbor_tsp(dist, depot, stops)

    full_path = [depot]
    for a, b in zip(route, route[1:]):
        full_path.extend(build_path(prevs[a], b)[1:])

    if verbose:
        print(f"Parcels sorted by deadline (first 5): {sorted_parcels[:5]}")
        print(f"Knapsack capacity: {capacity} kg | best value: {best_value}")
        print(f"Selected {len(chosen)} parcels, total weight "
              f"{sum(p.weight for p in chosen)} kg:")
        for p in chosen:
            print("   ", p)
        print(f"Delivery stops: {stops}")
        print(f"Route (stops only): {route}")
        print(f"Full road path:     {full_path}")
        print(f"Total route length: {total} km")
    return chosen, best_value, route, total, dp


def timed(fn, *args):
    t0 = time.perf_counter()
    result = fn(*args)
    return result, time.perf_counter() - t0


def benchmark(sizes, capacity=100):
    results = {"sort": [], "knapsack": [], "dijkstra": [], "tsp": []}
    print(f"\n{'n':>6} | {'sort(s)':>9} | {'knapsack(s)':>11} | "
          f"{'dijkstra(s)':>11} | {'tsp(s)':>9}")
    print("-" * 58)

    for n in sizes:
        num_nodes = max(n, 10)
        graph = generate_graph(num_nodes)
        parcels = generate_parcels(n, num_nodes)

        sorted_p, t_sort = timed(prioritize, parcels)
        (_, chosen, _), t_knap = timed(knapsack, sorted_p, capacity)

        stops = sorted({p.dest for p in chosen} | {0})
        (dist, _), t_dij = timed(shortest_path_matrix, graph, stops)
        _, t_tsp = timed(nearest_neighbor_tsp, dist, 0, stops)

        for k, t in zip(results, (t_sort, t_knap, t_dij, t_tsp)):
            results[k].append(t)
        print(f"{n:>6} | {t_sort:>9.6f} | {t_knap:>11.6f} | "
              f"{t_dij:>11.6f} | {t_tsp:>9.6f}")
    return results


def plot_runtimes(sizes, results, filename="runtime_chart.png"):
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        print("matplotlib not installed; skipping chart (pip install matplotlib)")
        return
    labels = {"sort": "Merge sort", "knapsack": "Knapsack DP",
              "dijkstra": "Dijkstra (all stops)", "tsp": "Nearest-neighbor TSP"}
    plt.figure(figsize=(8, 5))
    for key, times in results.items():
        plt.plot(sizes, times, marker="o", label=labels[key])
    plt.xlabel("Number of parcels (n)")
    plt.ylabel("Runtime (seconds)")
    plt.title("Courier Planner: Runtime vs Input Size")
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(filename, dpi=150)
    print(f"\nRuntime chart saved to {filename}")


def correctness_tests():
    ps = [Parcel(1, 5, 50, 10, 1), Parcel(2, 5, 60, 3, 2), Parcel(3, 5, 40, 3, 3)]
    assert [p.pid for p in prioritize(ps)] == [2, 3, 1]

    items = [Parcel(1, 10, 60, 1, 1), Parcel(2, 20, 100, 1, 1),
             Parcel(3, 30, 120, 1, 1)]
    best, chosen, _ = knapsack(items, 50)
    assert best == 220 and {p.pid for p in chosen} == {2, 3}

    g = {0: [(1, 4), (2, 1)], 1: [(0, 4), (2, 2)], 2: [(0, 1), (1, 2)]}
    d, prev = dijkstra(g, 0)
    assert d[1] == 3 and build_path(prev, 1) == [0, 2, 1]

    dist = {0: {0: 0, 1: 3, 2: 1}, 1: {0: 3, 1: 0, 2: 2}, 2: {0: 1, 1: 2, 2: 0}}
    route, total = nearest_neighbor_tsp(dist, 0, [0, 1, 2])
    assert route == [0, 2, 1, 0] and total == 6
    print("All correctness tests passed.")


def main():
    print("=" * 60)
    print("CORRECTNESS TESTS")
    print("=" * 60)
    correctness_tests()

    print("\n" + "=" * 60)
    print("DEMO: 12 parcels, 10 locations, vehicle capacity 40 kg")
    print("=" * 60)
    graph = generate_graph(10)
    parcels = generate_parcels(12, 10)
    print("All parcels:")
    for p in parcels:
        print("   ", p)
    print()
    chosen, best, route, total, dp = plan_delivery(parcels, graph, capacity=40)

    print("\nDP table (first 6 rows, capacities 0..40 step 5):")
    print("      cap: " + " ".join(f"{w:>4}" for w in range(0, 41, 5)))
    for i in range(min(6, len(dp))):
        print(f"parcels={i:>2}: " + " ".join(f"{dp[i][w]:>4}" for w in range(0, 41, 5)))

    print("\n" + "=" * 60)
    print("PERFORMANCE TESTING")
    print("=" * 60)
    sizes = [10, 50, 100, 200, 500, 1000]
    results = benchmark(sizes)
    plot_runtimes(sizes, results)

    print("\nOBSERVATIONS")
    print("- Merge sort grows as O(n log n): very fast even for large n.")
    print("- Knapsack DP is O(n*W): grows linearly with n for fixed W, and dominates for small n.")
    print("- Dijkstra runs once per stop: O(k * (V+E) log V). Both k and the graph grow with n,")
    print("  so it becomes the slowest step at large n (see the chart).")
    print("- Nearest-neighbor TSP is O(k^2) but k is small after knapsack filtering.")
    print("- Improvements: 1D DP array to cut knapsack memory to O(W); run Dijkstra only")
    print("  once per stop and cache results; use 2-opt to improve the greedy TSP route.")


if __name__ == "__main__":
    main()