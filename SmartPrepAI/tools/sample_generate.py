import sys
import os

# Ensure the project package path is importable
sys.path.append(os.path.join(os.getcwd(), "SmartPrepAI"))

from ai_notes import generator

topic = "Block Cipher"
print("=" * 60)
print(f"SMART NOTES GENERATOR - Topic: {topic}")
print("=" * 60)
print()

try:
    out = generator.generate_notes(topic)
    print(out)
    print()
    print("=" * 60)
    print("Follow-up Answer Example:")
    print("=" * 60)
    question = "What is the difference between CBC and ECB modes?"
    answer = generator.answer_doubt(question)
    print(answer)
except Exception as e:
    print(f"ERROR: {e}")
    import traceback
    traceback.print_exc()
