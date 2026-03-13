import importlib.util
import pathlib
import sys
import re

# Load all_branches_templates first
p_branch = pathlib.Path(__file__).resolve().parents[1] / 'ai_notes' / 'all_branches_templates.py'
spec_branch = importlib.util.spec_from_file_location('all_branches_templates', str(p_branch))
branch_mod = importlib.util.module_from_spec(spec_branch)
sys.modules['all_branches_templates'] = branch_mod
sys.modules['ai_notes.all_branches_templates'] = branch_mod
spec_branch.loader.exec_module(branch_mod)

# Now load generator
p = pathlib.Path(__file__).resolve().parents[1] / 'ai_notes' / 'generator.py'
spec = importlib.util.spec_from_file_location('genmod', str(p))
mod = importlib.util.module_from_spec(spec)
sys.modules['ai_notes.generator'] = mod
spec.loader.exec_module(mod)

# Check what templates are available
templates = mod._get_templates()
print(f"Total templates loaded: {len(templates)}")
print(f"Branch templates available: {mod.BRANCH_TEMPLATES_AVAILABLE}")

# List all template keys
keys = sorted(templates.keys())
print(f"\nAll {len(keys)} template keys:")
for k in keys[:100]:  # Show first 100
    print(f"  - {k}")

if len(keys) > 100:
    print(f"  ... and {len(keys) - 100} more")

# Specific branch topics to check
topics_to_check = [
    "data structures & algorithms",
    "power systems - i",
    "signals & systems",
    "structural analysis - i",
    "digital logic & applications",
    "thermodynamics - i",
    "calculus",
]

print("\n\nChecking specific topics:")
for t in topics_to_check:
    match_found = any(re.search(r"\b" + re.escape(k) + r"\b", t, re.IGNORECASE) for k in templates.keys())
    print(f"  {t}: {'MATCHED' if match_found else 'NOT MATCHED (will use generic)'}")
