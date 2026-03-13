import sys
sys.path.insert(0, '.')
from ai_notes.generator import generate_notes, _get_templates

templates = _get_templates()
print(f'Templates loaded in normal import: {len(templates)}')
print(f'Sample template keys: {list(templates.keys())[:10]}')

# Test one topic
notes = generate_notes('data structures & algorithms')
print(f'\nGenerated notes for "data structures & algorithms": {len(notes)} chars')
print('\n' + '='*60)
print('Notes preview (first 400 chars):')
print('='*60)
print(notes[:400])
