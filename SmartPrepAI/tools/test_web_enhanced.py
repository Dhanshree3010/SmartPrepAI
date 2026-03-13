import sys
sys.path.insert(0, '.')
from ai_notes.generator import generate_notes

# Test topics
test_topics = [
    "microprocessors",
    "data structures & algorithms",
    "thermodynamics",
]

for topic in test_topics:
    print(f"\n{'='*70}")
    print(f"TOPIC: {topic}")
    print(f"{'='*70}\n")
    
    notes = generate_notes(topic)
    print(notes[:1500])  # Print first 1500 chars
    print(f"\n... (continued)")
    print(f"Total characters: {len(notes)}")
