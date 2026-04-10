#!/usr/bin/env python3
"""Run just the airline demo and save output."""

import os

from src.airline_data import load_openflights_airports, load_openflights_routes, build_airline_graph
from src.kruskal import KruskalMST
from src.network_metrics import NetworkMetrics

def run_airline_demo():
    """Run the airline demo."""
    print("DEMO: Real-World Airline Network (OpenFlights)")
    print("="*70)

    airports_file = os.path.join("data", "airports.dat")
    routes_file = os.path.join("data", "routes.dat")

    if not os.path.exists(airports_file) or not os.path.exists(routes_file):
        print("  Data files not found in data/. Place OpenFlights airports.dat and routes.dat there.")
        print("  Skipping airline demo. See README for dataset setup.")
        return

    airports = load_openflights_airports(airports_file)
    routes = load_openflights_routes(routes_file, airports, max_routes=500)

    print(f"  Airports loaded: {len(airports)}")
    print(f"  Routes used (up to max): {len(routes)}")

    g, metadata = build_airline_graph(airports, routes)
    print(f"  Built graph: vertices={g.get_vertex_count()}, edges={g.get_edge_count()}")

    mst_solver = KruskalMST(g)
    result = mst_solver.find_mst()

    print("  Running Kruskal on airline graph...")
    mst_solver.print_mst()
    mst_solver.print_stats()

    # For large graphs, skip expensive shortest path calculations
    if g.get_vertex_count() > 100:
        print("\n  Note: Skipping detailed shortest path analysis for large graph (>100 vertices)")
        print("  Basic metrics only:")

        # Calculate basic metrics without shortest paths
        degree_stats = NetworkMetrics.calculate_degree_distribution_static(g)
        density = NetworkMetrics.calculate_density_static(g)

        print(f"    Vertices: {g.get_vertex_count()}")
        print(f"    Edges: {g.get_edge_count()}")
        print(f"    Min degree: {degree_stats['min_degree']}")
        print(f"    Max degree: {degree_stats['max_degree']}")
        print(f"    Avg degree: {degree_stats['avg_degree']:.3f}")
        print(f"    Density: {density:.6f}")
        print(f"    MST weight: {result['total_weight']:.2f}")
        print(f"    Edge reduction: {(1 - result['num_edges'] / g.get_edge_count()) * 100:.1f}%")

    else:
        metrics = NetworkMetrics(g, mst_solver.get_mst_edges(), result['total_weight'])
        metrics.print_all_metrics()

if __name__ == "__main__":
    run_airline_demo()