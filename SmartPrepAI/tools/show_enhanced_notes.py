import sys
import io
sys.path.insert(0, '.')
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from ai_notes.generator import generate_notes

topic = 'microprocessors'
notes = generate_notes(topic)

print("="*80)
print(f"ENHANCED NOTES FOR: {topic}")
print("="*80)
print(notes)
