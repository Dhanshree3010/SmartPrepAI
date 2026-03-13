#!/usr/bin/env python3
"""Test generator for user-requested topics with web sourcing."""

import sys
import os
from pathlib import Path

# Add parent to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from ai_notes.generator import generate_notes

# Topics requested by user
topics = [
    "block cipher",
    "assemblers",
    "macro processors",
    "loader and linkers",
    "AES",
    "DES",
    "symmetric cipher model",
    "cryptographic hash functions",
    "mobile computing",
    "mobile networking",
]

# Create outputs directory if not exists
output_dir = Path(__file__).parent.parent / "outputs"
output_dir.mkdir(exist_ok=True)

print(f"📝 Generating notes for {len(topics)} topics...\n")

for topic in topics:
    print(f"⏳ Processing: {topic}")
    try:
        notes = generate_notes(topic)
        
        # Save to file with safe filename
        safe_name = topic.lower().replace(" ", "_").replace("&", "and")
        output_file = output_dir / f"{safe_name}.txt"
        
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(notes)
        
        # Show first 300 chars
        preview = notes[:300].replace('\n', ' ')
        print(f"  ✓ Saved to {output_file.name} ({len(notes)} chars)")
        print(f"    Preview: {preview}...\n")
    except Exception as e:
        print(f"  ✗ Error: {e}\n")

print(f"\n✅ All outputs saved to: {output_dir}")
