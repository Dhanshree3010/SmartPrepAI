import sys, pathlib, os, time, multiprocessing

# Load generator module normally
sys.path.insert(0, '.')
from ai_notes import generator as gen

OUT_DIR = pathlib.Path('outputs')
OUT_DIR.mkdir(exist_ok=True)

report = []

# helper to write HTML
def write_html(path: pathlib.Path, title:str, sections: list):
    html = ['<html><head><meta charset="utf-8"><title>', title, '</title>']
    html.append('<style>body{font-family:Arial,Helvetica,sans-serif;padding:30px;background:#f7f9fc;color:#222}h1{color:#3a6fb0}h2{color:#2d598a}pre{white-space:pre-wrap;word-wrap:break-word;background:#fff;padding:12px;border-radius:6px;border:1px solid #e6eef9}</style></head><body>')
    html.append(f'<h1>{title}</h1>')
    for topic, note in sections:
        html.append(f'<h2>{topic}</h2>')
        html.append(f'<pre>{note}</pre>')
    html.append('</body></html>')
    path.write_text('\n'.join(html), encoding='utf-8')

# safe generation using multiprocessing to enforce timeout per topic
def _worker_generate(topic, queue):
    try:
        note = gen.generate_notes(topic)
    except Exception:
        note = gen._build_generic_notes(topic)
    queue.put(note)


def safe_generate(topic, timeout_sec=8):
    queue = multiprocessing.Queue()
    p = multiprocessing.Process(target=_worker_generate, args=(topic, queue))
    p.start()
    p.join(timeout=timeout_sec)
    if p.is_alive():
        p.terminate()
        p.join()
        try:
            return gen._build_generic_notes(topic)
        except Exception:
            return f"Notes for {topic} (failed web fetch and fallback)."
    try:
        if not queue.empty():
            return queue.get_nowait()
    except Exception:
        pass
    return gen._build_generic_notes(topic)

# Collect branch semester dicts from module
branches = [
    ('computer', getattr(gen, 'COMPUTER_SEM_III', {})),
    ('computer_iv', getattr(gen, 'COMPUTER_SEM_IV', {})),
    ('computer_v', getattr(gen, 'COMPUTER_SEM_V', {})),
    ('computer_vi', getattr(gen, 'COMPUTER_SEM_VI', {})),
    ('computer_vii', getattr(gen, 'COMPUTER_SEM_VII', {})),
    ('computer_viii', getattr(gen, 'COMPUTER_SEM_VIII', {})),
    ('it_iii', getattr(gen, 'IT_SEM_III', {})),
    ('it_iv', getattr(gen, 'IT_SEM_IV', {})),
    ('it_v', getattr(gen, 'IT_SEM_V', {})),
    ('it_vi', getattr(gen, 'IT_SEM_VI', {})),
    ('it_vii', getattr(gen, 'IT_SEM_VII', {})),
    ('it_viii', getattr(gen, 'IT_SEM_VIII', {})),
    ('civil_v', getattr(gen, 'CIVIL_SEM_V', {})),
    ('civil_vi', getattr(gen, 'CIVIL_SEM_VI', {})),
    ('civil_vii', getattr(gen, 'CIVIL_SEM_VII', {})),
    ('civil_viii', getattr(gen, 'CIVIL_SEM_VIII', {})),
    ('mech_v', getattr(gen, 'MECH_SEM_V', {})),
    ('mech_vi', getattr(gen, 'MECH_SEM_VI', {})),
    ('mech_vii', getattr(gen, 'MECH_SEM_VII', {})),
    ('mech_viii', getattr(gen, 'MECH_SEM_VIII', {})),
    ('elec_v', getattr(gen, 'ELEC_SEM_V', {})),
    ('elec_vi', getattr(gen, 'ELEC_SEM_VI', {})),
    ('elec_vii', getattr(gen, 'ELEC_SEM_VII', {})),
    ('elec_viii', getattr(gen, 'ELEC_SEM_VIII', {})),
    ('extc_v', getattr(gen, 'EXTC_SEM_V', {})),
    ('extc_vi', getattr(gen, 'EXTC_SEM_VI', {})),
    ('extc_vii', getattr(gen, 'EXTC_SEM_VII', {})),
    ('extc_viii', getattr(gen, 'EXTC_SEM_VIII', {})),
]

# Add final year common if present
final_common = getattr(gen, 'FINAL_YEAR_COMMON', {})

# iterate and generate notes
for key, sem_dict in branches:
    if not sem_dict:
        continue
    title = key.replace('_', ' ').upper()
    sections = []
    count = 0
    for topic in sorted(sem_dict.keys()):
        # generate notes (web enhanced: generate_notes will try web then local)
        try:
            note = safe_generate(topic, timeout_sec=8)
            sections.append((topic.title(), note))
            count += 1
            time.sleep(0.4)
        except Exception as e:
            note = gen._build_generic_notes(topic)
            sections.append((topic.title(), note))
    out_file = OUT_DIR / f"{key}.html"
    write_html(out_file, f"{title} - {count} topics", sections)
    report.append((str(out_file), count))

# final year
if final_common:
    sections = []
    for t in sorted(final_common.keys()):
        sections.append((t.title(), final_common[t]))
    out_file = OUT_DIR / 'final_year_common.html'
    write_html(out_file, 'Final Year - Common Topics', sections)
    report.append((str(out_file), len(sections)))

# summary
print('Batch generation complete. Files created:')
for p,c in report:
    print(p, '->', c, 'topics')
