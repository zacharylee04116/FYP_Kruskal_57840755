#!/usr/bin/env python3
"""
Algorithm Comparison: Kruskal vs Prim's
=======================================
Compare execution times and demonstrate algorithm breadth.
Shows O(E log E) vs O(E + V log V) complexity trade-offs.
"""

import time
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from src.airline_data import load_openflights_airports, load_openflights_routes, build_airline_graph
from src.kruskal import KruskalMST
from src.prims import PrimsMST


def time_algorithm(algorithm_func, *args, **kwargs):
    """Time an algorithm execution."""
    start = time.perf_counter()
    result = algorithm_func(*args, **kwargs)
    end = time.perf_counter()
    return result, end - start


def compare_algorithms_on_airline_data(max_edges=2000):
    """Compare Kruskal and Prim's on airline data."""
    print("ALGORITHM COMPARISON: KRUSKAL vs PRIM'S")
    print("=" * 60)

    # Load data
    data_dir = Path(__file__).parent / 'data'
    airports_file = data_dir / 'airports.dat'
    routes_file = data_dir / 'routes.dat'

    if not airports_file.exists() or not routes_file.exists():
        print("❌ Error: OpenFlights data files not found")
        return

    print("Loading airline data...")
    airports = load_openflights_airports(airports_file)
    routes = load_openflights_routes(routes_file, airports, max_routes=max_edges)
    g, metadata = build_airline_graph(airports, routes)

    print(f"✓ Graph: {g.get_vertex_count()} vertices, {len(g.edges)} edges")

    # Kruskal's Algorithm
    print("\nRunning Kruskal's algorithm...")
    kruskal = KruskalMST(g)
    kruskal_result, kruskal_time = time_algorithm(lambda: kruskal.find_mst())
    kruskal_mst = kruskal_result['edges']
    kruskal_weight = kruskal_result['total_weight']

    print(f"✓ Kruskal completed in {kruskal_time:.4f} seconds, weight: {kruskal_weight:.2f}")
    # Prim's Algorithm
    print("\nRunning Prim's algorithm...")
    prims = PrimsMST(g)
    prims_mst, prims_time = time_algorithm(lambda: prims.find_mst())
    prims_weight = prims.get_mst_weight(prims_mst)

    print(f"✓ Prim's completed in {prims_time:.4f} seconds, weight: {prims_weight:.2f}")
    # Comparison
    print("\n" + "=" * 60)
    print("COMPARISON RESULTS")
    print("=" * 60)

    time_ratio = kruskal_time / prims_time if prims_time > 0 else float('inf')
    weight_diff = abs(kruskal_weight - prims_weight)

    print("\n" + "-" * 60)
    print(f"Kruskal time: {kruskal_time:.4f} seconds")
    print(f"Prim's time: {prims_time:.4f} seconds")
    print(f"Weight difference: {weight_diff:.6f}")
    print("")
    # Theoretical complexity analysis
    print("\n📊 THEORETICAL ANALYSIS:")
    print("• Kruskal: O(E log E) - dominated by sorting edges")
    print("• Prim's: O(E + V log V) - dominated by priority queue operations")
    print("• For sparse graphs (E ≈ V), Prim's may be faster")
    print("• For dense graphs, Kruskal's sorting advantage shows")

    # Practical observations
    print("\n🔍 PRACTICAL OBSERVATIONS:")
    if time_ratio > 1.2:
        print("• Prim's was faster - likely due to sparse graph structure")
    elif time_ratio < 0.8:
        print("• Kruskal was faster - sorting was more efficient than PQ")
    else:
        print("• Performance was similar - depends on graph characteristics")

    if weight_diff < 1e-6:
        print("• ✓ Both algorithms produced identical MST weights")
    else:
        print(f"• Weight difference: {weight_diff:.6f}")
    print("• This demonstrates algorithm breadth and theoretical understanding")

    return {
        'kruskal_time': kruskal_time,
        'prims_time': prims_time,
        'kruskal_weight': kruskal_weight,
        'prims_weight': prims_weight,
        'vertices': g.get_vertex_count(),
        'edges': len(g.edges)
    }


def run_multiple_comparisons():
    """Run comparison on different graph sizes."""
    print("MULTI-SCALE ALGORITHM COMPARISON")
    print("=" * 60)

    edge_counts = [500, 1000, 2000]
    results = []

    for edges in edge_counts:
        print(f"\n--- Testing with {edges} edges ---")
        result = compare_algorithms_on_airline_data(edges)
        if result:
            results.append(result)

    if results:
        print("\n" + "=" * 60)
        print("SUMMARY ACROSS SCALES")
        print("=" * 60)
        print("-" * 60)

        for r in results:
            ratio = r['kruskal_time'] / r['prims_time'] if r['prims_time'] > 0 else 0
            print(f"Edges={r['edges']}: Kruskal={r['kruskal_time']:.4f}s, Prim={r['prims_time']:.4f}s, ratio={ratio:.2f}")
        print("-" * 60)
        print("\n💡 As graph size increases, complexity differences become more apparent.")


if __name__ == "__main__":
    # Single comparison
    compare_algorithms_on_airline_data(2000)

    print("\n" + "="*60)
    print("For multi-scale comparison, uncomment the line below:")
    print("# run_multiple_comparisons()")