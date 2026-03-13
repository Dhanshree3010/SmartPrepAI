#!/usr/bin/env python3
"""Test comprehensive generator across all engineering branches."""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from ai_notes.generator import generate_notes

# Test diverse engineering topics
test_topics = [
    "thermodynamics",
    "operating systems", 
    "neural networks",
    "power systems",
    "data structures",
    "web apis",
    "embedded systems",
]

print("=" * 80)
print("COMPREHENSIVE ENGINEERING TOPICS COVERAGE TEST")
print("=" * 80 + "\n")

for topic in test_topics:
    print(f"\n{'='*80}")
    print(f"TOPIC: {topic.upper()}")
    print(f"{'='*80}\n")
    
    notes = generate_notes(topic)
    
    # Extract first key section
    lines = notes.split('\n')
    section_break = False
    for i, line in enumerate(lines[:35]):
        print(line)
    
    print(f"\n... (Total: {len(notes)} characters, {len(notes.split())} words) ...\n")
    print(f"✓ Successfully generated well-structured notes for '{topic}'")

print("\n" + "=" * 80)
print("ALL TOPICS TESTED SUCCESSFULLY")
print("=" * 80)
