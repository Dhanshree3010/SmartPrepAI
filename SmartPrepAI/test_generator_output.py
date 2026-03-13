#!/usr/bin/env python3
"""Quick test of improved generator output."""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from ai_notes.generator import generate_notes

# Test topics
test_topics = [
    "block cipher",
    "AES",
    "cryptographic hash functions",
]

print("=" * 80)
print("TESTING IMPROVED GENERATOR OUTPUT")
print("=" * 80 + "\n")

for topic in test_topics:
    print(f"\n{'='*80}")
    print(f"TOPIC: {topic.upper()}")
    print(f"{'='*80}\n")
    
    notes = generate_notes(topic)
    
    # Print first 2000 chars
    print(notes[:2000])
    print(f"\n... (Total: {len(notes)} characters) ...\n")

# Chat follow-up test
print('\n' + '='*80)
print('TESTING CHAT/ANSWER_DOUBT')
print('='*80)
from ai_notes.generator import answer_doubt
sample_notes = 'Calculus studies change and motion. Differentiation and integration are core.'
resp = answer_doubt('What does calculus study?', context_notes=sample_notes)
print('Response with context:', resp)

# Bullet-to-paragraph formatting test
print('\n' + '='*80)
print('TESTING BULLET->PARAGRAPH FORMAT')
print('='*80)
from app import format_answer
sample = "- First point\n- Second point\nSome other line."
formatted = format_answer(sample)
print('Original:', sample)
print('Formatted:', formatted)

# OCR demonstration (if dependencies available)
try:
    from PIL import Image, ImageDraw
    import io
    from app import extract_text_from_image
    # create a small image with text
    img = Image.new('RGB', (200, 60), color='white')
    d = ImageDraw.Draw(img)
    d.text((10,10), 'Thermodynamics', fill='black')
    buf = io.BytesIO()
    img.save(buf, format='PNG')
    buf.seek(0)

    class DummyFile:
        def __init__(self, stream, filename):
            self.stream = stream
            self.filename = filename
    dummy = DummyFile(buf, 'test.png')
    ocr_text = extract_text_from_image(dummy)
    print('\nOCR extracted text (may be empty if pytesseract unavailable):', ocr_text)
except Exception as e:
    print('\nOCR demo skipped (missing libraries):', e)
