#!/usr/bin/env python3
"""Simple airline demo runner."""

import os
import sys
sys.path.insert(0, os.path.dirname(__file__))

from main import demo_airline_data

if __name__ == "__main__":
    demo_airline_data()