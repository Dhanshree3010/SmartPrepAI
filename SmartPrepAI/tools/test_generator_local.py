import importlib.util
import pathlib
import sys

# import both modules by path into sys.modules properly
p_branch = pathlib.Path(__file__).resolve().parents[1] / 'ai_notes' / 'all_branches_templates.py'
p_gen = pathlib.Path(__file__).resolve().parents[1] / 'ai_notes' / 'generator.py'

# Load all_branches_templates first
spec_branch = importlib.util.spec_from_file_location('all_branches_templates', str(p_branch))
branch_mod = importlib.util.module_from_spec(spec_branch)
sys.modules['all_branches_templates'] = branch_mod
sys.modules['ai_notes.all_branches_templates'] = branch_mod
spec_branch.loader.exec_module(branch_mod)

# Now load generator
spec_gen = importlib.util.spec_from_file_location('genmod', str(p_gen))
mod = importlib.util.module_from_spec(spec_gen)
sys.modules['ai_notes.generator'] = mod
spec_gen.loader.exec_module(mod)

tests = [
	'Calculus',
    'Data Structures & Algorithms',  # Computer Sem III
    'Thermodynamics - I',            # Mechanical Sem V
    'Power Systems - I',             # Electrical Sem V
    'Signals & Systems',             # EXTC Sem V
    'Structural Analysis - I',       # Civil Sem V
    'Digital Logic & Applications',  # IT Sem III
    'major project',                 # Final year
]

for t in tests:
    print('\n' + '='*60)
    print(f'Topic: {t}')
    print('='*60)
    result = mod.generate_notes(t)
    print(result[:1500])
