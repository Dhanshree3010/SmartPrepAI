import sys, importlib.util, pathlib

# Pre-load all_branches as above
p_b = pathlib.Path(__file__).resolve().parents[1] / 'ai_notes' / 'all_branches_templates.py'
s_b = importlib.util.spec_from_file_location('all_branches_templates', str(p_b))
b_m = importlib.util.module_from_spec(s_b)
sys.modules['all_branches_templates'] = b_m
sys.modules['ai_notes.all_branches_templates'] = b_m
s_b.loader.exec_module(b_m)
print('All branches pre-loaded successfully')
print('COMPUTER_SEM_III from branch_mod:', len(b_m.COMPUTER_SEM_III), 'keys:', list(b_m.COMPUTER_SEM_III.keys())[:3])

# Now load generator
p_g = pathlib.Path(__file__).resolve().parents[1] / 'ai_notes' / 'generator.py'
s_g = importlib.util.spec_from_file_location('genmod', str(p_g))
g_m = importlib.util.module_from_spec(s_g)
sys.modules['ai_notes.generator'] = g_m
s_g.loader.exec_module(g_m)

print('\nGenerator loaded')
print('BRANCH_TEMPLATES_AVAILABLE:', g_m.BRANCH_TEMPLATES_AVAILABLE)
print('COMPUTER_SEM_III in generator:', len(g_m.COMPUTER_SEM_III), 'keys:', list(g_m.COMPUTER_SEM_III.keys())[:3] if g_m.COMPUTER_SEM_III else 'EMPTY')
templates = g_m._get_templates()
print('_get_templates result:', len(templates), 'total keys')
print('First 20 keys:', sorted(templates.keys())[:20])
