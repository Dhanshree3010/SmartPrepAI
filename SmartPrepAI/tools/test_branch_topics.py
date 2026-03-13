import sys, importlib.util, pathlib

# Pre-load all_branches
p_b = pathlib.Path(__file__).resolve().parents[1] / 'ai_notes' / 'all_branches_templates.py'
s_b = importlib.util.spec_from_file_location('all_branches_templates', str(p_b))
b_m = importlib.util.module_from_spec(s_b)
sys.modules['all_branches_templates'] = b_m
sys.modules['ai_notes.all_branches_templates'] = b_m
s_b.loader.exec_module(b_m)

# Load generator
p_g = pathlib.Path(__file__).resolve().parents[1] / 'ai_notes' / 'generator.py'
s_g = importlib.util.spec_from_file_location('genmod', str(p_g))
g_m = importlib.util.module_from_spec(s_g)
sys.modules['ai_notes.generator'] = g_m
s_g.loader.exec_module(g_m)

# Test some branch-specific topics
test_topics = [
    "data structures & algorithms",
    "power systems - i",
    "signals & systems",
    "digital logic & applications",
    "structural analysis - i",
]

for topic in test_topics:
    notes = g_m.generate_notes(topic)
    lines = notes.split('\n')
    print(f"\n{'='*60}")
    print(f"Topic: {topic}")
    print(f"{'='*60}")
    # Print first 10 lines
    for i, line in enumerate(lines[:10]):
        print(line)
    print(f"... ({len(lines)} total lines)")
