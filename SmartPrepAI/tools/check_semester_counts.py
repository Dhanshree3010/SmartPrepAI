import sys
sys.path.insert(0, '.')
from ai_notes import generator as gen

keys = [
    'COMPUTER_SEM_III','COMPUTER_SEM_IV','COMPUTER_SEM_V','COMPUTER_SEM_VI','COMPUTER_SEM_VII','COMPUTER_SEM_VIII',
    'IT_SEM_III','IT_SEM_IV','IT_SEM_V','IT_SEM_VI','IT_SEM_VII','IT_SEM_VIII',
    'CIVIL_SEM_V','CIVIL_SEM_VI','CIVIL_SEM_VII','CIVIL_SEM_VIII',
    'MECH_SEM_V','MECH_SEM_VI','MECH_SEM_VII','MECH_SEM_VIII',
    'ELEC_SEM_V','ELEC_SEM_VI','ELEC_SEM_VII','ELEC_SEM_VIII',
    'EXTC_SEM_V','EXTC_SEM_VI','EXTC_SEM_VII','EXTC_SEM_VIII','FINAL_YEAR_COMMON'
]

for k in keys:
    val = getattr(gen, k, None)
    if val is None:
        print(k, '->', 'MISSING')
    else:
        try:
            l = len(val)
        except Exception:
            l = 'N/A'
        print(k, '->', type(val).__name__, 'len=', l)

print('\nSample keys from COMPUTER_SEM_III:')
for i, k in enumerate(getattr(gen, 'COMPUTER_SEM_III', {}).keys()):
    if i >= 10:
        break
    print('-', k)
