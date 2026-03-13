from pathlib import Path
import subprocess
import importlib.util
import pathlib

# import generator by path to avoid package import issues
p = pathlib.Path(__file__).resolve().parents[1] / 'ai_notes' / 'generator.py'
spec = importlib.util.spec_from_file_location('genmod', str(p))
generator = importlib.util.module_from_spec(spec)
spec.loader.exec_module(generator)

OUT_DIR = Path("outputs")
OUT_DIR.mkdir(exist_ok=True)

html = generator.export_semester_notes(semester='I') if hasattr(generator, 'export_semester_notes') else None
if not html:
    # build simple HTML including each Year1 Sem I topic
    parts = ["<html><head><meta charset='utf-8'><title>Year1 Semester I Notes</title></head><body>"]
    for k in sorted(generator.YEAR1_SEM_I.keys()):
        parts.append(f"<h2>{k.title()}</h2>")
        parts.append(f"<pre>{generator.YEAR1_SEM_I[k]}</pre>")
    parts.append("</body></html>")
    html = '\n'.join(parts)

out_html = OUT_DIR / 'year1_semesterI.html'
out_html.write_text(html, encoding='utf-8')
print('Wrote', out_html)

# Try to create PDF using wkhtmltopdf if available
try:
    wk = subprocess.run(['wkhtmltopdf', str(out_html), str(OUT_DIR / 'year1_semesterI.pdf')], check=True)
    print('PDF created at', OUT_DIR / 'year1_semesterI.pdf')
except Exception:
    print('wkhtmltopdf not available; HTML saved. Open in browser and print to PDF if you want a PDF.')
