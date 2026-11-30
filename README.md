# Intelligent Courier Planning System

A Python prototype that takes a list of parcels and delivery points, then produces an **ordered delivery route** and an **optimized packing plan** for a single delivery trip.

It combines four classic algorithms in one pipeline: **sorting, dynamic programming, graph shortest paths, and an approximation heuristic for TSP.**

> Capstone Assignment: individual submission
> Author: *Your Name* | Roll No: *Your Roll No* | Course: *Course Name*

---

## Table of Contents
1. [Problem Statement](#problem-statement)
2. [System Design](#system-design)
3. [Algorithms Used](#algorithms-used)
4. [Project Structure](#project-structure)
5. [How to Run](#how-to-run)
6. [Sample Output](#sample-output)
7. [Performance Analysis](#performance-analysis)
8. [Testing](#testing)
9. [Limitations and Future Work](#limitations-and-future-work)

---

## Problem Statement

A courier van starts at a depot with a limited weight capacity. Many parcels are waiting, each with a weight, a priority value, a deadline and a destination. The system must:

1. Decide **which parcels to load** (capacity is limited, so not all can go).
2. Decide **in what order to visit** the delivery points so the total distance is small.

## System Design

### Data model
| Entity | Attributes |
|--------|-----------|
| **Parcel** | ID, weight (kg), value/priority score, deadline (hours), destination node |
| **Graph**  | Undirected weighted graph (adjacency list). Nodes are locations, edge weights are distances in km. Node `0` is the depot. |

### Pipeline

```
Parcels ──► Merge Sort ──► 0/1 Knapsack DP ──► Selected parcels
(deadline)   (by urgency)   (capacity limit)          │
                                                      ▼
                                          Delivery stops (set of nodes)
                                                      │
                                                      ▼
Final route ◄── Nearest-Neighbor TSP ◄── Dijkstra (shortest paths between stops)
```

1. **Sort** parcels by urgency (earliest deadline first, ties broken by higher value).
2. **Knapsack** selects the subset with maximum total value within the weight capacity.
3. **Dijkstra** computes shortest distances from each stop to every other stop.
4. **Nearest-neighbor TSP** orders the stops into a round trip from and back to the depot.
5. The route is expanded into the **actual road path** using Dijkstra's predecessor maps.

## Algorithms Used

| Phase | Algorithm | Purpose | Complexity |
|-------|-----------|---------|-----------|
| 2 | Merge Sort | Prioritize parcels by deadline/value | O(n log n) |
| 2 | 0/1 Knapsack (DP) | Choose best parcels for one trip | O(n · W) time and space |
| 3 | Dijkstra (min-heap) | Shortest paths between delivery points | O((V + E) log V) per source |
| 3 | Nearest-Neighbor TSP | Approximate shortest round-trip route | O(k²) for k stops |

*n = number of parcels, W = vehicle capacity, V/E = graph nodes/edges, k = number of delivery stops.*

**Why these choices**
- Merge sort is stable and has guaranteed O(n log n) behavior.
- Knapsack is a 0/1 problem (a parcel is either loaded or not), so DP gives the exact optimum.
- Dijkstra suits non-negative road distances.
- TSP is NP-hard, so nearest-neighbor gives a fast approximate answer rather than an exact one.

## Project Structure

```
courier-planner/
├── courier_planner.py   # Complete implementation (all phases)
├── runtime_chart.png    # Generated runtime-vs-input-size chart
├── README.md            # This file
└── screenshots/         # Output screenshots for the report
```

## How to Run

**Requirements:** Python 3.8+ and `matplotlib` (used only for the runtime chart).

```bash
# 1. Clone the repository
git clone https://github.com/<your-username>/courier-planner.git
cd courier-planner

# 2. Install the dependency
pip install matplotlib

# 3. Run the full demo
python courier_planner.py
```

The script runs, in order: correctness tests, a 12-parcel demo, performance benchmarks, and saves `runtime_chart.png`.

## Sample Output

```
All correctness tests passed.

Knapsack capacity: 40 kg | best value: 309
Selected 7 parcels, total weight 40 kg
Delivery stops: [0, 1, 2, 4, 5, 6, 7]
Route (stops only): [0, 7, 4, 1, 6, 2, 5, 0]
Full road path:     [0, 7, 4, 1, 9, 6, 8, 2, 5, 7, 0]
Total route length: 68 km
```

*(Add your own screenshots in the `screenshots/` folder.)*

## Performance Analysis

Each step was timed with `time.perf_counter()` on increasing input sizes (capacity = 100 kg):

| n | Sort (s) | Knapsack (s) | Dijkstra (s) | TSP (s) |
|---:|---------:|-------------:|-------------:|--------:|
| 10   | 0.000024 | 0.000201 | 0.000069 | 0.000010 |
| 50   | 0.000081 | 0.000887 | 0.000807 | 0.000029 |
| 100  | 0.000188 | 0.001891 | 0.002797 | 0.000057 |
| 200  | 0.000462 | 0.003600 | 0.007450 | 0.000110 |
| 500  | 0.001048 | 0.009110 | 0.037847 | 0.000348 |
| 1000 | 0.002299 | 0.018412 | 0.109782 | 0.000732 |

![Runtime chart](runtime_chart.png)

*(Timings vary by machine. Replace with your own results.)*

**Observations**
- **Merge sort** is the cheapest step and scales as O(n log n).
- **Knapsack** grows linearly with n for a fixed capacity and dominates at small n.
- **Dijkstra** is run once per stop. Both the number of stops and the graph size grow with n, so it becomes the slowest step at large n.
- **TSP** is negligible because only the selected stops (k) are routed.

**Possible optimizations**
- Use a 1D DP array to reduce knapsack memory from O(n · W) to O(W).
- Cache Dijkstra results and avoid recomputation.
- Improve the greedy route with a **2-opt** local search.

## Testing

`correctness_tests()` verifies each component on small hand-checkable inputs:

| Component | Test |
|-----------|------|
| Merge sort | Parcels are ordered by deadline, then by value |
| Knapsack | Classic example (capacity 50) returns value 220 with the correct items |
| Dijkstra | Finds the shorter indirect path (cost 3) over the direct edge (cost 4) |
| TSP | Triangle graph returns the expected round trip with total 6 |

The larger demo also checks that the selected parcels never exceed the vehicle capacity.

## Limitations and Future Work

- Nearest-neighbor TSP is a heuristic and may not give the shortest possible route.
- The model plans a **single trip with one vehicle**. Multiple trips or vehicles are not handled.
- Parcel weights must be integers for the DP table.
- Deadlines are used for sorting only. They are not enforced as hard constraints during routing.
- Future ideas: time windows, multiple vehicles, 2-opt or Christofides improvements, real map data.

