#!/usr/bin/env python3
"""
Union-Find Path Compression Stress Test
========================================
Demonstrates the efficiency gains from path compression optimization.
Shows O(α(V)) vs O(log V) performance difference.
"""

import time
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from src.airline_data import load_openflights_airports, load_openflights_routes, build_airline_graph
from src.kruskal import KruskalMST


def stress_test_union_find(max_edges=2000):
    """Stress test Union-Find with and without path compression."""
    print("UNION-FIND PATH COMPRESSION STRESS TEST")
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

    results = []

    # Test with path compression enabled
    print("\nTesting with Path Compression ENABLED...")
    kruskal_compressed = KruskalMST(g, use_path_compression=True)
    start_time = time.perf_counter()
    mst_compressed = kruskal_compressed.find_mst()
    time_compressed = time.perf_counter() - start_time

    stats_compressed = kruskal_compressed.get_stats()
    uf_stats_compressed = stats_compressed['union_find_stats']

    print(f"✓ With compression: {time_compressed:.4f} seconds")
    print(f"  Find operations: {uf_stats_compressed['find_operations']}")
    print(f"  Path compressions: {uf_stats_compressed['path_compressions']}")
    print(f"  Compression ratio: {uf_stats_compressed['path_compression_ratio']:.3f}")
    # Test with path compression disabled
    print("\nTesting with Path Compression DISABLED...")
    kruskal_no_compression = KruskalMST(g, use_path_compression=False)
    start_time = time.perf_counter()
    mst_no_compression = kruskal_no_compression.find_mst()
    time_no_compression = time.perf_counter() - start_time

    stats_no_compression = kruskal_no_compression.get_stats()
    uf_stats_no_compression = stats_no_compression['union_find_stats']

    print(f"✓ Without compression: {time_no_compression:.4f} seconds")
    print(f"  Find operations: {uf_stats_no_compression['find_operations']}")
    print(f"  Path compressions: {uf_stats_no_compression['path_compressions']} (expected: 0)")
    print(f"  Compression ratio: {uf_stats_no_compression['path_compression_ratio']:.3f}")
    # Verify results are identical
    weight_compressed = sum(w for w, u, v in mst_compressed['edges'])
    weight_no_compression = sum(w for w, u, v in mst_no_compression['edges'])
    weights_match = abs(weight_compressed - weight_no_compression) < 1e-6

    # Calculate speedup
    speedup = time_no_compression / time_compressed if time_compressed > 0 else float('inf')

    print("\n" + "=" * 60)
    print("PATH COMPRESSION ANALYSIS")
    print("=" * 60)

    print(f"With compression: {time_compressed:.4f} sec")
    print(f"Without compression: {time_no_compression:.4f} sec")
    print(f"Speedup: {speedup:.2f}x")
    print(f"Find operations (with): {uf_stats_compressed['find_operations']}")
    print(f"Find operations (without): {uf_stats_no_compression['find_operations']}")
    print(f"Path compressions: {uf_stats_compressed['path_compressions']}")
    print(f"Compression ratio: {uf_stats_compressed['path_compression_ratio']:.3f}")

    print("\n📊 THEORETICAL ANALYSIS:")
    print("• With Path Compression: O(α(V)) amortized time per operation")
    print("• Without Path Compression: O(log V) amortized time per operation")
    print("• Inverse Ackermann α(V) grows very slowly (α(V) ≤ 5 for all practical V)")
    print("• Path compression flattens the Union-Find tree structure")

    print("\n🔍 PRACTICAL IMPACT:")
    if speedup > 1.1:
        print("• Path compression provided a measurable speedup")
    elif speedup < 0.9:
        print("• Path compression was slightly slower on this graph size")
    else:
        print("• Performance difference is minimal for this graph size")

    if weights_match:
        print("• ✓ Both versions produced identical MST weights")
    else:
        print(f"• ✗ Weights differ by {abs(weight_compressed - weight_no_compression):.6f}")
    print("• This demonstrates the importance of Union-Find optimizations")

    print("\n💡 WHY IT MATTERS:")
    print("• In large-scale Information Engineering, small constant factors matter")
    print("• O(α(V)) vs O(log V) can mean 2-3x speedup on billion-node graphs")
    print("• Path compression is crucial for high-performance algorithms")

    return {
        'with_compression': {
            'time': time_compressed,
            'find_ops': uf_stats_compressed['find_operations'],
            'compressions': uf_stats_compressed['path_compressions'],
            'ratio': uf_stats_compressed['path_compression_ratio']
        },
        'without_compression': {
            'time': time_no_compression,
            'find_ops': uf_stats_no_compression['find_operations'],
            'compressions': uf_stats_no_compression['path_compressions'],
            'ratio': uf_stats_no_compression['path_compression_ratio']
        },
        'speedup': speedup,
        'weights_match': weights_match
    }


def run_scaled_stress_test():
    """Run stress test on different graph sizes."""
    print("SCALED UNION-FIND STRESS TEST")
    print("=" * 60)

    edge_counts = [500, 1000, 2000]
    results = []

    for edges in edge_counts:
        print(f"\n--- Testing with {edges} edges ---")
        result = stress_test_union_find(edges)
        if result:
            result['edges'] = edges
            results.append(result)

    if results:
        print("\n" + "=" * 60)
        print("SCALING ANALYSIS")
        print("=" * 60)
        print("-" * 60)

        for r in results:
            print(f"Edges={r['edges']}: speedup={r['speedup']:.2f}x, with={r['with_compression']['time']:.4f}s, without={r['without_compression']['time']:.4f}s")
        print("-" * 60)
        print("\n💡 As graph size increases, path compression benefits become more apparent.")


if __name__ == "__main__":
    # Single stress test
    stress_test_union_find(2000)

    print("\n" + "="*60)
    print("For scaled analysis, uncomment the line below:")
    print("# run_scaled_stress_test()")