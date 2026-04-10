#!/usr/bin/env python3
"""
MASTER UPGRADE EXECUTION SCRIPT
================================
Run all five upgrades in sequence with progress tracking.
"""

import subprocess
import sys
import os
from pathlib import Path


def print_header(text):
    print("\n" + "█" * 100)
    print(f"█ {text.center(96)} █")
    print("█" * 100)


def print_section(text):
    print(f"\n{'═'*100}")
    print(f"  {text}")
    print(f"{'═'*100}\n")


def check_requirements():
    """Verify all required files exist."""
    print_section("CHECKING PREREQUISITES")

    required_files = [
        "data/airports.dat",
        "data/routes.dat",
        "src/kruskal.py",
        "src/union_find.py",
        "src/graph.py",
        "src/airline_data.py",
        "src/prims.py",
        "src/folium_visualization.py",
    ]

    missing = []
    for f in required_files:
        if not os.path.exists(f):
            missing.append(f)
            print(f"  ✗ Missing: {f}")
        else:
            print(f"  ✓ Found: {f}")

    if missing:
        print(f"\n⚠️  WARNING: {len(missing)} required files missing!")
        print("   Ensure you have OpenFlights data (airports.dat, routes.dat) in data/ directory")
        print("   Run individual upgrade scripts to see specific errors")

    return len(missing) == 0


def run_script(script_name, description, upgrade_num):
    """Run an upgrade script."""
    if not os.path.exists(script_name):
        print(f"  ⚠️  Script not found: {script_name}")
        return False

    print(f"\n  Running {script_name}...\n")

    try:
        result = subprocess.run(
            [sys.executable, script_name],
            capture_output=False,
            timeout=300  # 5 minute timeout
        )

        success = result.returncode == 0
        status = "✅ PASSED" if success else "❌ FAILED"
        print(f"\n  {status}: {description}")
        return success

    except subprocess.TimeoutExpired:
        print(f"  ❌ TIMEOUT: {script_name} took too long")
        return False
    except Exception as e:
        print(f"  ❌ ERROR: {e}")
        return False


def main():
    print_header("KRUSKAL MST PROJECT - ALL UPGRADES EXECUTION")

    print("\n📋 UPGRADE PLAN:")
    print("  1. Connectivity Analysis (Disconnected Issue)")
    print("  2. Algorithm Comparison (Kruskal vs Prim's)")
    print("  3. GIS Mapping with Folium")
    print("  4. Union-Find Path Compression Analysis")
    print("  5. Robustness Testing (Edge Cases)")

    # Check prerequisites
    if not check_requirements():
        print("\n⚠️  Some prerequisites missing. Continuing anyway...")
        input("Press Enter to continue: ")

    # Define upgrades in order
    upgrades = [
        ("test_connectivity_upgrade.py", "Connectivity Analysis with Varying Edge Counts"),
        ("compare_algorithms.py", "Kruskal vs Prim's Algorithm Comparison"),
        ("test_folium_visualization.py", "GIS Map Visualization"),
        ("test_union_find_compression.py", "Union-Find Path Compression Analysis"),
        ("test_robustness.py", "Edge Case Robustness Testing"),
    ]

    results = {}

    # Run each upgrade
    for idx, (script, desc) in enumerate(upgrades, 1):
        print_header(f"UPGRADE {idx}/5: {desc}")
        success = run_script(script, desc, idx)
        results[desc] = success

    # Final summary
    print_header("FINAL SUMMARY")

    passed = sum(1 for v in results.values() if v)
    total = len(results)

    print(f"\nTest Results:")
    for idx, (desc, success) in enumerate(results.items(), 1):
        status = "✅" if success else "❌"
        print(f"  {status} Upgrade {idx}: {desc}")

    print(f"\n{'─'*100}")

    if passed == total:
        print(f"\n🎉 SUCCESS! All {total} upgrades completed successfully!\n")
        print("Your project now has:")
        print("  ✓ Connectivity analysis (500-5000 edges)")
        print("  ✓ Prim's algorithm with performance comparison")
        print("  ✓ Interactive Folium maps with geographic data")
        print("  ✓ Union-Find optimization analysis")
        print("  ✓ Comprehensive robustness verification")
        print("\n📊 DELIVERABLES:")
        print("  • test_connectivity_upgrade.py - Data depth demonstration")
        print("  • compare_algorithms.py + src/prims.py - Algorithm breadth")
        print("  • test_folium_visualization.py + output/*.html - Visual science")
        print("  • test_union_find_compression.py - Complexity analysis")
        print("  • test_robustness.py - Software quality")
        print("\n💡 Next steps:")
        print("  1. Open output/*.html files in browser to see interactive maps")
        print("  2. Include results in your final report")
        print("  3. Use visualizations and data in final presentation")

    else:
        print(f"\n⚠️  {total - passed} upgrade(s) incomplete. Review errors above.\n")

    print(f"{'═'*100}\n")


if __name__ == "__main__":
    main()