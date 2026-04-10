#!/usr/bin/env python3
"""
Check for import errors and missing dependencies.
"""

import sys
import os
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

print("Checking imports...")

try:
    from src.graph import Graph
    print("✓ Graph import successful")
except ImportError as e:
    print(f"❌ Graph import failed: {e}")

try:
    from src.kruskal import KruskalMST
    print("✓ KruskalMST import successful")
except ImportError as e:
    print(f"❌ KruskalMST import failed: {e}")

try:
    from src.union_find import UnionFind
    print("✓ UnionFind import successful")
except ImportError as e:
    print(f"❌ UnionFind import failed: {e}")

try:
    from src.network_metrics import NetworkMetrics
    print("✓ NetworkMetrics import successful")
except ImportError as e:
    print(f"❌ NetworkMetrics import failed: {e}")

try:
    from src.airline_data import load_openflights_airports
    print("✓ Airline data import successful")
except ImportError as e:
    print(f"❌ Airline data import failed: {e}")

try:
    from src.prims import PrimsMST
    print("✓ PrimsMST import successful")
except ImportError as e:
    print(f"❌ PrimsMST import failed: {e}")

try:
    import folium  # type: ignore[reportMissingImports]
    print("✓ Folium import successful")
except ImportError as e:
    print(f"❌ Folium import failed: {e}")

try:
    from src.folium_visualization import create_airline_mst_map
    print("✓ Folium visualization import successful")
except ImportError as e:
    print(f"❌ Folium visualization import failed: {e}")

try:
    from tests.test_synthetic import SyntheticGraphGenerator
    print("✓ Test synthetic import successful")
except ImportError as e:
    print(f"❌ Test synthetic import failed: {e}")

print("\nChecking file existence...")

required_files = [
    "src/graph.py",
    "src/kruskal.py",
    "src/union_find.py",
    "src/network_metrics.py",
    "src/airline_data.py",
    "src/prims.py",
    "src/folium_visualization.py",
    "tests/test_synthetic.py",
    "data/airports.dat",
    "data/routes.dat"
]

for file in required_files:
    if os.path.exists(file):
        print(f"✓ {file} exists")
    else:
        print(f"❌ {file} missing")

print("\nImport check complete.")