#!/usr/bin/env python3
"""Test airline demo in isolation."""

import os
from src.airline_data import load_openflights_airports, load_openflights_routes, build_airline_graph
from src.kruskal import KruskalMST
from src.network_metrics import NetworkMetrics

def test_airline_demo():
    print("Testing airline demo...")

    airports_file = os.path.join("data", "airports.dat")
    routes_file = os.path.join("data", "routes.dat")

    if not os.path.exists(airports_file) or not os.path.exists(routes_file):
        print("Data files not found")
        return

    print("Loading airports...")
    airports = load_openflights_airports(airports_file)
    print(f"Loaded {len(airports)} airports")

    print("Loading routes...")
    routes = load_openflights_routes(routes_file, airports, max_routes=500)
    print(f"Loaded {len(routes)} routes")

    print("Building graph...")
    g, metadata = build_airline_graph(airports, routes)
    print(f"Built graph: vertices={g.get_vertex_count()}, edges={g.get_edge_count()}")

    print("Running Kruskal...")
    mst_solver = KruskalMST(g)
    result = mst_solver.find_mst()
    print(f"MST: weight={result['total_weight']:.2f}, edges={result['num_edges']}")

    print("Calculating metrics...")
    if g.get_vertex_count() > 100:
        print("Large graph - basic metrics only")
        degree_stats = NetworkMetrics.calculate_degree_distribution_static(g)
        density = NetworkMetrics.calculate_density_static(g)

        print(f"  Vertices: {g.get_vertex_count()}")
        print(f"  Edges: {g.get_edge_count()}")
        print(f"  Min degree: {degree_stats['min_degree']}")
        print(f"  Max degree: {degree_stats['max_degree']}")
        print(f"  Avg degree: {degree_stats['avg_degree']:.3f}")
        print(f"  Density: {density:.6f}")
        print(f"  MST weight: {result['total_weight']:.2f}")
        print(f"  Edge reduction: {(1 - result['num_edges'] / g.get_edge_count()) * 100:.1f}%")
    else:
        print("Small graph - full metrics")
        metrics = NetworkMetrics(g, mst_solver.get_mst_edges(), result['total_weight'])
        metrics.print_all_metrics()

    print("Airline demo test complete!")

if __name__ == "__main__":
    test_airline_demo()