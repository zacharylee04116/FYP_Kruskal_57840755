"""
Main Execution Script
====================
Demonstrates Kruskal's algorithm on synthetic examples and real-world airline data.
"""

import os

# Project packages
from src.graph import Graph
from src.kruskal import KruskalMST
from src.network_metrics import NetworkMetrics
from src.visualization import GraphVisualizer
from src.airline_data import load_openflights_airports, load_openflights_routes, build_airline_graph

# Import test utilities
from tests.test_synthetic import SyntheticGraphGenerator, run_all_tests


def demo_simple_example():
    """
    Demonstrate Kruskal on a simple manual example.
    Shows the algorithm step-by-step.
    """
    print("\n" + "="*70)
    print("DEMO 1: Simple Manual Example")
    print("="*70)
    
    # Create a simple graph
    g = Graph(6)
    
    # Add edges: (u, v, weight)
    edges_data = [
        (0, 1, 4),
        (0, 2, 2),
        (1, 2, 1),
        (1, 3, 5),
        (2, 3, 8),
        (2, 4, 10),
        (3, 4, 2),
        (3, 5, 6),
        (4, 5, 3),
    ]
    
    print(f"\nCreating graph with 6 vertices and edges:")
    for u, v, w in edges_data:
        g.add_edge(u, v, w)
        print(f"  Edge ({u}, {v}): weight = {w}")
    
    # Run Kruskal
    print(f"\nRunning Kruskal's algorithm...")
    mst_solver = KruskalMST(g)
    result = mst_solver.find_mst()
    
    # Display results
    mst_solver.print_mst()
    mst_solver.print_stats()
    
    return g, mst_solver


def demo_complete_graph_k6():
    """Demonstrate on complete graph K_6."""
    print("\n" + "="*70)
    print("DEMO 2: Complete Graph K_6 with Random Weights")
    print("="*70)
    
    g = SyntheticGraphGenerator.complete_graph(6, seed=123, weight_range=(1, 20))
    
    print(f"\nComplete graph K_6:")
    print(f"  Vertices: {g.get_vertex_count()}")
    print(f"  Edges: {g.get_edge_count()}")
    
    # Run algorithm
    mst_solver = KruskalMST(g)
    result = mst_solver.find_mst()
    
    mst_solver.print_mst()
    
    # Network metrics
    print("\n" + "-"*70)
    metrics = NetworkMetrics(g, mst_solver.get_mst_edges(), result['total_weight'])
    metrics.print_all_metrics()
    
    return g, mst_solver


def demo_visualizations():
    """Create visualizations."""
    print("\n" + "="*70)
    print("DEMO 3: Generating Visualizations")
    print("="*70)
    
    # Create output directory if needed
    os.makedirs("output", exist_ok=True)
    
    visualizer = GraphVisualizer(output_dir="output")
    
    # Create a test graph
    g = SyntheticGraphGenerator.complete_graph(8, seed=42, weight_range=(1, 30))
    mst_solver = KruskalMST(g)
    result = mst_solver.find_mst()
    
    print(f"\nGenerating visualizations for K_8...")
    
    # Side-by-side comparison
    try:
        visualizer.visualize_graph_and_mst(
            g, 
            mst_solver.get_mst_edges(),
            title="Kruskal's Algorithm: Original Graph vs MST (K_8)",
            filename="01_graph_vs_mst.png"
        )
    except Exception as e:
        print(f"  Note: Could not generate visualization: {e}")
        print(f"  (This requires matplotlib to be installed)")
    
    # MST only
    try:
        visualizer.visualize_mst_only(
            g,
            mst_solver.get_mst_edges(),
            title="Minimum Spanning Tree (K_8)",
            filename="02_mst_only.png"
        )
    except Exception as e:
        print(f"  Note: Could not generate MST visualization: {e}")


def demo_airline_data():
    """Demo: Load OpenFlights data if available and compute network metrics."""
    print("\n" + "="*70)
    print("🚀 AIRLINE DEMO STARTING - Real-World Airline Network (OpenFlights)")
    print("="*70)
    
    # Also save to file
    with open("airline_demo_output.txt", "w") as f:
        f.write("AIRLINE DEMO OUTPUT\n")
        f.write("="*50 + "\n")

    airports_file = os.path.join("data", "airports.dat")
    routes_file = os.path.join("data", "routes.dat")

    if not os.path.exists(airports_file) or not os.path.exists(routes_file):
        print("  Data files not found in data/. Place OpenFlights airports.dat and routes.dat there.")
        print("  Skipping airline demo. See README for dataset setup.")
        return

    airports = load_openflights_airports(airports_file)
    routes = load_openflights_routes(routes_file, airports, max_routes=500)  # Reduced for speed

    print(f"  Airports loaded: {len(airports)}")
    print(f"  Routes used (up to max): {len(routes)}")
    
    with open("airline_demo_output.txt", "a") as f:
        f.write(f"Airports loaded: {len(airports)}\n")
        f.write(f"Routes used: {len(routes)}\n")

    g, metadata = build_airline_graph(airports, routes)
    print(f"  Built graph: vertices={g.get_vertex_count()}, edges={g.get_edge_count()}")

    mst_solver = KruskalMST(g)
    result = mst_solver.find_mst()

    print("  Running Kruskal on airline graph...")
    mst_solver.print_mst()
    mst_solver.print_stats()
    
    with open("airline_demo_output.txt", "a") as f:
        f.write(f"\nGraph built: {g.get_vertex_count()} vertices, {g.get_edge_count()} edges\n")
        f.write(f"MST weight: {result['total_weight']:.2f}\n")
        f.write(f"MST edges: {result['num_edges']}\n")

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
        
        with open("airline_demo_output.txt", "a") as f:
            f.write(f"Min degree: {degree_stats['min_degree']}\n")
            f.write(f"Max degree: {degree_stats['max_degree']}\n")
            f.write(f"Avg degree: {degree_stats['avg_degree']:.3f}\n")
            f.write(f"Density: {density:.6f}\n")
            f.write(f"Edge reduction: {(1 - result['num_edges'] / g.get_edge_count()) * 100:.1f}%\n")

    else:
        metrics = NetworkMetrics(g, mst_solver.get_mst_edges(), result['total_weight'])
        metrics.print_all_metrics()
    print("\n" + "✅ AIRLINE DEMO COMPLETED")
    print("="*70)

def template_airline_data():
    """
    Template for loading and processing real airline data.
    Shows how to structure the data and run Kruskal on it.
    """
    print("\n" + "="*70)
    print("TEMPLATE: Real-World Airline Data")
    print("="*70)
    
    print("""
To apply Kruskal's algorithm to real airline data:

1. DATA SOURCE:
   - OpenFlights dataset: https://github.com/jpatokal/openflights/tree/master/data
   - Direct download links:
     airports.dat: https://raw.githubusercontent.com/jpatokal/openflights/master/data/airports.dat
     routes.dat: https://raw.githubusercontent.com/jpatokal/openflights/master/data/routes.dat
   - Or any commercial airline route map
   
2. DATA FORMAT:
   - Airport: id, name, city, country, latitude, longitude
   - Routes: airline, airline_id, source_airport, destination_airport, 
             distance, etc.
   
3. PROCESSING STEPS:
   a) Load airport data (vertices)
   b) Calculate distances between airports
      - Use Haversine formula for great-circle distance:
        d = 2*R*arcsin(sqrt((sin((lat2-lat1)/2))**2 + 
                           cos(lat1)*cos(lat2)*(sin((lon2-lon1)/2))**2))
      where R = Earth radius (6371 km)
   
   c) Create edges between connected airports
   d) Run Kruskal's algorithm
   e) Visualize MST on geographic coordinates
   
4. INTERPRETATION:
   - MST represents minimum infrastructure to connect all airports
   - Total weight = minimum total flight distance needed to service all cities
   - Compare original network connectivity with MST
   
5. NETWORK ANALYSIS:
   - Original network density, clustering coefficient
   - Graph diameter, average path length
   - Hub airports (high degree vertices)

Example code structure:
---
airports = load_airport_data("airports.csv")
routes = load_routes_data("routes.csv")

# Create graph
g = Graph(len(airports))

for route in routes:
    src = route['source_airport_id']
    dst = route['destination_airport_id']
    distance = haversine_distance(
        airports[src]['latitude'], airports[src]['longitude'],
        airports[dst]['latitude'], airports[dst]['longitude']
    )
    g.add_edge(src, dst, distance)

# Run Kruskal
mst_solver = KruskalMST(g)
result = mst_solver.find_mst()

# Visualize on map
visualize_on_map(airports, mst_solver.get_mst_edges())
---
    """)


def main():
    """Main execution."""
    print("\n" + "█"*70)
    print("█" + " "*68 + "█")
    print("█" + "KRUSKAL'S MINIMUM SPANNING TREE ALGORITHM".center(68) + "█")
    print("█" + " "*68 + "█")
    print("█"*70)
    
    # Demo 1: Simple example
    g1, solver1 = demo_simple_example()
    
    # Demo 2: Complete graph
    g2, solver2 = demo_complete_graph_k6()
    
    # Demo 3: Visualizations (if matplotlib available)
    try:
        demo_visualizations()
    except ImportError:
        print("\n(matplotlib not installed - skipping visualizations)")
    
    # Airline data demo (OpenFlights)
    print("\n" + "📊 STARTING AIRLINE DEMO...")
    demo_airline_data()
    print("📊 AIRLINE DEMO FINISHED!")
    template_airline_data()
    
    # Run comprehensive tests
    print("\n" + "="*70)
    print("Running Comprehensive Synthetic Test Suite...")
    print("="*70)
    
    try:
        scaling_data = run_all_tests()
    except Exception as e:
        print(f"Note: Some tests require additional dependencies: {e}")
    
    print("\n" + "█"*70)
    print("█ EXECUTION COMPLETE".ljust(69) + "█")
    print("█"*70)
    print("\nNext steps:")
    print("  1. Review the output and visualizations in the 'output' folder")
    print("  2. Prepare your report with this analysis")
    print("  3. Integrate real airline data for the application example")
    print("  4. Calculate network metrics for both original and MST graphs")
    print()


if __name__ == "__main__":
    main()
