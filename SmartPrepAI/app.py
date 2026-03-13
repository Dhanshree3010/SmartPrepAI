from flask import Flask, render_template, request, redirect, url_for, session
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash
import os
import json
import re
from datetime import datetime
from werkzeug.utils import secure_filename

try:
    from dotenv import load_dotenv
    load_dotenv()
except Exception:
    pass

# Try to import cloud client and configure from environment variable
cloud_available = False
model = None
try:
    import google.generativeai as genai
    from ai_notes import generator as local_generator

    api_key = os.environ.get("GEMINI_API_KEY") or os.environ.get("GRAI_API_KEY")
    if api_key:
        try:
            genai.configure(api_key=api_key)
            model = genai.GenerativeModel("gemini-1.0-pro")
            cloud_available = True
        except Exception:
            model = None
            cloud_available = False
    else:
        cloud_available = False
except Exception:
    from ai_notes import generator as local_generator
    cloud_available = False
    model = None

# ==============================
# APP SETUP
# ==============================

app = Flask(__name__)
app.secret_key = os.environ.get("FLASK_SECRET", "smartprep_secret_key")

# File upload configuration
UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), 'uploads')
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'pdf', 'txt', 'md'}
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = MAX_FILE_SIZE

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def extract_text_from_image(file_storage):
    """Attempt to extract text from an uploaded image using OCR.

    Returns the extracted string (stripped) or None if extraction failed or
    necessary libraries are unavailable. We intentionally keep this simple so
    the app still works without heavy dependencies; OCR is a best-effort
    enhancement.
    """
    try:
        from PIL import Image
        import pytesseract
    except Exception:
        # OCR libraries not installed or unavailable
        print("[DEBUG] OCR dependencies not available")
        return None
    try:
        # Reset file pointer and open image
        file_storage.stream.seek(0)
        img = Image.open(file_storage.stream)
        text = pytesseract.image_to_string(img)
        return text.strip() or None
    except Exception as e:
        print(f"[DEBUG] OCR extraction failed: {e}")
        return None

# ==============================
# DATABASE
# ==============================

def init_db():
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()
    # users table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
    """)
    # notes_history: stores user-generated notes metadata and content
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS notes_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            topic TEXT NOT NULL,
            notes TEXT NOT NULL,
            branch TEXT,
            semester TEXT,
            module TEXT,
            source_urls TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(user_id) REFERENCES users(id)
        )
    """)
    # notes_cache: cache web-fetched notes for topics (to avoid repeated web calls)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS notes_cache (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            topic TEXT NOT NULL UNIQUE,
            notes TEXT NOT NULL,
            source_urls TEXT,
            fetched_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    # topic progress per user
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS topic_progress (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            topic TEXT NOT NULL,
            module TEXT,
            status TEXT DEFAULT 'not_started',
            percent_complete INTEGER DEFAULT 0,
            last_viewed TIMESTAMP,
            FOREIGN KEY(user_id) REFERENCES users(id)
        )
    """)
    # syllabus_notes: stores pre-populated syllabus content for quick lookup
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS syllabus_notes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            topic TEXT NOT NULL UNIQUE,
            content TEXT NOT NULL,
            subject TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    conn.close()

init_db()


def update_topic_progress_entry(topic, module=None, status=None, percent=None):
    """Create or update a progress row for the current user/topic.

    This helper is used internally by routes that know the current user via
    ``session['user']``.  If the user is not logged in or cannot be found in
    the database the function quietly returns without raising.
    ``status`` should be one of ``not_started``, ``in_progress`` or
    ``completed``. ``percent`` may be an integer 0-100; passing ``None`` will
    leave the existing value unchanged (or default to 0 for new rows).
    """
    if "user" not in session:
        return
    try:
        conn = sqlite3.connect("database.db")
        cursor = conn.cursor()
        cursor.execute("SELECT id FROM users WHERE username=?", (session["user"],))
        r = cursor.fetchone()
        if not r:
            return
        user_id = r[0]

        now = datetime.utcnow()
        cursor.execute(
            "SELECT id, status, percent_complete FROM topic_progress "
            "WHERE user_id=? AND topic=?",
            (user_id, topic),
        )
        existing = cursor.fetchone()
        if existing:
            pid, old_status, old_percent = existing
            new_status = status or old_status or "in_progress"
            new_percent = percent if percent is not None else (old_percent or 0)
            cursor.execute(
                "UPDATE topic_progress SET status=?, percent_complete=?, last_viewed=? "
                "WHERE id=?",
                (new_status, new_percent, now, pid),
            )
        else:
            # insert fresh record
            cursor.execute(
                "INSERT INTO topic_progress (user_id, topic, module, status, percent_complete, last_viewed) "
                "VALUES (?, ?, ?, ?, ?, ?)",
                (
                    user_id,
                    topic,
                    module,
                    status or "in_progress",
                    percent or 0,
                    now,
                ),
            )
        conn.commit()
    except Exception as e:
        print(f"[DEBUG] update_topic_progress_entry failed: {e}")
    finally:
        conn.close()


# ==============================
# ROUTES
# ==============================

@app.route("/")
@app.route("/home")
def landing():
    return render_template("home.html")

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"]
        password = generate_password_hash(request.form["password"])

        conn = sqlite3.connect("database.db")
        cursor = conn.cursor()

        try:
            cursor.execute(
                "INSERT INTO users (username, password) VALUES (?, ?)",
                (username, password)
            )
            conn.commit()
            conn.close()
            return redirect(url_for("login"))
        except Exception:
            conn.close()
            return render_template("register.html", error="Username already exists!")

    return render_template("register.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        conn = sqlite3.connect("database.db")
        cursor = conn.cursor()
        cursor.execute("SELECT password FROM users WHERE username=?", (username,))
        user = cursor.fetchone()
        conn.close()

        if user and check_password_hash(user[0], password):
            session["user"] = username
            session["username"] = username
            session.permanent = True
            session.modified = True
            print(f"[DEBUG] Login successful for {username}, redirecting to dashboard")
            return redirect(url_for("dashboard"))
        else:
            print(f"[DEBUG] Login failed for {username}")
            return render_template("login.html", error="Invalid credentials!")

    return render_template("login.html")

@app.route("/dashboard")
def dashboard():
    if "user" not in session:
        return redirect(url_for("login"))
    # Ensure a display-friendly username exists in session
    if "username" not in session:
        session["username"] = session.get("user")
    return render_template("dashboard.html", user=session.get("username"))

@app.route("/progress")
def progress_page():
    if "user" not in session:
        return redirect(url_for("login"))
    # mirror username logic from dashboard for display
    if "username" not in session:
        session["username"] = session.get("user")
    return render_template("progress.html", user=session.get("username"))

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("landing"))


@app.route('/set-profile', methods=['POST'])
def set_profile():
    if 'user' not in session:
        return redirect(url_for('login'))
    branch = request.form.get('branch')
    semester = request.form.get('semester')
    module = request.form.get('module')
    # store in session for UI
    if branch:
        session['branch'] = branch
    if semester:
        session['semester'] = semester
    if module:
        session['module'] = module
    return redirect(url_for('dashboard'))


@app.route('/api/progress')
def api_progress():
    if 'user' not in session:
        return (json.dumps({'error': 'not_authenticated'}), 401)
    try:
        conn = sqlite3.connect('database.db')
        cursor = conn.cursor()
        cursor.execute('SELECT id FROM users WHERE username=?', (session['user'],))
        r = cursor.fetchone()
        if not r:
            conn.close()
            return json.dumps({'error': 'user_not_found'}), 404
        user_id = r[0]
        # summary: total topics generated, last 5 topics, progress entries
        cursor.execute('SELECT COUNT(*) FROM notes_history WHERE user_id=?', (user_id,))
        total_notes = cursor.fetchone()[0]
        cursor.execute('SELECT topic, created_at FROM notes_history WHERE user_id=? ORDER BY created_at DESC LIMIT 5', (user_id,))
        recent = [{'topic': row[0], 'created_at': row[1]} for row in cursor.fetchall()]
        cursor.execute('SELECT topic, status, percent_complete, last_viewed FROM topic_progress WHERE user_id=? ORDER BY last_viewed DESC LIMIT 20', (user_id,))
        prog = [{'topic': r0, 'status': r1, 'percent': r2, 'last_viewed': r3} for (r0, r1, r2, r3) in cursor.fetchall()]
        conn.close()
        return json.dumps({'total_notes': total_notes, 'recent': recent, 'progress': prog})
    except Exception as e:
        return (json.dumps({'error': str(e)}), 500)

# ==============================
# SMART NOTES  
# ==============================

def expand_notes_with_ai(topic: str, base_content: str = ""):
    """Expand brief content into comprehensive student notes using AI.
    
    Tries cloud AI first, falls back to local generator automatically if cloud fails.
    Ensures students always get comprehensive notes regardless of API availability.
    """
    expanded = None
    
    # Try cloud API first for higher quality
    if cloud_available and model:
        try:
            if base_content and len(base_content) > 50:
                # We have extracted content, generate notes based on it
                prompt = f"""Create comprehensive study notes for engineering students based on the following syllabus content:

{base_content}

Topic: {topic}

Generate detailed, structured study notes that cover:
1. DEFINITION & OVERVIEW - Clear explanation of the topic
2. KEY CONCEPTS - Main ideas from the syllabus content
3. DETAILED EXPLANATIONS - Expand on each concept with examples
4. FORMULAS & TECHNICAL DETAILS - Any equations or specifications mentioned
5. APPLICATIONS - Real-world uses and examples
6. IMPORTANT POINTS - Key takeaways and exam tips

Format with clear headers and comprehensive explanations suitable for exam preparation."""
            else:
                # No base content, generate from topic only
                prompt = f"""Create detailed, comprehensive study notes for engineering students on the topic: {topic}

Generate complete notes with these sections:
1. DEFINITION & OVERVIEW - Clear definition with context
2. KEY CONCEPTS - Main ideas and definitions
3. HOW IT WORKS - Step-by-step explanation with examples  
4. FORMULAS & TECHNICAL DETAILS - Important equations and calculations
5. REAL-WORLD APPLICATIONS - At least 3-4 industry examples
6. ADVANTAGES & LIMITATIONS - Pros and cons
7. EXAM TIPS - Common questions and what to study
8. IMPORTANT POINTS TO REMEMBER - Key takeaways as bullet points

Format the output with clear headers and plenty of detail. Make it suitable for students to read and take notes from. Include specific examples and explanations.
Use structured formatting with sections clearly marked."""
            
            resp = model.generate_content(prompt)
            text = resp.text or ""
            
            # Check if response is valid (not an error message)
            if text and "API Key" not in text and "error" not in text.lower() and len(text) > 200:
                print(f"[✓] Cloud expansion succeeded for: {topic}")
                return text
            else:
                print(f"[WARN] Cloud response invalid or too short, using fallback")
        except Exception as e:
            print(f"[WARN] Cloud expansion failed: {e}, using local generator")
    
    # Fallback to local generator
    try:
        local_result = local_generator.generate_notes(topic, syllabus_text=base_content)
        print(f"[✓] Local generator used for: {topic}")
        return local_result
    except Exception as e:
        print(f"[ERROR] Local generator also failed: {e}")
        # Ultimate fallback - return minimal content
        fallback = f"""# {topic}

## Definition
{topic} is an important concept in engineering and technology.

## Key Points
- This is a fundamental topic that every student should understand
- It has multiple applications across different industries
- Understanding it is essential for technical interviews and exams

## How to Study
1. Review the key concepts provided
2. Understand the practical applications
3. Practice solving related problems
4. Check your understanding by explaining concepts to others

## Resources
For comprehensive study materials, try the following:
- Use the 'Browse Topics' feature to find related topics
- Ask questions in the Chat feature
- Generate notes for related topics to deepen understanding
"""
        return fallback


@app.route("/notes", methods=["GET", "POST"])
def notes():
    if "user" not in session:
        return redirect(url_for("login"))

    # allow pre-filling the topic via query string when coming from syllabus
    # browsing.  We don't auto-generate in this GET request to keep the UI
    # familiar, but having the field filled saves a tap for the student.
    if request.method == "GET":
        prefill = request.args.get("topic")
        if prefill:
            # store in session so that notes_display/update logic can see it later
            session["topic"] = prefill.strip()
            session.modified = True

    if request.method == "POST":
        topic = request.form.get("topic", "").strip()
        topic_syllabus = request.form.get("topic_syllabus", "").strip()
        branch = request.form.get("branch", "").strip()
        semester = request.form.get("semester", "").strip()
        module = request.form.get("module", "").strip()
        syllabus_image = request.files.get("syllabus_image")
        
        # Determine the topic to use
        final_topic = topic or topic_syllabus or "General"
        
        # Process image if uploaded
        ocr_text = None
        extracted_content = None
        if syllabus_image and allowed_file(syllabus_image.filename):
            # save copy of the uploaded file (optional debugging/inspection)
            filename = secure_filename(syllabus_image.filename)
            save_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            try:
                syllabus_image.save(save_path)
                print(f"[DEBUG] Uploaded file saved to {save_path}")
            except Exception as e:
                print(f"[DEBUG] Could not save uploaded file: {e}")

            # Try to extract text based on file type
            if filename.lower().endswith(('.png', '.jpg', '.jpeg', '.gif')):
                # Image file - use OCR
                extracted = extract_text_from_image(syllabus_image)
                if extracted and len(extracted.strip()) > 10:  # Minimum meaningful content
                    ocr_text = extracted
                    extracted_content = f"OCR extracted from image '{filename}':\n\n{ocr_text}"
                    print(f"[✓] OCR extracted {len(ocr_text)} characters from image")
                else:
                    print(f"[WARN] OCR failed or produced insufficient text from image")
            elif filename.lower().endswith('.pdf'):
                # PDF file - extract text
                try:
                    import PyPDF2
                    syllabus_image.stream.seek(0)
                    reader = PyPDF2.PdfReader(syllabus_image.stream)
                    pages = []
                    for p in reader.pages:
                        txt = p.extract_text() or ''
                        pages.append(txt)
                    pdf_text = '\n'.join(pages).strip()
                    if pdf_text and len(pdf_text) > 10:
                        ocr_text = pdf_text
                        extracted_content = f"PDF content from '{filename}':\n\n{ocr_text}"
                        print(f"[✓] Extracted {len(ocr_text)} chars from PDF")
                    else:
                        print(f"[WARN] PDF extraction produced insufficient text")
                except Exception as e:
                    print(f"[WARN] PDF text extraction failed: {e}")
            elif filename.lower().endswith(('.txt', '.md')):
                # Text file - read directly
                try:
                    syllabus_image.stream.seek(0)
                    text_content = syllabus_image.stream.read().decode('utf-8', errors='ignore')
                    if text_content and len(text_content.strip()) > 10:
                        ocr_text = text_content
                        extracted_content = f"Text file content from '{filename}':\n\n{ocr_text}"
                        print(f"[✓] Read {len(ocr_text)} chars from text file")
                    else:
                        print(f"[WARN] Text file is empty or too short")
                except Exception as e:
                    print(f"[WARN] Text file reading failed: {e}")

            # final fallback message to user
            if not ocr_text:
                ocr_text = f"[Unable to extract meaningful text from uploaded file: {filename}.\n" \
                           "The file may be corrupted, contain only images without text, or be in an unsupported format.\n" \
                           "Please try uploading a clear image with readable text, a PDF document, or a text file.]"
        
        # Attempt to reuse existing notes from syllabus database if available
        generated_notes = None
        try:
            db_result = search_syllabus_topic(final_topic)
            if db_result:
                # Found in database but expand it with AI for comprehensive notes
                _, db_content, _ = db_result
                base_content = db_content
                print(f"[DEBUG] Found in DB: '{final_topic}', expanding with AI...")
            else:
                # Not in database, use extracted content if available
                base_content = extracted_content if extracted_content else ""
                print(f"[DEBUG] {'Using extracted content' if extracted_content else 'No base content'}, generating comprehensive notes for '{final_topic}'")
            
            # Expand the content with AI
            generated_notes = expand_notes_with_ai(final_topic, base_content)
            print(f"[DEBUG] Generated/expanded notes: {len(generated_notes)} chars")
        except Exception as e:
            print(f"[DEBUG] Generator error: {e}")
            generated_notes = f"Error generating notes: {str(e)}"
        
        # Store notes directly in session (primary storage for current request cycle)
        session["generated_notes"] = generated_notes
        session["topic"] = final_topic
        session["branch"] = branch
        session["semester"] = semester
        session["module"] = module
        session.modified = True
        print(f"[DEBUG] Stored in session: topic={final_topic}, notes_len={len(generated_notes)}")
        
        # Save to database for history/archive (non-critical)
        try:
            conn = sqlite3.connect("database.db")
            cursor = conn.cursor()
            cursor.execute(
                "SELECT id FROM users WHERE username=?",
                (session["user"],)
            )
            user_result = cursor.fetchone()
            if user_result:
                user_id = user_result[0]
                cursor.execute(
                    "INSERT INTO notes_history (user_id, topic, notes, branch, semester, module) VALUES (?, ?, ?, ?, ?, ?)",
                    (user_id, final_topic, generated_notes, branch or None, semester or None, module or None)
                )
                conn.commit()
                print(f"[DEBUG] Also saved to DB for history")
            conn.close()
        except Exception as e:
            print(f"[DEBUG] DB save (optional) failed: {e}")

        # Redirect to display page
        return redirect(url_for("notes_display"))
    
    # GET request: show form
    return render_template("notes.html")


@app.route("/notes-display", methods=["GET", "POST"])
def notes_display():
    if "user" not in session:
        return redirect(url_for("login"))
    
    # Retrieve notes from session (primary source)
    notes = session.get("generated_notes", "")
    topic = session.get("topic", "")
    branch = session.get("branch", "")
    semester = session.get("semester", "")
    module = session.get("module", "")
    
    # update progress entry for this topic (simply viewing counts as activity)
    if topic:
        update_topic_progress_entry(topic, module=module)

    # format notes for display (preserve structure for student note-taking)
    formatted_notes = format_notes(notes) if notes else ""
    print(f"[DEBUG] notes_display: topic={topic}, notes_len={len(notes) if notes else 0}")
    followup_answer = None
    
    if request.method == "POST":
        followup = request.form.get("followup", "").strip()
        if followup:
            try:
                # Try the comprehensive question-answering function first
                followup_answer = local_generator.answer_question(followup)
                print(f"[✓] Used answer_question for followup")
            except:
                try:
                    # Fallback to answer_doubt with context
                    followup_answer = local_generator.answer_doubt(followup, context_notes=notes)
                    print(f"[✓] Used answer_doubt for followup")
                except Exception as e:
                    followup_answer = f"I had trouble answering your question. Please try rephrasing it or asking a different question about the topic."
                    print(f"[WARN] Followup answering failed: {e}")
    
    return render_template("notes_display.html", 
                         topic=topic, 
                         notes=formatted_notes, 
                         raw_notes=notes,
                         followup_answer=followup_answer)

@app.route('/mark-topic', methods=['POST'])
def mark_topic():
    """Simple helper endpoint for dashboard/buttons to update progress.

    Expects a form field ``topic`` and will mark it as completed (100%).
    After updating it redirects back to whichever page the request came from;
    by default the notes_display page will show the confirmation.
    """
    if 'user' not in session:
        return redirect(url_for('login'))
    topic = request.form.get('topic', '').strip()
    if topic:
        update_topic_progress_entry(topic, status='completed', percent=100)
    # redirect back to display page so user sees the button change
    return redirect(request.referrer or url_for('notes_display'))

# ==============================
# SYLLABUS Q&A ENGINE
# ==============================

def search_syllabus_topic(query):
    """Search database for exact or partial topic match.

    If no direct or LIKE-based match is found, perform a keyword-based scan
    over topics (preferably) and then over full content, so that reworded
    questions still return a relevant topic.
    """
    try:
        conn = sqlite3.connect("database.db")
        cursor = conn.cursor()
        
        # Try exact match first
        cursor.execute(
            "SELECT topic, content, subject FROM syllabus_notes WHERE LOWER(topic) = LOWER(?)",
            (query,)
        )
        result = cursor.fetchone()
        
        # If no exact match, try partial match
        if not result:
            cursor.execute(
                "SELECT topic, content, subject FROM syllabus_notes WHERE LOWER(topic) LIKE LOWER(?)",
                (f"%{query}%",)
            )
            result = cursor.fetchone()
        
        # Keyword scan if still not found
        if not result and query.strip():
            keywords = [w for w in re.findall(r"[a-zA-Z0-9]+", query.lower()) if w]
            if keywords:
                cursor.execute("SELECT topic, content, subject FROM syllabus_notes")
                rows = cursor.fetchall()
                # first attempt: all keywords in the topic title
                for t, c, s in rows:
                    if all(k in t.lower() for k in keywords):
                        result = (t, c, s)
                        break
                # second attempt: keywords anywhere in topic+content
                if not result:
                    for t, c, s in rows:
                        combined = (t + " " + (c or "")).lower()
                        if all(k in combined for k in keywords):
                            result = (t, c, s)
                            break
        
        conn.close()
        return result
    except Exception as e:
        print(f"[ERROR] Database search failed: {e}")
        return None

def generate_exam_answer(topic, question=None):
    """Generate exam-level answer using cloud or local generator.

    If cloud is configured but the response contains an API-key or similar
    error, fall back to the local generator instead of returning the error
    text directly to the user.  This keeps the browse‑topics path reliable
    even when the Gemini configuration is missing or invalid.
    """
    # helper to format a plain-text answer consistently
    def _format(text):
        try:
            return format_answer(text)
        except Exception:
            return f"<p>{text}</p>"

    # prefer cloud if available
    if cloud_available and model:
        try:
            prompt = f"""Provide a detailed, university-level exam answer for the following Engineering topic:

Topic: {topic}
{f'Specific question: {question}' if question else ''}

Format the answer with:
- Definition
- Explanation
- Working Principle
- Examples
- Applications
- Advantages and Disadvantages
- Real-world Use Cases

Keep it concise but comprehensive, suitable for engineering exams."""
            resp = model.generate_content(prompt)
            text = resp.text or ''
            # check for common failure indicators
            if 'API Key' in text or 'error' in text.lower():
                # log and fall back
                print(f"[WARN] cloud generation failed, falling back: {text[:200]}")
                raise RuntimeError("cloud generation returned error")
            return _format(text)
        except Exception as e:
            # either network/exception or explicit error above; fall back
            try:
                answer = local_generator.generate_notes(topic)
                return _format(answer)
            except Exception as e2:
                print(f"[ERROR] Local fallback also failed: {e2}")
                return f"<p>Error generating answer: {e}</p>"
    else:
        # cloud not configured, use local generator
        try:
            answer = local_generator.generate_notes(topic)
            return _format(answer)
        except Exception as e:
            print(f"[ERROR] Local generator failed: {e}")
            return f"<p>Error generating answer: {e}</p>"

def format_answer(answer_text):
    """Convert plain text answer into formatted HTML with sections and normal
    paragraphs.  In addition to section headers, this helper now detects lines
    that look like bullet points or numbered list items and treats them as
    sentences (removing the dash/number and joining into the current paragraph)
    so that the final output reads as well-formed prose rather than a series of
    keypoints.
    """
    html_output = ""
    lines = answer_text.split('\n')
    
    section_keywords = ['Definition', 'Explanation', 'Working Principle', 'Examples',
                       'Applications', 'Advantages', 'Disadvantages', 
                       'Real-world Use Cases']
    current_para = ""
    current_label = None
    
    def flush_paragraph():
        nonlocal html_output, current_para, current_label
        if current_para:
            if current_label:
                html_output += f"<p><strong>{current_label}:</strong> {current_para.strip()}</p>\n"
            else:
                html_output += f"<p>{current_para.strip()}</p>\n"
        current_para = ""
        current_label = None
    
    for line in lines:
        stripped = line.strip()
        if not stripped:
            flush_paragraph()
            continue

        # bullet or numbered list handling -> convert to sentence
        if re.match(r'^[-•*]\s+', stripped) or re.match(r'^\d+[\.)]\s+', stripped):
            # remove leading markers
            sentence = re.sub(r'^([-•*]|\d+[\.)])\s*', '', stripped)
            if sentence and sentence[-1] not in '.?!':
                sentence += '.'
            current_para += sentence + ' '
            continue

        # check if line starts with a section keyword
        matched = False
        for keyword in section_keywords:
            if stripped.lower().startswith(keyword.lower() + ':'):
                flush_paragraph()
                current_label = keyword
                current_para = stripped[len(keyword) + 1:].strip() + " "
                matched = True
                break
        if matched:
            continue

        current_para += stripped + " "
    flush_paragraph()
    return html_output

def format_notes(notes_text):
    """Convert notes into formatted HTML preserving structure for student note-taking.
    Keeps bold headers, bullet points, numbered lists, and organized sections.
    Enhanced to handle comprehensive formatted content.
    """
    html_output = ""
    lines = notes_text.split('\n')
    in_list = False
    in_code_block = False
    
    for line in lines:
        stripped = line.strip()
        
        if not stripped:
            if in_list:
                html_output += "</ul>\n"
                in_list = False
            html_output += "<br/>\n"
            continue
        
        # Code blocks (```  markers)
        if stripped.startswith('```'):
            in_code_block = not in_code_block
            if in_code_block:
                html_output += "<pre style='background: #f5f5f5; padding: 15px; border-radius: 8px; overflow-x: auto;'>\n"
            else:
                html_output += "</pre>\n"
            continue
        
        if in_code_block:
            html_output += line + "\n"
            continue
        
        # Header lines (starting with # symbols)
        if stripped.startswith('#'):
            if in_list:
                html_output += "</ul>\n"
                in_list = False
            level = len(stripped) - len(stripped.lstrip('#'))
            header_text = stripped.lstrip('#').strip()
            tag = f'h{min(level + 2, 6)}'
            html_output += f"<{tag} style='color: #667eea; margin-top: 25px; margin-bottom: 15px; border-bottom: 2px solid #667eea; padding-bottom: 10px;'>{header_text}</{tag}>\n"
            continue
        
        # Bullet points and numbered lists
        if re.match(r'^[-•*]\s+', stripped) or re.match(r'^\d+[\.)]\s+', stripped):
            if not in_list:
                html_output += "<ul style='margin: 15px 0 15px 30px; line-height: 1.8;'>\n"
                in_list = True
            # Extract list item content
            item_text = re.sub(r'^([-•*]|\d+[\.)]\s*)', '', stripped)
            html_output += f"<li style='margin: 8px 0;'>{item_text}</li>\n"
            continue
        
        # Regular text
        if in_list:
            html_output += "</ul>\n"
            in_list = False
        
        # Bold section labels (text followed by colon)
        if re.match(r'^[A-Z][A-Za-z\s]+:', stripped) or re.match(r'^\*\*.*?\*\*:', stripped):
            label_match = re.match(r'^([^:]+):\s*(.*)', stripped)
            if label_match:
                label = label_match.group(1).strip().replace('**', '')
                content = label_match.group(2)
                if content:
                    html_output += f"<p style='margin: 12px 0; line-height: 1.7;'><strong style='color: #667eea;'>{label}:</strong> {content}</p>\n"
                else:
                    html_output += f"<p style='margin: 12px 0;'><strong style='color: #667eea;'>{label}:</strong></p>\n"
            else:
                html_output += f"<p style='margin: 12px 0; line-height: 1.7;'>{stripped}</p>\n"
            continue
        
        # Regular paragraphs with better spacing
        html_output += f"<p style='margin: 12px 0; line-height: 1.7;'>{stripped}</p>\n"
    
    if in_list:
        html_output += "</ul>\n"
    
    if in_code_block:
        html_output += "</pre>\n"
    
    # Wrap in a proper container with styling
    styled_output = f"""
    <div style='background: white; padding: 25px; border-radius: 12px; line-height: 1.8; color: #333; font-size: 15px;'>
        {html_output}
    </div>
    """
    
    return styled_output

@app.route("/syllabus-ask", methods=["GET", "POST"])
def syllabus_ask():
    """Main Q&A endpoint: search DB first, then generate if needed."""
    if "user" not in session:
        return redirect(url_for("login"))
    
    answer = None
    found_in_db = False
    topic_queried = None
    subject = None
    
    if request.method == "POST":
        question = request.form.get("question", "").strip()
        
        if question:
            topic_queried = question
            
            # Step 1: Search syllabus database
            db_result = search_syllabus_topic(question)
            
            if db_result:
                # Found in database
                topic, content, subject = db_result
                answer = format_answer(content)
                found_in_db = True
                print(f"[✓] Found in DB: {topic} ({subject})")
            else:
                # Not in database, generate exam-level answer
                answer = generate_exam_answer(question)
                found_in_db = False
                print(f"[✓] Generated answer for: {question}")
            
            # update progress (asking a question counts as engaging with topic)
            if topic_queried:
                update_topic_progress_entry(topic_queried)

            # Save query to history
            try:
                conn = sqlite3.connect("database.db")
                cursor = conn.cursor()
                cursor.execute(
                    "SELECT id FROM users WHERE username=?",
                    (session["user"],)
                )
                user_result = cursor.fetchone()
                if user_result:
                    user_id = user_result[0]
                    source = "database" if found_in_db else "generated"
                    cursor.execute(
                        "INSERT INTO notes_history (user_id, topic, notes, module) VALUES (?, ?, ?, ?)",
                        (user_id, question, answer, source)
                    )
                    conn.commit()
                conn.close()
            except Exception as e:
                print(f"[DEBUG] History save failed: {e}")
    
    return render_template("syllabus_ask.html", 
                         question=topic_queried,
                         answer=answer,
                         found_in_db=found_in_db,
                         subject=subject)

@app.route("/api/syllabus-search")
def api_syllabus_search():
    """API endpoint for AJAX search requests."""
    query = request.args.get("q", "").strip()
    
    if not query or len(query) < 2:
        return json.dumps({"error": "Query too short"}), 400
    
    try:
        conn = sqlite3.connect("database.db")
        cursor = conn.cursor()
        
        # Fuzzy search
        cursor.execute(
            "SELECT DISTINCT topic, subject FROM syllabus_notes WHERE LOWER(topic) LIKE LOWER(?) LIMIT 10",
            (f"%{query}%",)
        )
        results = [{"topic": row[0], "subject": row[1]} for row in cursor.fetchall()]
        conn.close()
        
        return json.dumps({"results": results})
    except Exception as e:
        return json.dumps({"error": str(e)}), 500

@app.route("/syllabus-topics")
def syllabus_topics():
    """Display all syllabus topics organized by subject."""
    if "user" not in session:
        return redirect(url_for("login"))
    
    try:
        conn = sqlite3.connect("database.db")
        cursor = conn.cursor()
        
        # Get all topics grouped by subject
        cursor.execute(
            "SELECT subject, COUNT(*) as count FROM syllabus_notes GROUP BY subject ORDER BY subject"
        )
        subjects = cursor.fetchall()
        
        # Get topics per subject
        topics_by_subject = {}
        for subject, _ in subjects:
            cursor.execute(
                "SELECT topic FROM syllabus_notes WHERE subject = ? ORDER BY topic",
                (subject,)
            )
            topics_by_subject[subject] = [row[0] for row in cursor.fetchall()]
        
        conn.close()
        return render_template("syllabus_topics.html", 
                             topics_by_subject=topics_by_subject)
    except Exception as e:
        print(f"[ERROR] Topics retrieval failed: {e}")
        return render_template("syllabus_topics.html", 
                             topics_by_subject={},
                             error=str(e))

@app.route("/chats")
def chats_redirect():
    """Legacy route redirect from /chats to /chat."""
    return redirect(url_for("chat"))

@app.route("/syllabus_ask")
def syllabus_ask_redirect():
    """Legacy route redirect from /syllabus_ask to /syllabus-ask."""
    return redirect(url_for("syllabus_ask"))

@app.route("/chat", methods=["GET", "POST"])
def chat():
    """Chat with AI interface - provides detailed answers to student questions."""
    if "user" not in session:
        return redirect(url_for("login"))
    
    chat_history = []
    
    # Handle clear chat request
    if request.args.get("clear") == "1":
        # Clear any stored chat history if needed (currently session-based)
        session.pop("chat_history", None)
        return redirect(url_for("chat"))
    
    # Load chat history from session if available
    if "chat_history" in session:
        chat_history = session["chat_history"]
    
    if request.method == "POST":
        user_message = request.form.get("message", "").strip()
        if user_message:
            chat_history.append(("user", user_message))
            
            ai_response = None
            
            # IMPROVED STRATEGY: Try cloud first for quality, then local Q&A engine
            
            # Try cloud AI first - with better prompt for comprehensive answers
            if cloud_available and model:
                try:
                    detailed_prompt = f"""You are SmartPrep AI, an expert educational assistant for engineering students.
The student asked: {user_message}

Provide a COMPREHENSIVE, DETAILED answer that fully addresses their question:
- Start with a clear definition or overview
- Explain how it works (step-by-step if applicable)
- Give real-world examples and applications
- Mention advantages/disadvantages if relevant
- Make it suitable for exam preparation
- Use 4-5 substantial paragraphs minimum
- Use clear formatting with lists or headers
- Assume the student is learning this concept

IMPORTANT: Give thorough, educational answers - NOT short or superficial responses."""
                    
                    resp = model.generate_content(detailed_prompt)
                    text = resp.text or ""
                    
                    # Check for valid response (sufficient length, no errors)
                    if text and "API Key" not in text and "error" not in text.lower() and len(text) > 300:
                        ai_response = text
                        print(f"[✓] Cloud API provided detailed answer")
                    else:
                        print(f"[WARN] Cloud response insufficient, using local Q&A")
                except Exception as e:
                    print(f"[WARN] Cloud API failed: {e}")
            
            # NEW APPROACH: Use dedicated question-answering function
            if not ai_response:
                try:
                    ai_response = local_generator.answer_question(user_message)
                    print(f"[✓] Local Q&A engine used")
                except Exception as e:
                    print(f"[WARN] Local Q&A failed: {e}")
                    # Try the older fallback as last resort
                    try:
                        ai_response = local_generator.answer_doubt(user_message)
                        print(f"[✓] Fallback doubt answering used")
                    except Exception as e2:
                        print(f"[ERROR] All methods failed: {e2}")
                        ai_response = (
                            f"I apologize, I had trouble processing your question about '{user_message}'.\n\n"
                            f"**Please try:**\n"
                            f"1. Rephrasing your question more specifically\n"
                            f"2. Asking about a particular technical concept or topic\n"
                            f"3. Going to 'Generate Notes' for comprehensive study materials\n"
                            f"4. Browsing topics for more information\n\n"
                            f"Feel free to ask again with a different question!"
                        )
            
            if ai_response:
                chat_history.append(("ai", ai_response))
    
    # Store chat history in session
    session["chat_history"] = chat_history
    
    return render_template("chats.html", chat_history=chat_history, user=session.get("username"))


# ==============================
# RUN
# ==============================

if __name__ == "__main__":
    app.run(debug=True)
