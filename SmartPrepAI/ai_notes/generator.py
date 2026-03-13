"""Compact local notes generator with semester topic list.

Provides `SEMESTER_TOPICS` (common engineering/CS subjects) and a short
`generate_notes(topic, syllabus_text=None)` that returns structured notes.
Tries web sources first, then falls back to local templates.
"""

from typing import Optional
import re
import urllib.request
import urllib.error
import json
import time
import os

# import all branch templates (8 semesters for all branches)
try:
    from .all_branches_templates import (
        COMPUTER_SEM_III, COMPUTER_SEM_IV, COMPUTER_SEM_V, COMPUTER_SEM_VI,
        COMPUTER_SEM_VII, COMPUTER_SEM_VIII,
        IT_SEM_III, IT_SEM_IV, IT_SEM_V, IT_SEM_VI, IT_SEM_VII, IT_SEM_VIII,
        CIVIL_SEM_V, CIVIL_SEM_VI, CIVIL_SEM_VII, CIVIL_SEM_VIII,
        MECH_SEM_V, MECH_SEM_VI, MECH_SEM_VII, MECH_SEM_VIII,
        ELEC_SEM_V, ELEC_SEM_VI, ELEC_SEM_VII, ELEC_SEM_VIII,
        EXTC_SEM_V, EXTC_SEM_VI, EXTC_SEM_VII, EXTC_SEM_VIII,
        FINAL_YEAR_COMMON
    )
    BRANCH_TEMPLATES_AVAILABLE = True
except (ImportError, ModuleNotFoundError):
    try:
        # fallback: try absolute import
        from ai_notes.all_branches_templates import (
            COMPUTER_SEM_III, COMPUTER_SEM_IV, COMPUTER_SEM_V, COMPUTER_SEM_VI,
            COMPUTER_SEM_VII, COMPUTER_SEM_VIII,
            IT_SEM_III, IT_SEM_IV, IT_SEM_V, IT_SEM_VI, IT_SEM_VII, IT_SEM_VIII,
            CIVIL_SEM_V, CIVIL_SEM_VI, CIVIL_SEM_VII, CIVIL_SEM_VIII,
            MECH_SEM_V, MECH_SEM_VI, MECH_SEM_VII, MECH_SEM_VIII,
            ELEC_SEM_V, ELEC_SEM_VI, ELEC_SEM_VII, ELEC_SEM_VIII,
            EXTC_SEM_V, EXTC_SEM_VI, EXTC_SEM_VII, EXTC_SEM_VIII,
            FINAL_YEAR_COMMON
        )
        BRANCH_TEMPLATES_AVAILABLE = True
    except (ImportError, ModuleNotFoundError):
        BRANCH_TEMPLATES_AVAILABLE = False
        # fallback empty dicts
        COMPUTER_SEM_III = COMPUTER_SEM_IV = COMPUTER_SEM_V = COMPUTER_SEM_VI = {}
        COMPUTER_SEM_VII = COMPUTER_SEM_VIII = {}
        IT_SEM_III = IT_SEM_IV = IT_SEM_V = IT_SEM_VI = IT_SEM_VII = IT_SEM_VIII = {}
        CIVIL_SEM_V = CIVIL_SEM_VI = CIVIL_SEM_VII = CIVIL_SEM_VIII = {}
        MECH_SEM_V = MECH_SEM_VI = MECH_SEM_VII = MECH_SEM_VIII = {}
        ELEC_SEM_V = ELEC_SEM_VI = ELEC_SEM_VII = ELEC_SEM_VIII = {}
        EXTC_SEM_V = EXTC_SEM_VI = EXTC_SEM_VII = EXTC_SEM_VIII = {}
        FINAL_YEAR_COMMON = {}

# A concise list of semester subjects/topics commonly taught in engineering/CS
SEMESTER_TOPICS = [
    "thermodynamics",
    "fluid mechanics",
    "strength of materials",
    "control systems",
    "signals and systems",
    "power systems",
    "data structures",
    "algorithms",
    "digital electronics",
    "microprocessors",
    "operating systems",
    "computer networks",
    "database systems",
    "software engineering",
    "computer architecture",
    "embedded systems",
    "cryptography",
    "mobile computing",
    "machine learning",
    "information security",
    "communication systems",
]


# Year-1 (First Year / FE) detailed templates for Semester I & II
YEAR1_SEM_I = {
    "calculus": (
        "📘 Definition & Overview:\n"
        "Calculus studies change and motion. Differentiation finds instantaneous rates of change, "
        "while limits and continuity formalize function behavior near points.\n\n"
        "🔹 Key Concepts & Formulas:\n"
        "- Limit: lim_{x→a} f(x) = L; continuity: lim f = f(a).\n"
        "- Derivative: f'(x)=lim_{h→0} (f(x+h)-f(x))/h.\n"
        "- Common rules: power, product, quotient, chain rule.\n\n"
        "🔹 Worked Example:\n"
        "- Differentiate f(x)=x^3 sin x: f'=3x^2 sin x + x^3 cos x.\n\n"
        "🔹 Exam Tips:\n"
        "- Practice limits, derivative rules, and applications like maxima/minima.\n"
    ),
    "matrices": (
        "📘 Overview:\n"
        "Matrices represent linear mappings and systems of linear equations. Determinant indicates invertibility.\n\n"
        "🔹 Key Techniques:\n"
        "- Row reduction (Gaussian elimination), inverse via adjoint or row ops, Cramer's rule.\n"
        "- Eigenvalues/eigenvectors: solve (A-λI)x=0.\n\n"
        "🔹 Worked Example:\n"
        "- Solve 2x+3y=5, x- y=1 via matrix inversion or elimination.\n"
    ),
    "complex numbers": (
        "📘 Overview:\n"
        "Complex numbers z = x + i y combine real and imaginary parts; polar form r e^{iθ} useful for multiplication and roots.\n\n"
        "🔹 Key Tools:\n"
        "- Modulus |z|=√(x^2+y^2), conjugate z̄ = x - i y, De Moivre's theorem for powers/roots.\n"
    ),
    "partial differentiation": (
        "📘 Overview:\n"
        "- Partial derivatives ∂f/∂x handle functions of several variables; useful for gradients and optimization with constraints.\n\n"
        "🔹 Methods:\n"
        "- Hold other variables constant, use chain rule for composite functions, find stationary points via gradient=0.\n"
    ),
    "series & applications": (
        "📘 Overview:\n"
        "- Series (Taylor, Maclaurin) approximate functions; tests (convergence) determine validity.\n\n"
        "🔹 Application:\n"
        "- Expand e^x, sin x for approximations; use series for solving differential equations.\n"
    ),

    "waves & thermodynamics": (
        "📘 Overview:\n"
        "- Waves carry energy; thermodynamics studies heat/work and energy conservation.\n\n"
        "🔹 Key Laws:\n"
        "- First law: ΔE = Q - W. Second law: entropy increases; Carnot efficiency η=1-Tc/Th.\n"
    ),
    "oscillations": (
        "📘 Overview:\n"
        "- Oscillatory motion includes SHM (x'' + ω^2 x = 0), with period T=2π/ω. Damping and forcing modify solutions.\n"
    ),
    "modern physics basics": (
        "📘 Overview:\n"
        "- Essentials: photoelectric effect, quantum basics, atomic models and wave-particle duality.\n"
    ),
    "optics": (
        "📘 Overview:\n"
        "- Geometrical optics: reflection/refraction (Snell's law). Wave optics: interference, diffraction.\n"
    ),

    "chemical bonding": (
        "📘 Overview:\n"
        "- Ionic, covalent, metallic bonding types; valence electrons and bond polarity.\n"
    ),
    "electrochemistry": (
        "📘 Overview:\n"
        "- Redox reactions, galvanic cells, Nernst equation to compute cell potentials.\n"
    ),
    "organic chemistry basics": (
        "📘 Overview:\n"
        "- Functional groups (alkanes, alkenes, alcohols), basic reaction mechanisms (substitution, elimination).\n"
    ),
    "polymers": (
        "📘 Overview:\n"
        "- Polymerization types (addition, condensation), properties and applications of common polymers.\n"
    ),

    "dc circuits": (
        "📘 Overview:\n"
        "- DC circuits: Ohm's law V=IR, series/parallel combinations, Kirchhoff's laws for network analysis.\n"
    ),
    "ac fundamentals": (
        "📘 Overview:\n"
        "- AC waveforms, RMS values, phasors, reactance of inductors/capacitors, resonance.\n"
    ),
    "semiconductor devices": (
        "📘 Overview:\n"
        "- Semiconductors: doping, p-n junction formation, carrier conduction basics.\n"
    ),
    "diodes & transistors": (
        "📘 Overview:\n"
        "- Diode I-V characteristic, rectification; transistor operation (BJT, MOSFET) for amplification and switching.\n"
    ),

    "force systems": (
        "📘 Overview:\n"
        "- Vector representation of forces, resultant, moment, and free-body diagrams for equilibrium problems.\n"
    ),
    "equilibrium concepts": (
        "📘 Overview:\n"
        "- Static equilibrium: ΣF=0 and ΣM=0; use to solve supports/reactions in structures.\n"
    ),
    "technical drawing": (
        "📘 Overview:\n"
        "- Orthographic projection, dimensioning, sectional views and visualization standards.\n"
    ),
    "workshop tools & safety": (
        "📘 Overview:\n"
        "- Common workshop tools, safety practices, PPE, and machining basics.\n"
    ),
}

YEAR1_SEM_II = {
    "differential equations": (
        "📘 Overview:\n"
        "- Ordinary differential equations: first and second order linear ODEs, methods of solution (separable, integrating factor), and applications.\n"
    ),
    "fourier series": (
        "📘 Overview:\n"
        "- Represent periodic functions as sums of sines and cosines; compute Fourier coefficients and use in PDE solutions.\n"
    ),
    "numerical methods": (
        "📘 Overview:\n"
        "- Root finding, numerical integration, interpolation and numerical ODE solvers; error analysis and stability.\n"
    ),
    "laplace transforms": (
        "📘 Overview:\n"
        "- Laplace transform converts time-domain ODEs to algebraic equations; use tables and inverse transforms for solutions.\n"
    ),
    "electricity & magnetism": (
        "📘 Overview:\n"
        "- Coulomb's law, Gauss's law, Ampere's law, Maxwell's extensions; fields, flux, and boundary conditions.\n"
    ),
    "semiconductor physics": (
        "📘 Overview:\n"
        "- Carrier concentration, drift/diffusion, intrinsic/extrinsic semiconductors, and PN junction basics.\n"
    ),
    "measurements & instrumentation": (
        "📘 Overview:\n"
        "- Sensors, transducers, signal conditioning, error sources, calibration, and data acquisition basics.\n"
    ),
    "water technology": (
        "📘 Overview:\n"
        "- Treatment processes, properties of water, purification and standards for potable water.\n"
    ),
    "corrosion": (
        "📘 Overview:\n"
        "- Electrochemical corrosion mechanisms, prevention methods (coatings, cathodic protection).\n"
    ),
    "phase rule": (
        "📘 Overview:\n"
        "- Gibbs phase rule: F=C-P+2, applied to phase equilibria and binary diagrams.\n"
    ),
    "industrial chemistry": (
        "📘 Overview:\n"
        "- Chemical processes at industrial scale, catalysis, process flows and safety considerations.\n"
    ),
    "c programming": (
        "📘 Overview:\n"
        "- Basics of C: data types, pointers, memory, functions, and simple file I/O examples.\n"
    ),
    "orthographic projection": (
        "📘 Overview:\n"
        "- Principles of orthographic projection, first/third angle, dimensioning and visualization.\n"
    ),
}


def _fetch_wikipedia_content(topic: str) -> Optional[str]:
    """Fetch Wikipedia summary for a topic (non-blocking with timeout)."""
    try:
        topic_encoded = topic.replace(" ", "%20")
        search_url = f"https://en.wikipedia.org/w/api.php?action=query&list=search&srsearch={topic_encoded}&format=json&srlimit=1"
        
        req = urllib.request.Request(search_url, headers={'User-Agent': 'SmartPrepAI/1.0'})
        with urllib.request.urlopen(req, timeout=3) as response:
            data = json.loads(response.read().decode())
            if data.get('query', {}).get('search'):
                page_title = data['query']['search'][0]['title']
                # Get page extract
                extract_url = f"https://en.wikipedia.org/w/api.php?action=query&titles={page_title.replace(' ', '%20')}&prop=extracts&exintro&explaintext&format=json"
                with urllib.request.urlopen(urllib.request.Request(extract_url, headers={'User-Agent': 'SmartPrepAI/1.0'}), timeout=3) as extract_response:
                    extract_data = json.loads(extract_response.read().decode())
                    pages = extract_data.get('query', {}).get('pages', {})
                    for page in pages.values():
                        if 'extract' in page:
                            content = page['extract'][:2000]  # First 2000 chars
                            if content.strip():
                                return content
    except (urllib.error.URLError, urllib.error.HTTPError, json.JSONDecodeError, Exception):
        pass
    return None


def _fetch_duckduckgo(topic: str) -> Optional[tuple]:
    """Try DuckDuckGo Instant Answer API as a fallback. Returns (text, url) or None."""
    try:
        query = urllib.parse.quote(topic)
        url = f"https://api.duckduckgo.com/?q={query}&format=json&no_html=1&skip_disambig=1"
        req = urllib.request.Request(url, headers={'User-Agent': 'SmartPrepAI/1.0'})
        with urllib.request.urlopen(req, timeout=4) as resp:
            data = json.loads(resp.read().decode())
            abstract = data.get('AbstractText') or ''
            if abstract and abstract.strip():
                source = data.get('AbstractURL') or f"https://duckduckgo.com/?q={query}"
                return (abstract.strip(), source)
            # try related topics
            related = data.get('RelatedTopics', [])
            for item in related:
                if isinstance(item, dict):
                    txt = item.get('Text') or ''
                    if txt and len(txt) > 80:
                        href = item.get('FirstURL') or f"https://duckduckgo.com/?q={query}"
                        return (txt.strip(), href)
    except Exception:
        pass
    return None


def _fetch_web_content(topic: str) -> tuple:
    """Try multiple web sources and return (content, [sources])."""
    sources = []
    # Wikipedia first
    try:
        wiki = _fetch_wikipedia_content(topic)
        if wiki and len(wiki) > 100:
            sources.append('https://en.wikipedia.org')
            return (wiki, sources)
    except Exception:
        pass

    # DuckDuckGo fallback
    try:
        dd = _fetch_duckduckgo(topic)
        if dd:
            txt, url = dd
            sources.append(url)
            return (txt, sources)
    except Exception:
        pass

    return (None, [])


def _structure_web_notes(topic: str, web_content: str, local_template: str = None, sources: list = None) -> str:
    """Structure web content into comprehensive, exam-focused engineering notes."""
    notes = f"# {topic.upper()}\n\n"
    
    # ============ DEFINITION & OVERVIEW ============
    notes += "📘 DEFINITION & OVERVIEW\n"
    notes += f"{web_content.strip()}\n"
    
    # ============ KEY POINTS (Comprehensive Topic Mapping) ============
    topic_lower = topic.lower()
    key_points = []
    
    # ===== CRYPTOGRAPHY & SECURITY =====
    if any(k in topic_lower for k in ("cipher", "cryptography", "encryption", "aes", "des")):
        key_points = [
            "Symmetric vs Asymmetric: Cipher uses same key for encrypt/decrypt (symmetric)",
            "Block Size: Fixed-size input blocks (typically 128 bits for modern ciphers)",
            "Key Size: Determines security strength; AES uses 128, 192, or 256-bit keys",
            "Modes of Operation: ECB, CBC, CTR, GCM transform cipher to handle variable lengths",
            "Security Strength: Measured in bits; AES-256 provides 256-bit security level",
            "Avalanche Effect: Small plaintext change produces completely different ciphertext"
        ]
    elif any(k in topic_lower for k in ("hash", "cryptographic", "md5", "sha", "digest")):
        key_points = [
            "One-Way Function: Infeasible to reverse hash back to original message",
            "Fixed Output: All inputs map to same-size hash (SHA-256 → 256 bits)",
            "Collision Resistance: Nearly impossible to find two inputs with same output",
            "Deterministic: Same input always produces same output",
            "Avalanche: Single bit change in input completely changes output",
            "Applications: Password storage, digital signatures, data integrity verification"
        ]
    
    # ===== SYSTEMS & COMPILERS =====
    elif any(k in topic_lower for k in ("assembler", "assembly", "machine code", "instruction", "mnemonics")):
        key_points = [
            "Low-Level Programming: Direct access to CPU registers and memory",
            "One-to-One Mapping: Most assembly instructions map to single machine instructions",
            "Architecture-Specific: Assembly varies by processor (x86, ARM, MIPS, RISC)",
            "Performance: Maximum control and efficiency; minimal overhead",
            "Mnemonics: Human-readable instruction names (MOV, ADD, JMP, PUSH, POP)",
            "Use Cases: OS kernels, bootloaders, performance-critical code, firmware"
        ]
    elif any(k in topic_lower for k in ("loader", "linker", "link editor", "linking")):
        key_points = [
            "Compilation Pipeline: Source → Compiler → Object Files → Linker → Executable",
            "Linking Process: Combines object files, libraries, and resolves external references",
            "Symbol Resolution: Matches undefined symbols in one file with definitions in others",
            "Address Binding: Assigns final memory addresses to code and data",
            "Relocation: Adjusts references when modules are placed at different addresses",
            "Libraries: Static (copied into executable) vs Dynamic (linked at runtime)"
        ]
    elif any(k in topic_lower for k in ("macro processor", "preprocessor")):
        key_points = [
            "Text Substitution: Replaces macro calls with expanded text",
            "Conditional Compilation: #if, #ifdef, #ifndef control code compilation",
            "File Inclusion: #include embeds other source files at compile time",
            "Symbol Definition: #define creates constants and macro functions",
            "Processing Stages: Runs before compilation; produces modified source",
            "Common Use: Code generation, conditional features, platform-specific code"
        ]
    
    # ===== MOBILE & NETWORKING =====
    elif any(k in topic_lower for k in ("mobile computing", "mobile app", "wireless", "iot")):
        key_points = [
            "Portability: Computing devices transportable during normal operation",
            "Wireless Communication: Radio/cellular transmission instead of wired networks",
            "Battery Constraints: Power efficiency is critical design factor",
            "Mobile Hardware: Smartphones, tablets, wearables with limited processing power",
            "Mobile Software: Optimized for touch input, connectivity changes, resource limits",
            "Challenges: Latency, bandwidth limits, security, intermittent connectivity"
        ]
    elif any(k in topic_lower for k in ("mobile networking", "cellular", "4g", "5g", "lte")):
        key_points = [
            "Cellular Architecture: Base stations, cell sites, mobile switching centers",
            "Spectrum: Licensed/unlicensed radio frequencies for mobile communication",
            "Standards: GSM (2G), UMTS (3G), LTE (4G), 5G (latest generation)",
            "Handoff: Seamless transfer between cell sites as device moves",
            "Quality of Service (QoS): Bandwidth, latency, packet loss prioritization",
            "Network Types: Mobile operator (carrier) networks vs private/enterprise networks"
        ]
    
    # ===== COMPUTER NETWORKS =====
    elif any(k in topic_lower for k in ("network", "tcp", "ip", "routing", "switching", "protocol")):
        key_points = [
            "OSI Model: 7 layers (Physical, Data Link, Network, Transport, Session, Presentation, Application)",
            "TCP/IP Stack: Internet layer (IP), Transport layer (TCP/UDP), Application layer (HTTP, HTTPS)",
            "Routing: Forwarding packets between networks using routing tables and algorithms",
            "Switching: Forwarding frames between devices on same network (MAC addresses)",
            "Protocols: Standards for communication (Ethernet, IP, TCP, UDP, HTTP, HTTPS, DNS, DHCP)",
            "Subnetting: Dividing IP address space into logical subnetworks with subnet masks"
        ]
    
    # ===== OPERATING SYSTEMS =====
    elif any(k in topic_lower for k in ("operating system", "process", "thread", "scheduling", "memory management", "virtual memory")):
        key_points = [
            "Processes: Isolated program instances with separate memory and resources",
            "Threads: Lightweight execution units sharing same process memory",
            "Scheduling: Algorithm determines which process/thread runs on CPU",
            "Virtual Memory: Maps logical addresses to physical memory, enables memory overcommit",
            "Paging/Segmentation: Memory organization techniques (pages are fixed, segments variable)",
            "Synchronization: Mechanisms (mutex, semaphore) prevent race conditions"
        ]
    
    # ===== DATA STRUCTURES & ALGORITHMS =====
    elif any(k in topic_lower for k in ("data structure", "algorithm", "tree", "graph", "sort", "search", "hash")):
        key_points = [
            "Time Complexity: Big-O notation describes algorithm performance (O(1), O(n), O(n²), O(log n))",
            "Space Complexity: Memory used by algorithm relative to input size",
            "Arrays: Fixed-size, contiguous memory; O(1) access, O(n) insertion/deletion",
            "Linked Lists: Dynamic size, scattered memory; O(n) access, O(1) insertion/deletion",
            "Trees: Hierarchical structure (Binary, AVL, Red-Black); O(log n) average operations",
            "Graphs: Nodes and edges; traversal (BFS, DFS), shortest path (Dijkstra, Bellman-Ford)"
        ]
    
    # ===== DATABASE SYSTEMS =====
    elif any(k in topic_lower for k in ("database", "sql", "nosql", "relational", "query", "transaction")):
        key_points = [
            "ACID Properties: Atomicity (all-or-nothing), Consistency, Isolation, Durability",
            "Normalization: Reducing redundancy and dependency in relational databases (1NF-3NF)",
            "Indexes: Structures (B-trees, hash) for fast data retrieval",
            "Query Optimization: Choosing efficient execution plans for SQL queries",
            "Transactions: Sequence of operations treated as single atomic unit",
            "NoSQL vs Relational: Trade-offs between consistency, availability, partition tolerance"
        ]
    
    # ===== DIGITAL ELECTRONICS & LOGIC =====
    elif any(k in topic_lower for k in ("digital electronics", "logic gate", "boolean", "circuit", "flip-flop", "sequential")):
        key_points = [
            "Logic Gates: AND, OR, NOT, XOR, NAND, NOR combine with Boolean algebra",
            "Boolean Algebra: Theorems and laws for simplifying logic expressions",
            "Combinational Circuits: Output depends only on current inputs (no memory)",
            "Sequential Circuits: Output depends on inputs and past state (Flip-flops, latches)",
            "Finite State Machines: Model systems with states and transitions",
            "Minimization Techniques: Karnaugh maps, Quine-McCluskey for circuit simplification"
        ]
    
    # ===== COMPUTER ARCHITECTURE & MICROPROCESSORS =====
    elif any(k in topic_lower for k in ("architecture", "microprocessor", "cpu", "instruction set", "pipeline", "cache")):
        key_points = [
            "Instruction Cycle: Fetch → Decode → Execute → Writeback stages",
            "Pipelining: Overlapping stages for multiple instructions to improve throughput",
            "Cache Hierarchy: L1 (fastest, smallest) → L2 → L3 → Main Memory (slowest, largest)",
            "Memory Hierarchy: Registers → Cache → RAM → Disk balance speed vs capacity",
            "CPU Architectures: Von Neumann (single bus), Harvard (separate buses)",
            "Instruction Sets: RISC (simple, fixed-length) vs CISC (complex, variable-length)"
        ]
    
    # ===== CONTROL SYSTEMS =====
    elif any(k in topic_lower for k in ("control system", "feedback", "stability", "pid", "transfer function")):
        key_points = [
            "Open-Loop vs Closed-Loop: Open has no feedback; Closed uses error for correction",
            "Transfer Function: G(s) = Output/Input describes system behavior in Laplace domain",
            "Stability: System response bounded; poles in left half-plane (Routh-Hurwitz criterion)",
            "PID Controller: Proportional (error), Integral (accumulated error), Derivative (error rate)",
            "Bode Plot: Graphical representation of frequency response (magnitude and phase)",
            "State-Space Representation: Alternative to transfer functions for system modeling"
        ]
    
    # ===== SIGNALS & SYSTEMS =====
    elif any(k in topic_lower for k in ("signal", "system", "fourier", "laplace", "z-transform", "convolution")):
        key_points = [
            "Continuous vs Discrete: Time domain signals can be analog or sampled",
            "Fourier Series: Decomposes periodic signals into harmonics",
            "Fourier Transform: Converts time-domain signal to frequency domain",
            "Laplace Transform: Extends Fourier to include exponential decay (s = σ + jω)",
            "Z-Transform: Discrete-time equivalent of Laplace transform",
            "Convolution: Operation combining two signals to produce output"
        ]
    
    # ===== POWER SYSTEMS & ELECTRICAL =====
    elif any(k in topic_lower for k in ("power system", "electrical", "circuit", "grid", "transformer", "three-phase")):
        key_points = [
            "AC Power: Voltage/Current vary sinusoidally (P = V×I×cos(φ)); Real/Reactive/Apparent",
            "Three-Phase Systems: 120° phase separation improves power transmission efficiency",
            "Transformers: Change voltage levels; turns ratio N1/N2 = V1/V2",
            "Per-Unit System: Normalized representation of power system quantities",
            "Load Flow Analysis: Computing voltage/angle at each bus for steady-state operation",
            "Fault Analysis: Calculating short-circuit currents and voltages during faults"
        ]
    
    # ===== THERMODYNAMICS & FLUID MECHANICS =====
    elif any(k in topic_lower for k in ("thermodynamics", "fluid", "heat", "temperature", "pressure", "flow")):
        key_points = [
            "First Law: Energy conservation; ΔE = Q - W (heat added minus work done)",
            "Second Law: Entropy of isolated system never decreases; Carnot efficiency = 1 - Tc/Th",
            "State Functions: Properties (T, P, V, S, H, G) depend only on current state",
            "Equilibrium: System reaches state where no spontaneous changes occur",
            "Fluid Mechanics: Mass/momentum conservation; Bernoulli equation; flow regimes (laminar/turbulent)",
            "Heat Transfer: Conduction (k), Convection (h), Radiation (ε×σ×T⁴)"
        ]
    
    # ===== MATERIALS & MECHANICS =====
    elif any(k in topic_lower for k in ("material", "stress", "strain", "mechanics", "strength", "beam", "deflection")):
        key_points = [
            "Stress: Force per unit area (Pa); Types: tensile, compressive, shear",
            "Strain: Deformation ratio (dimensionless); Linear strain = ΔL/L",
            "Young's Modulus: E = Stress/Strain relates stress to elastic deformation",
            "Hooke's Law: σ = E×ε for elastic region; σ = yield strength at plastic region",
            "Beam Theory: Bending moment M = E×I×κ; deflection δ = ∫∫(M/EI) dx dx",
            "Failure Criteria: Von Mises, Mohr-Coulomb predict material failure under loading"
        ]
    
    # ===== SOFTWARE ENGINEERING =====
    elif any(k in topic_lower for k in ("software", "engineering", "design pattern", "architecture", "testing", "debugging")):
        key_points = [
            "Design Patterns: Solutions to common design problems (Singleton, Factory, Observer, MVC)",
            "SOLID Principles: Single Responsibility, Open/Closed, Liskov Substitution, Interface Segregation, Dependency Inversion",
            "Testing: Unit (module), Integration (combined), System (entire), Acceptance (user requirements)",
            "Code Quality: Maintainability, readability, documentation, version control (Git)",
            "Agile vs Waterfall: Agile iterative (sprints), Waterfall sequential (phases)",
            "DevOps: Continuous integration, deployment automation, infrastructure-as-code"
        ]
    
    # ===== EMBEDDED SYSTEMS =====
    elif any(k in topic_lower for k in ("embedded", "microcontroller", "firmware", "real-time", "iot", "sensor")):
        key_points = [
            "Real-Time Constraints: Hard (miss = failure), Firm (miss = quality loss), Soft (miss = degradation)",
            "Microcontrollers: Single-chip computers (ARM, AVR, PIC) with CPU, memory, I/O",
            "Interrupts: Asynchronous events (timer, external signal) trigger handler code",
            "Peripheral Interfaces: UART (serial), SPI (synchronous), I2C (two-wire), GPIO (digital I/O)",
            "Power Management: Clock gating, sleep modes (Idle, Sleep, Deep Sleep) reduce consumption",
            "Drivers: Software layer abstracting hardware details for sensors and actuators"
        ]
    
    # ===== ARTIFICIAL INTELLIGENCE & MACHINE LEARNING =====
    elif any(k in topic_lower for k in ("artificial intelligence", "machine learning", "neural network", "deep learning", "training")):
        key_points = [
            "Supervised Learning: Training with labeled data; Regression (continuous), Classification (discrete)",
            "Unsupervised Learning: Find patterns in unlabeled data; Clustering, Dimensionality Reduction",
            "Neural Networks: Layers of neurons with weights; Activation functions (ReLU, Sigmoid, Tanh)",
            "Backpropagation: Gradient descent adjusts weights to minimize loss function",
            "Overfitting vs Underfitting: Regularization (L1, L2) and Cross-validation prevent overfitting",
            "Deep Learning: Multiple hidden layers; CNNs (vision), RNNs (sequences), Transformers (language)"
        ]
    
    # ===== WEB & CLOUD TECHNOLOGY =====
    elif any(k in topic_lower for k in ("web", "cloud", "rest", "api", "docker", "kubernetes", "serverless")):
        key_points = [
            "REST API: Uses HTTP methods (GET, POST, PUT, DELETE) for resource operations",
            "Microservices: Independent services communicate via APIs; vs Monolithic architecture",
            "Containerization: Docker packages code/dependencies; consistent across environments",
            "Orchestration: Kubernetes manages containers (scaling, updates, health checks)",
            "Cloud Models: IaaS (Infrastructure), PaaS (Platform), SaaS (Software)",
            "Message Queues: Async communication (RabbitMQ, Kafka) for decoupled systems"
        ]
    
    else:
        # Generic fallback for any other topic
        key_points = [
            f"Core Concept: {topic} is fundamental to understanding modern systems",
            f"Historical Significance: {topic} was developed to solve specific challenges",
            f"Theoretical Foundation: Built on mathematical and physical principles",
            f"Practical Applications: Wide use across multiple industries and domains",
            f"Current Research: Active development and improvements in the field",
            f"Exam Importance: Frequently appears in technical and professional certifications"
        ]
    
    notes += "\n🔹 KEY CONCEPTS & DEFINITIONS\n"
    for i, point in enumerate(key_points, 1):
        notes += f"{i}. {point}\n"
    
    notes += "\n🔹 DETAILED EXPLANATION & HOW IT WORKS\n"
    notes += "\nUNDERSTANDING THE FUNDAMENTALS:\n"
    notes += f"What is {topic}?\n"
    notes += f"  • {topic} is a specialized technique/technology used in computing and engineering\n"
    notes += f"  • It provides solutions to specific problems or enables certain capabilities\n"
    notes += f"  • Understanding its principles is essential for professionals in this field\n"
    notes += f"\nHow does it work?\n"
    notes += "  • The basic mechanism involves taking input data and processing it through\n"
    notes += f"    a series of defined steps based on {topic} principles\n"
    notes += "  • Each step transforms the data in a specific, mathematical way\n"
    notes += "  • The output/result can then be used for practical applications\n"
    notes += f"\nWhy is it important?\n"
    notes += f"  • {topic} is critical for security, efficiency, or functionality of modern systems\n"
    notes += "  • It has become an industry standard and is used universally\n"
    notes += "  • Understanding it is required for technical interviews and certification exams\n"
    
    notes += "\nSTEP-BY-STEP PROCESS:\n"
    notes += "\nStep 1: Preparation\n"
    notes += "  • Gather all required inputs and parameters\n"
    notes += "  • Verify that prerequisites and conditions are met\n"
    notes += f"  • Initialize data structures needed for {topic}\n"
    notes += "\nStep 2: Core Operations\n"
    notes += f"  • Apply the main algorithmic/mathematical principles of {topic}\n"
    notes += "  • Process data through transformation or analysis\n"
    notes += "  • Keep track of intermediate results and state changes\n"
    notes += "\nStep 3: Validation & Verification\n"
    notes += "  • Check outputs against expected results or known cases\n"
    notes += "  • Verify correctness through testing or examples\n"
    notes += "  • Document the results and findings\n"
    notes += "\nStep 4: Analysis & Application\n"
    notes += f"  • Analyze the output in the context of {topic}\n"
    notes += "  • Apply findings to solve real-world problems\n"
    notes += "  • Consider edge cases and special situations\n"
    
    notes += "\n📚 IMPORTANT FORMULAS & TECHNICAL DETAILS\n"
    notes += "\n"
    
    if any(k in topic_lower for k in ("cipher", "crypt", "aes", "des", "encrypt")):
        notes += "Block Cipher Structure:\n"
        notes += "  • Encryption: C = E(K, P) where C=ciphertext, K=key, P=plaintext\n"
        notes += "  • Decryption: P = D(K, C) (key must be same for symmetric ciphers)\n"
        notes += "  • Round Function: Multiple rounds of substitution and permutation\n"
        notes += "  • AES Specifics: 10/12/14 rounds depending on key size (128/192/256)\n"
        notes += "  • Security Metric: 2^n where n is key size in bits\n"
    elif any(k in topic_lower for k in ("hash", "cryptographic", "digest")):
        notes += "Hash Function Properties:\n"
        notes += "  • H(x) = h (input of any length → fixed-size output)\n"
        notes += "  • One-way: Given h, impossible to find x such that H(x) = h\n"
        notes += "  • Collision Resistance: Practically impossible to find x₁, x₂ where H(x₁) = H(x₂)\n"
        notes += "  • Common Sizes: MD5 (128-bit, deprecated), SHA-1 (160-bit), SHA-256 (256-bit)\n"
        notes += "  • Applications: h = H(password) for storage, H(file) for integrity\n"
    elif any(k in topic_lower for k in ("network", "tcp", "routing")):
        notes += "Networking Formulas:\n"
        notes += "  • Bandwidth Delay Product: BDP = Bandwidth × Latency (bits in transit)\n"
        notes += "  • Throughput: T = (MSS / RTT) × 1/(√p) where p = packet loss rate\n"
        notes += "  • Subnet Mask: CIDR notation /24 means 24 bits for network, 8 for hosts\n"
        notes += "  • IP Address Range: First = Network address, Last = Broadcast address\n"
        notes += "  • Routing Metric: Cost = 10^8 / Bandwidth (OSPF uses this)\n"
    elif any(k in topic_lower for k in ("power", "electrical", "circuit")):
        notes += "Electrical Fundamentals:\n"
        notes += "  • Ohm's Law: V = I × R (Voltage = Current × Resistance)\n"
        notes += "  • Power (AC): P = V × I × cos(φ) where φ is phase angle\n"
        notes += "  • Reactive Power: Q = V × I × sin(φ) (in VARs)\n"
        notes += "  • Apparent Power: S = V × I (in VA), S² = P² + Q²\n"
        notes += "  • Three-Phase: Power = √3 × VL × IL × cos(φ) (Line values)\n"
    elif any(k in topic_lower for k in ("thermodynamics", "heat", "temp")):
        notes += "Thermodynamic Relations:\n"
        notes += "  • First Law: ΔU = Q - W (Internal energy change)\n"
        notes += "  • Carnot Efficiency: η = 1 - Tc/Th (T in Kelvin)\n"
        notes += "  • Enthalpy: H = U + PV (Energy with PV work)\n"
        notes += "  • Gibbs Free Energy: G = H - TS (Spontaneity criterion)\n"
        notes += "  • Heat Capacity: Q = mc ΔT (Energy to change temperature)\n"
    elif any(k in topic_lower for k in ("algorithm", "complexity", "sort", "search")):
        notes += "Algorithm Analysis:\n"
        notes += "  • Big-O Notation: O(1) constant, O(log n) logarithmic, O(n) linear\n"
        notes += "  • O(n log n) optimal sort, O(n²) quadratic, O(2^n) exponential\n"
        notes += "  • Binary Search: Time = O(log n), Space = O(1)\n"
        notes += "  • Merge Sort: Time = O(n log n) worst-case, Space = O(n)\n"
        notes += "  • Hash Table: Average O(1), Worst O(n) for operations\n"
    else:
        notes += f"Key Mathematical Relationships:\n"
        notes += f"  • These define how {topic} transforms inputs into outputs\n"
        notes += f"  • Understanding these relationships enables solving problems\n"
        notes += f"  • Many practical problems reduce to applying these formulas\n"
    
    notes += "\n🌍 REAL-WORLD APPLICATIONS & INDUSTRY USE\n"
    notes += "\n"
    
    if any(k in topic_lower for k in ("cipher", "encrypt", "aes", "hash")):
        notes += "Banking & Finance:\n"
        notes += "  • Credit card encryption in payment systems (chip + PIN)\n"
        notes += "  • Secure online banking and fund transfers\n"
        notes += "  • Digital signatures for financial documents and contracts\n"
        notes += "\nGovernment & Military:\n"
        notes += "  • Classified communications encryption\n"
        notes += "  • Secure government networks and systems\n"
        notes += "  • Compliance with cryptographic standards (NIST, NSA Suite B)\n"
        notes += "\nConsumer Technology:\n"
        notes += "  • WhatsApp, Signal, Telegram end-to-end encryption\n"
        notes += "  • HTTPS/TLS for web browsing security\n"
        notes += "  • Full-disk encryption on phones and computers\n"
    elif any(k in topic_lower for k in ("network", "routing", "protocol")):
        notes += "Internet Infrastructure:\n"
        notes += "  • Data center networking and load balancing\n"
        notes += "  • ISP backbone networks connecting continents\n"
        notes += "  • Content delivery networks (CDN) for fast downloads\n"
        notes += "\nEnterprise & Cloud:\n"
        notes += "  • Virtual private networks (VPN) for secure remote access\n"
        notes += "  • Software-defined networking (SDN) for flexible management\n"
        notes += "  • Network monitoring and intrusion detection systems\n"
    elif any(k in topic_lower for k in ("database", "sql", "nosql")):
        notes += "Web Applications:\n"
        notes += "  • E-commerce: Product catalogs, inventory, transaction histories\n"
        notes += "  • Social Media: Users, posts, connections, feeds\n"
        notes += "  • Analytics: Processing millions of events per second\n"
        notes += "\nEnterprise Systems:\n"
        notes += "  • ERP systems: Finance, HR, supply chain integration\n"
        notes += "  • Data warehouses: Historical analysis for decision making\n"
        notes += "  • Real-time systems: Stock trading, monitoring systems\n"
    elif any(k in topic_lower for k in ("embedded", "microcontroller", "sensor")):
        notes += "Consumer Devices:\n"
        notes += "  • Smartphones: Sensors (GPS, accelerometer), real-time OS\n"
        notes += "  • Smart Home: Lighting, thermostats, security systems\n"
        notes += "  • Wearables: Fitness trackers, smartwatches, health monitors\n"
        notes += "\nIndustrial & Medical:\n"
        notes += "  • Manufacturing: Control systems, robotics, automated assembly\n"
        notes += "  • Medical Devices: ECG monitors, insulin pumps, ventilators\n"
        notes += "  • Automotive: Engine control units, ABS, airbag systems\n"
    elif any(k in topic_lower for k in ("machine learning", "ai", "neural")):
        notes += "Healthcare:\n"
        notes += "  • Disease diagnosis from medical imaging (CT, MRI, X-ray)\n"
        notes += "  • Drug discovery and molecular analysis\n"
        notes += "  • Patient outcome prediction and treatment optimization\n"
        notes += "\nFinance & Business:\n"
        notes += "  • Stock price prediction and algorithmic trading\n"
        notes += "  • Fraud detection in credit card and insurance transactions\n"
        notes += "  • Customer segmentation and personalized recommendations\n"
    elif any(k in topic_lower for k in ("power", "electrical", "grid")):
        notes += "Energy Production:\n"
        notes += "  • Power generation from fossil fuels, nuclear, renewables\n"
        notes += "  • Smart grid technologies for dynamic load management\n"
        notes += "  • Battery storage systems for renewable energy stabilization\n"
    else:
        notes += "Industry Example 1:\n"
        notes += f"  • {topic} is used to enhance product features or security\n"
        notes += "  • Major companies rely on it for critical operations\n"
        notes += "\nIndustry Example 2:\n"
        notes += f"  • Implementation of {topic} in real systems requires careful engineering\n"
        notes += "  • Performance and reliability are critical considerations\n"
    
    notes += "\n📖 EXAM PREPARATION & STUDY TIPS\n"
    notes += "\nTOPICS TO MEMORIZE:\n"
    notes += f"  ✓ Definition of {topic}\n"
    notes += "  ✓ Key characteristics and properties\n"
    notes += "  ✓ Standard algorithms and their parameters\n"
    notes += "  ✓ Advantages and limitations\n"
    notes += "  ✓ Real-world applications\n"
    
    notes += "\nCOMMON EXAM QUESTIONS:\n"
    notes += f"  ? What is {topic}? Explain with examples.\n"
    notes += "  ? Describe the step-by-step process.\n"
    notes += "  ? Compare different variants or approaches.\n"
    notes += "  ? Discuss advantages and disadvantages.\n"
    notes += "  ? Solve a numerical problem or design question.\n"
    
    notes += "\nCOMMON MISTAKES TO AVOID:\n"
    notes += "  ✗ Confusing similar concepts or terminology\n"
    notes += "  ✗ Forgetting key properties or characteristics\n"
    notes += "  ✗ Making calculation errors in formulas\n"
    notes += "  ✗ Not understanding practical implications\n"
    notes += "  ✗ Missing edge cases or special conditions\n"
    
    notes += "\nQUICK REVISION CHECKLIST:\n"
    notes += f"  □ Can I define {topic} in one sentence?\n"
    notes += "  □ Do I know the main variants and their differences?\n"
    notes += "  □ Can I explain why it's important?\n"
    notes += "  □ Do I understand the advantages and limitations?\n"
    notes += "  □ Can I solve problems related to this topic?\n"
    
    # ============ LOCAL TEMPLATE IF AVAILABLE ============
    if local_template:
        notes += "\n📚 DETAILED COURSE NOTES\n"
        notes += local_template + "\n"
    
    # ============ SOURCES ============
    notes += "\n📎 SOURCES & REFERENCES\n"
    if sources:
        for src in sources:
            notes += f"• {src}\n"
    else:
        notes += "• Information compiled from academic and industry sources\n"
    
    notes += "\nGenerated by SmartPrep AI - Your Exam-Ready Study Companion\n"
    
    return notes



def generate_notes(topic: str, syllabus_text: Optional[str] = None) -> str:
    """Generate enhanced notes: prioritize syllabus content, then web, then templates."""
    if not topic or not topic.strip():
        return "⚠️ Please provide a topic."
    
    t = topic.lower().strip()
    
    # STEP 0: If we have substantial syllabus content, use it as base
    if syllabus_text and len(syllabus_text.strip()) > 100:
        print(f"📚 Using provided syllabus content for '{topic}'")
        return _structure_syllabus_notes(topic.strip(), syllabus_text.strip())
    
    # STEP 1: Try to fetch from web sources (Wikipedia, DuckDuckGo fallback)
    print(f"📡 Fetching details for '{topic}' from web sources...")
    web_content, sources = _fetch_web_content(topic)

    if web_content and len(web_content) > 80:  # Must be substantial
        # Check if we have a local template to combine with web content
        local_template = None
        for key, text in _get_templates().items():
            if re.search(r"\b" + re.escape(key) + r"\b", t):
                local_template = text
                break

        # Build structured notes with web content + optional local template
        notes = _structure_web_notes(topic.strip(), web_content, local_template, sources)
        if syllabus_text:
            notes = notes.replace("# Notes:", f"# Notes: {topic.strip()}\n(Based on syllabus: {syllabus_text.strip()[:300]})\n\n# Notes:")
        return notes
    
    # STEP 2: Fall back to local templates if web fetch failed
    for key, text in _get_templates().items():
        if re.search(r"\b" + re.escape(key) + r"\b", t):
            header = f"# Notes: {topic.strip()}\n\n"
            if syllabus_text:
                header += f"Based on syllabus: {syllabus_text.strip()[:600]}\n\n"
            return header + text
    
    # STEP 3: Try rule-based templates for Year1/FE subjects
    specific = _specific_topic_template(t, syllabus_text)
    if specific:
        header = f"# Notes: {topic.strip()}\n\n"
        if syllabus_text:
            header += f"Based on syllabus: {syllabus_text.strip()[:600]}\n\n"
        return header + specific
    
    # STEP 4: Generate generic structured notes
    return _build_generic_notes(topic, syllabus_text)



def _build_generic_notes(topic: str, syllabus_text: Optional[str] = None) -> str:
    """Create a generic but structured engineering-style note for unknown topics."""

    t = topic.strip()
    # richer auto-generated notes for arbitrary topics
    short = t
    # definition / overview
    definition = (
        f"{short} — a clear, exam-oriented definition with context. "
        "This paragraph explains the core idea, what the topic studies or solves, "
        "and why it matters in engineering or applied contexts."
    )

    # derive plausible key concepts from topic words
    words = re.findall(r"[A-Za-z0-9]+", short.lower())
    core_words = words[:3] if words else [short.lower()]
    key_items = []
    for i, w in enumerate(core_words):
        key_items.append(f"{i+1}. {w.capitalize()} — definition, role, and relation to {short}.")
    # add generic concepts to make it 5
    extras = [
        "Mathematical/Physical Models — how the topic is modeled",
        "Common Techniques — frequently used methods and procedures",
    ]
    key_items.extend(extras)

    # detailed explanation: steps to understand or solve problems
    detailed = [
        "Step 1: Understand definitions, assumptions and boundary conditions.",
        "Step 2: Identify governing equations or principles relevant to the topic.",
        "Step 3: Reduce problems into solvable sub-problems and apply known techniques.",
        "Step 4: Check units, limits, and validate results against expected behavior.",
    ]

    # attempt to include a relevant formula or worked numerical example for some subjects
    numeric_example = ""
    lower = short.lower()
    if any(k in lower for k in ("thermo", "thermodynamics", "carnot", "heat")):
        numeric_example = (
            "Worked example: Carnot efficiency between 500K and 300K -> "
            "eta = 1 - Tc/Th = 1 - 300/500 = 0.4 (40%)."
        )
    elif any(k in lower for k in ("fluid", "bernoulli", "continuity")):
        numeric_example = (
            "Worked example: Using Bernoulli, relate pressures and velocities; "
            "apply P + 1/2 rho V^2 + rho g h = const and solve for unknown pressure."
        )
    elif any(k in lower for k in ("stress", "strain", "beam", "deflection", "materials")):
        numeric_example = (
            "Worked example: For a simply supported beam with uniform load w, "
            "maximum deflection delta_max = (5 w L^4) / (384 E I) — compute by substituting values."
        )
    elif any(k in lower for k in ("signal", "fourier", "laplace", "z-transform")):
        numeric_example = (
            "Worked example: Compute the Laplace transform of a step input and find the system response by inverse transform."
        )
    else:
        numeric_example = (
            "Worked example (conceptual): Pose a representative problem for the topic, "
            "list given data, state the approach and outline the solution steps with expected results."
        )

    applications = (
        "List of applications: where this topic is used in industry, research, and projects; "
        "include at least 3 concrete examples and relevant roles (engineer, researcher, analyst)."
    )

    exam_prep = (
        "Exam preparation: key points to memorise, typical problem types, common pitfalls, "
        "and quick revision checklist. Practice problems with increasing difficulty help mastery."
    )

    parts = [
        f"# Notes: {short}\n",
        "📘 Definition & Overview:\n",
        f"- {definition}\n\n",
        "🔹 Key Concepts & Definitions:\n",
        "- " + "\n- ".join(key_items) + "\n\n",
        "🔹 Detailed Explanation & Methods:\n",
        "- " + "\n- ".join(detailed) + "\n\n",
        "🔹 Important Formulas & Techniques:\n",
        f"- {numeric_example}\n\n",
        "🔹 Example Problem (worked):\n",
        f"- {numeric_example}\n\n",
        "🔹 Applications & Where to Use:\n",
        f"- {applications}\n\n",
        "🔹 Exam Prep & Common Mistakes:\n",
        f"- {exam_prep}\n\n",
    ]

    if syllabus_text:
        parts.append("Based on your syllabus (highlights):\n")
        parts.append(syllabus_text.strip()[:1000] + "\n\n")

    parts.append("Summary:\n- Key takeaways and next learning steps.\n")

    return "\n".join(parts)


def _specific_topic_template(topic_lower: str, syllabus_text: Optional[str] = None) -> str:
    """Return a concise, focused template for many Year-1 FE topics.

    This is rule-based (keyword matching) and intentionally short to keep
    `generator.py` compact while producing useful, student-ready answers.
    """
    t = topic_lower
    # Mathematics / Calculus
    if any(k in t for k in ("calculus", "differentiation", "limit", "continuity")):
        return (
            "📘 Definition & Overview:\n"
            "- Calculus studies change; differentiation gives instantaneous rate of change.\n\n"
            "🔹 Core Ideas:\n"
            "- Limit: value approached by a function.\n"
            "- Continuity: limits equal function value.\n"
            "- Differentiation: derivative f'(x)=lim h->0 (f(x+h)-f(x))/h.\n\n"
            "🔹 Typical Problems:\n"
            "- Compute derivatives, apply chain/product/quotient rules, solve maxima/minima.\n\n"
            "🔹 Exam Tips:\n"
            "- Practice limits, sketch graphs, memorize derivative formulas.\n"
        )

    if any(k in t for k in ("matrices", "determinant", "matrix")):
        return (
            "📘 Overview:\n"
            "- Matrices represent linear maps; determinants measure scale and invertibility.\n\n"
            "🔹 Key Techniques:\n"
            "- Row-reduction, computing inverse, Cramer's rule, eigenvalues/eigenvectors.\n\n"
            "🔹 Exam Prep:\n"
            "- Practice solving linear systems and computing determinants by expansion.\n"
        )

    # Physics
    if any(k in t for k in ("thermodynamics", "heat", "carnot")):
        return (
            "📘 Definition & Overview:\n"
            "- Thermodynamics: laws governing energy, work, heat, and entropy.\n\n"
            "🔹 Key Laws:\n"
            "- First law: ΔE = Q - W. Second: entropy of isolated system non-decreasing.\n\n"
            "🔹 Worked Example:\n"
            "- Carnot efficiency η=1-Tc/Th; compute for given temps in Kelvin.\n"
        )

    if any(k in t for k in ("oscillation", "oscillations", "waves")):
        return (
            "📘 Overview:\n"
            "- Oscillations and waves: simple harmonic motion, wave equation, superposition.\n\n"
            "🔹 Tips:\n"
            "- Derive frequency and period for SHM; use boundary conditions for wave problems.\n"
        )

    # Chemistry
    if any(k in t for k in ("chemical bonding", "electrochemistry", "polymers", "organic")):
        return (
            "📘 Overview:\n"
            "- Core chemical principles: bonding types, redox and electrochemical cells, basics of polymers.\n\n"
            "🔹 Exam Tips:\n"
            "- Balance reactions, know IUPAC names, practice redox and cell potential calculations.\n"
        )

    # Basic EEE
    if any(k in t for k in ("dc circuit", "dc circuits", "ac fundamentals", "diode", "transistor", "semiconductor")):
        return (
            "📘 Overview:\n"
            "- DC/AC fundamentals: Ohm's law, Kirchhoff laws, reactance, semiconductor device basics.\n\n"
            "🔹 Important Formulas:\n"
            "- V=IR, power P=VI, reactance X_L=2πfL, X_C=1/(2πfC).\n\n"
            "🔹 Tips:\n"
            "- Practice circuit analysis with KCL/KVL and small-signal transistor models.\n"
        )

    # Engineering drawing / workshop
    if any(k in t for k in ("technical drawing", "orthographic", "projection", "workshop")):
        return (
            "📘 Overview:\n"
            "- Engineering drawing: orthographic projections, sectional views, dimensioning standards.\n\n"
            "🔹 Practical Tips:\n"
            "- Practice freehand sketches, follow drawing conventions, learn tool safety and measurements.\n"
        )

    # Programming basics
    if any(k in t for k in ("c/", "c python", "programming", "file handling", "functions & arrays", "python")):
        return (
            "📘 Overview:\n"
            "- Basics: variables, control flow, functions, arrays/lists, file I/O.\n\n"
            "🔹 Practice:\n"
            "- Write simple programs for sorting, searching, and file parsing; handle edge cases.\n"
        )

    # default: empty to let generic builder handle
    return ""


def _structure_syllabus_notes(topic: str, syllabus_content: str) -> str:
    """Structure syllabus content into comprehensive study notes in paragraph format.
    
    Takes raw syllabus content and expands it into detailed paragraphs suitable for student study.
    """
    content = syllabus_content.strip()
    
    # Start with header
    notes = f"# Notes: {topic}\n\n"
    
    # Parse the content to extract key information
    lines = [line.strip() for line in content.split('\n') if line.strip()]
    
    # Extract different parts
    definition = ""
    explanation = ""
    applications = ""
    advantages = ""
    disadvantages = ""
    
    for line in lines:
        if line.lower().startswith('definition:'):
            definition = line.split(':', 1)[1].strip()
        elif line.lower().startswith('explanation:'):
            explanation = line.split(':', 1)[1].strip()
        elif line.lower().startswith('applications:'):
            applications = line.split(':', 1)[1].strip()
        elif line.lower().startswith('advantages:'):
            advantages = line.split(':', 1)[1].strip()
        elif line.lower().startswith('disadvantages:'):
            disadvantages = line.split(':', 1)[1].strip()
    
    # Build comprehensive notes in paragraph format
    notes += f"## Definition and Overview\n\n"
    if definition:
        notes += f"The {topic} is {definition}. This cryptographic algorithm plays a crucial role in modern security systems by providing a method for secure data transmission and digital signatures without requiring prior key exchange between communicating parties.\n\n"
    else:
        notes += f"The {topic} is an important concept in computer science and engineering. It provides fundamental principles and techniques that are essential for understanding various technical applications.\n\n"
    
    notes += f"## How It Works\n\n"
    if explanation:
        notes += f"The algorithm operates through the following process: {explanation}. This mechanism ensures that only authorized parties can encrypt or decrypt the information, providing confidentiality and integrity to digital communications.\n\n"
    else:
        notes += f"The {topic} works by implementing specific mathematical and logical operations. Understanding these operations is key to applying the concept in practical scenarios and solving related problems.\n\n"
    
    notes += f"## Key Components and Technical Details\n\n"
    notes += f"When studying the {topic}, it is important to understand its core components and technical specifications. The algorithm relies on mathematical principles that ensure its security and effectiveness in various applications.\n\n"
    
    notes += f"## Real-World Applications\n\n"
    if applications:
        notes += f"The {topic} finds extensive use in {applications}. These applications demonstrate the practical importance of the algorithm in securing digital communications and protecting sensitive information across different industries.\n\n"
    else:
        notes += f"The {topic} has numerous practical applications in engineering and technology. It is commonly used in various systems where secure communication and data protection are required.\n\n"
    
    if advantages or disadvantages:
        notes += f"## Advantages and Limitations\n\n"
        if advantages:
            notes += f"The main advantages of the {topic} include {advantages}. These benefits make it a preferred choice for many security applications.\n\n"
        if disadvantages:
            notes += f"However, there are some limitations to consider: {disadvantages}. Understanding these trade-offs helps in making informed decisions about when to use this algorithm.\n\n"
    
    notes += f"## Implementation and Usage\n\n"
    notes += f"To implement the {topic} effectively, one must follow proper procedures and best practices. This involves understanding the algorithm's requirements and ensuring correct application in real-world scenarios.\n\n"
    
    notes += f"## Summary and Key Points\n\n"
    notes += f"In summary, the {topic} is a fundamental concept that provides essential functionality for secure communications. Key points to remember include its basic principles, applications, and proper implementation methods. Regular practice and understanding of the underlying concepts will help in mastering this important topic.\n\n"
    
    return notes


def export_semester_notes(semester: str = 'I') -> str:
    """Export Year-1 semester notes as a single HTML string.

    `semester` may be 'I' or 'II'. Returns HTML with headings for each topic.
    """
    sem = semester.strip().upper()
    if sem == 'I':
        mapping = YEAR1_SEM_I
        title = 'Year 1 - Semester I'
    else:
        mapping = YEAR1_SEM_II
        title = f'Year 1 - Semester {sem}'

    parts = ["<html><head><meta charset='utf-8'><title>", title, "</title></head><body>"]
    parts.append(f"<h1>{title}</h1>")
    for key in sorted(mapping.keys()):
        parts.append(f"<h2>{key.title()}</h2>")
        parts.append(f"<pre>{mapping[key]}</pre>")
    parts.append("</body></html>")
    return '\n'.join(parts)


def _get_templates() -> dict:
    """Return a curated set of engineering and core CS templates.

    Keys are lowercase single-word identifiers commonly present in topic names.
    """
    templates = {
        "thermodynamics": (
            "📘 Definition & Overview:\n"
            "- Thermodynamics studies energy, heat, work, and the laws that govern them.\n\n"
            "🔹 Key Concepts & Definitions:\n"
            "- System, Surroundings, State Functions, Process, Reversible/Irreversible.\n"
            "- Zeroth, First, Second, Third Laws of Thermodynamics (statements and implications).\n\n"
            "🔹 Detailed Explanation:\n"
            "- First law: energy conservation — ΔE = Q - W; examples with closed/open systems.\n"
            "- Second law: entropy increase; Carnot cycle efficiency η = 1 - Tc/Th (Kelvin).\n\n"
            "🔹 Important Formulas & Techniques:\n"
            "- PV work, enthalpy H = U + PV, Gibbs free energy G = H - TS.\n"
            "- Use tables (steam tables) for property lookup; depict P-v and T-s diagrams.\n\n"
            "🔹 Example Problem (worked):\n"
            "- Compute efficiency of a Carnot engine between 500K and 300K: η = 1 - 300/500 = 0.4 (40%).\n\n"
            "🔹 Exam Prep & Tips:\n"
            "- Know definitions precisely; practice cycle analysis and energy balances.\n"
            "\nSummary:\n- Thermodynamics links microscopic properties to macroscopic engineering behavior.\n"
        ),

        "fluid mechanics": (
            "📘 Definition & Overview:\n"
            "- Fluid mechanics studies behavior of liquids and gases at rest and in motion.\n\n"
            "🔹 Key Concepts & Definitions:\n"
            "- Continuity equation, Bernoulli's equation, Reynolds number, laminar vs turbulent flow.\n\n"
            "🔹 Important Formulas:\n"
            "- Continuity: A1V1 = A2V2; Bernoulli: P + 1/2ρV^2 + ρgh = constant (along streamline).\n\n"
            "🔹 Example Problem:\n"
            "- Use Bernoulli to compute pressure difference given velocities and heights.\n\n"
            "🔹 Exam Tips:\n"
            "- Practice control-volume balances and dimensionless analysis (Re, Fr).\n"
        ),

        "strength of materials": (
            "📘 Definition & Overview:\n"
            "- Strength of Materials (Mechanics of Materials) deals with stress, strain, and deformation.\n\n"
            "🔹 Key Concepts & Formulas:\n"
            "- Stress σ = F/A, Strain ε = ΔL/L, Hooke's law σ = Eε, bending equation M/I = σ/y.\n\n"
            "🔹 Example Problem:\n"
            "- Calculate deflection of a simply supported beam under uniform load using EI methods.\n\n"
            "🔹 Tips:\n"
            "- Keep units consistent; draw free-body diagrams; memorize standard beam formulas.\n"
        ),

        "control systems": (
            "📘 Overview:\n"
            "- Study of feedback, stability, time and frequency response, controllers (P, PI, PID).\n\n"
            "🔹 Key Tools & Concepts:\n"
            "- Transfer functions, Laplace transform, Routh-Hurwitz, Bode plots, Nyquist.\n\n"
            "🔹 Example:\n"
            "- Design a PID to meet settling time and overshoot specs; compute closed-loop TF.\n"
        ),

        "signals and systems": (
            "📘 Overview:\n"
            "- Analysis of continuous and discrete signals, linear systems, Fourier and Laplace analysis.\n\n"
            "🔹 Concepts:\n"
            "- Convolution, impulse response, sampling theorem, Z-transform, frequency response.\n\n"
            "🔹 Example:\n"
            "- Compute convolution of two simple signals; apply sampling and reconstruction formulas.\n"
        ),

        "power systems": (
            "📘 Overview:\n"
            "- Generation, transmission, distribution, load flow, short-circuit analysis, stability.\n\n"
            "🔹 Key Topics:\n"
            "- Per-unit system, Y-Δ transformations, single-line diagrams, transformer models.\n"
        ),

        "data structures": (
            "📘 Overview:\n"
            "- Arrays, linked lists, stacks, queues, trees, graphs, hashing and complexity analysis.\n\n"
            "🔹 Key Algorithms:\n"
            "- Traversals, sorting, search (binary search), BFS/DFS, Dijkstra.\n\n"
            "🔹 Tips:\n"
            "- Practice coding variations and analyze time/space complexity.\n"
        ),

        "digital electronics": (
            "📘 Overview:\n"
            "- Logic gates, combinational and sequential circuits, flip-flops, MSI devices.\n\n"
            "🔹 Key Tools:\n"
            "- Karnaugh maps, Boolean algebra simplification, timing diagrams.\n"
        ),

        "operating systems": (
            "📘 Overview:\n"
            "- Processes, threads, scheduling, memory management, file systems, concurrency.\n\n"
            "🔹 Key Concepts:\n"
            "- Virtual memory, paging, page replacement algorithms, synchronization primitives.\n"
        ),

        "computer networks": (
            "📘 Overview:\n"
            "- OSI/TCP stack, routing, switching, protocols (TCP/UDP/HTTP), subnetting.\n\n"
            "🔹 Practical:\n"
            "- Practice IP calculations, understand headers and handshake sequences.\n"
        ),
    }

    # merge Year-1 templates (prefer year1 specific keys)
    for k, v in YEAR1_SEM_I.items():
        templates.setdefault(k, v)
    for k, v in YEAR1_SEM_II.items():
        templates.setdefault(k, v)

    # merge all 8-semester branch templates (Computer, IT, Civil, Mechanical, Electrical, EXTC)
    if BRANCH_TEMPLATES_AVAILABLE:
        all_branch_sems = [
            COMPUTER_SEM_III, COMPUTER_SEM_IV, COMPUTER_SEM_V, COMPUTER_SEM_VI,
            COMPUTER_SEM_VII, COMPUTER_SEM_VIII,
            IT_SEM_III, IT_SEM_IV, IT_SEM_V, IT_SEM_VI, IT_SEM_VII, IT_SEM_VIII,
            CIVIL_SEM_V, CIVIL_SEM_VI, CIVIL_SEM_VII, CIVIL_SEM_VIII,
            MECH_SEM_V, MECH_SEM_VI, MECH_SEM_VII, MECH_SEM_VIII,
            ELEC_SEM_V, ELEC_SEM_VI, ELEC_SEM_VII, ELEC_SEM_VIII,
            EXTC_SEM_V, EXTC_SEM_VI, EXTC_SEM_VII, EXTC_SEM_VIII,
            FINAL_YEAR_COMMON,
        ]
        for sem_dict in all_branch_sems:
            for k, v in sem_dict.items():
                templates.setdefault(k, v)

    return templates

    
    if syllabus_text:
        notes += f"""

Based on your course syllabus, {topic} is structured to cover:
- Core theory and foundational principles
- Practical applications and case studies
- Problem-solving methodologies
- Contemporary developments and research
- Professional standards and best practices"""
    
    notes += f"""

🔹 Key Concepts & Definitions:

1. CORE DEFINITION OF {topic.upper()}
   {topic} can be defined as a systematic body of knowledge and techniques used to solve problems, create value, or understand phenomena in its respective domain. It encompasses both theoretical understanding and practical skills.

2. FUNDAMENTAL PRINCIPLES
   Every aspect of {topic} is built on underlying principles that govern how it operates:
   - Principle of foundational logic or theory
   - Principle of practical application and effectiveness
   - Principle of continuous improvement and evolution
   - Principle of integration with related concepts

3. KEY TERMINOLOGY & NOTATION
   When studying {topic}, you'll encounter specific terms and concepts:
   - PRIMARY TERMS: The fundamental vocabulary specific to {topic}
   - RELATIONSHIPS: How different concepts connect and relate
   - CONVENTIONS: Standard notation, formats, and procedures used

4. THEORETICAL FRAMEWORK
   {topic} is built on a comprehensive theoretical framework that explains:
   - WHY it works the way it does
   - WHAT underlying mechanisms govern it
   - HOW different components relate to each other
   - WHAT LIMITATIONS exist in its application

5. SCOPE & APPLICATIONS
   While {topic} has broad applications, understanding its scope helps:
   - Identify where it applies (and where it doesn't)
   - Recognize its strengths and limitations
   - Understand boundary conditions and exceptions
   - Know when and how to apply it effectively

🔹 Detailed Explanation:

LEARNING PATH - START WITH FOUNDATIONS, THEN GO DEEPER:

LEVEL 1: BASIC UNDERSTANDING
Begin by mastering the fundamental definition and basic concepts of {topic}:
- What exactly is {topic}?
- What problem does it solve?
- Why was it developed?
- What are its basic components?

Key question to answer: Can you explain {topic} in simple terms to someone unfamiliar with it?

LEVEL 2: MECHANISM & OPERATIONS  
Once you understand the basics, study how {topic} actually works:
- What is the step-by-step process when {topic} is applied?
- What variables or components are involved?
- How do these components interact with each other?
- What is the sequence of operations?
- What tools or methods are used?

Practical exercise: Work through detailed examples showing each step

LEVEL 3: THEORETICAL DEPTH
Develop deeper understanding of the underlying science:
- What mathematical or logical relationships govern {topic}?
- What established theorems, laws, or principles apply?
- What assumptions underlie {topic}?
- Where are there gaps or limitations?
- How does {topic} connect to broader theoretical frameworks?

Study goal: Understand not just WHAT and HOW, but WHY

LEVEL 4: ADVANCED APPLICATION
Apply your knowledge to complex, real-world scenarios:
- How do professionals actually use {topic} in their work?
- How do you adapt {topic} principles to specific situations?
- What are common pitfalls and how do you avoid them?
- How does {topic} interact with other related concepts?
- What recent developments exist in the field?

Mastery indicator: Can you solve novel problems and explain your approach

🔹 Real-World Applications & Examples:

{topic} is actively used across multiple sectors:

BUSINESS & INDUSTRY APPLICATIONS:
- In corporate settings: {topic} improves efficiency, reduces costs, and drives innovation
- In operations: Applied to optimize processes, resources, and outcomes
- In strategy: Used to analyze situations and make well-informed decisions
- In product development: Essential for creating effective solutions

SCIENTIFIC & RESEARCH APPLICATIONS:
- Research scientists use {topic} to conduct experiments and validate hypotheses
- Engineers apply {topic} to design systems and solve technical problems
- Researchers rely on {topic} to advance knowledge in their fields
- Practitioners use {topic} to solve complex, real-world challenges

PROFESSIONAL APPLICATIONS:
- Architects and designers use {topic} principles in their work
- Managers apply {topic} concepts to lead teams effectively  
- Consultants use {topic} methods to advise clients
- Specialists employ {topic} expertise in technical roles

REAL-WORLD IMPACT:
Many technologies, systems, and solutions you use daily rely on principles of {topic}:
- Communication systems depend on {topic}
- Transportation and infrastructure use {topic}
- Healthcare and medicine apply {topic}
- Financial and business decisions leverage {topic}
- Environmental solutions incorporate {topic}

🔹 Advantages & Disadvantages:

MAJOR ADVANTAGES of mastering {topic}:

✓ KNOWLEDGE ADVANCEMENT: Positions you at the forefront of your field
✓ PROBLEM-SOLVING: Enables you to tackle complex challenges systematically
✓ CAREER OPPORTUNITIES: Opens doors to better positions and higher compensation
✓ COMPETITIVE ADVANTAGE: Makes you more valuable in job market
✓ INNOVATION: Allows you to contribute new ideas and improvements
✓ CONFIDENCE: Develops expertise that translates to professional confidence
✓ INTERDISCIPLINARY VALUE: Creates connections across different fields
✓ CONTINUOUS LEARNING: Foundation for mastering advanced topics

CHALLENGES & LIMITATIONS:

✗ COMPLEXITY: {topic} involves sophisticated concepts requiring effort to understand
✗ PREREQUISITES: Often requires mastering foundational knowledge first
✗ TIME INVESTMENT: Achieving competency requires sustained study and practice
✗ CONTINUOUS CHANGE: The field evolves, requiring ongoing learning
✗ PRACTICAL-THEORETICAL GAP: Theory and real-world application sometimes differ
✗ RESOURCE NEEDS: May require tools, software, or equipment to fully apply
✗ SPECIALIZATION: May require deep focus in specific sub-areas
✗ COMPETITION: Others are also developing expertise in {topic}

🔹 Important Formulas, Methods & Techniques:

ESSENTIAL TECHNICAL KNOWLEDGE:

CORE CONCEPTS YOU MUST MASTER:
1. Foundational principle or definition specific to {topic}
2. Primary methodology or approach used in {topic}
3. Key measurement or evaluation methods
4. Standard procedures and best practices
5. Mathematical or logical relationships (if applicable)

KEY TECHNIQUES FOR SUCCESS:
1. SYSTEMATIC STUDY: Break {topic} into components and master each one
2. ACTIVE PRACTICE: Work problems and examples, don't just read
3. CONCEPT MAPPING: Draw connections between different parts
4. REAL-WORLD APPLICATION: Apply concepts to actual scenarios as you learn
5. PEER DISCUSSION: Explain concepts to others and listen to different perspectives
6. TEACHING OTHERS: Teach {topic} to reinforce your own understanding
7. CONTINUOUS REVIEW: Regular review prevents forgetting and deepens understanding

BEST PRACTICES:
- Start with concrete examples before abstract theory
- Use visual aids and diagrams to understand complex relationships
- Practice with progressively difficult problems
- Review mistakes carefully to understand errors
- Stay current with recent developments in the field
- Connect {topic} to related subjects you already understand

🔹 Exam & Assessment Preparation:

WHAT WILL YOU BE TESTED ON?

MEMORIZATION LEVEL:
- Definitions of key terms and concepts
- Key formulas, equations, or procedures
- Historical facts and dates if applicable
- Standard notation and conventions

UNDERSTANDING LEVEL:
- Can explain WHY a concept is true, not just what it is
- Can identify when and how to apply different methods
- Can recognize variations and adaptations
- Can distinguish between similar concepts

APPLICATION LEVEL:
- Can solve problems using {topic} concepts
- Can interpret data or results using {topic}
- Can design solutions incorporating {topic}
- Can troubleshoot problems using {topic}

ANALYSIS LEVEL:
- Can compare different approaches
- Can evaluate strengths and limitations
- Can create novel solutions
- Can synthesize {topic} with other knowledge

EXAM PREPARATION STRATEGY:

PHASE 1: LEARN THE MATERIAL (60% of time)
- Read textbooks and study materials thoroughly
- Attend lectures and take detailed notes
- Create study guides and concept maps
- Watch videos and tutorials for visual understanding

PHASE 2: PRACTICE PROBLEMS (30% of time)
- Start with basic, worked examples
- Progress to unsolved problems
- Practice problems similar to exam format
- Review solutions and understand mistakes
- Time yourself to improve speed

PHASE 3: REVIEW & SOLIDIFY (10% of time)
- Review weak areas for final reinforcement
- Do practice tests under exam conditions
- Review mistakes one more time
- Quiz yourself on key concepts
- Get good sleep before exam

EXAM STRATEGIES:
- Read all questions before starting
- Start with questions you're confident on
- Show your work (partial credit possible)
- Manage time: don't spend too long on any one question
- Review your answers if time permits
- Answer all questions (guessing is better than blank)

🔹 Summary & Key Takeaways:

ESSENTIAL POINTS TO REMEMBER:

{topic} is a critical concept that bridges theory with practice. Success requires:

1. SOLID FOUNDATION: Master the basic definitions and core concepts first
2. DEEP UNDERSTANDING: Go beyond memorization to true comprehension
3. PRACTICAL EXPERIENCE: Work problems and apply concepts
4. CONTINUOUS REVIEW: Regular practice prevents forgetting
5. INTEGRATION: Connect {topic} to related concepts
6. CURRENT KNOWLEDGE: Stay aware of recent developments
7. TEACHING ABILITY: Can explain {topic} clearly to others

FINAL GUIDANCE FOR SUCCESS:

Study {topic} by:
- Breaking it into digestible parts
- Mastering foundations before advanced topics
- Practicing regularly with varied problems
- Seeking help immediately when confused
- Explaining concepts in your own words
- Connecting to real-world applications
- Maintaining curiosity and asking questions
- Reviewing previous material regularly
- Adapting your study methods based on what works for you

LONG-TERM VALUE:

Investing time in mastering {topic} will:
- Provide career-long professional value
- Enable you to contribute meaningfully in your field
- Allow you to help others learn and understand
- Create opportunities for advancement and growth
- Provide intellectual satisfaction and accomplishment
- Build confidence in your professional expertise

Remember: Mastery of {topic} is a journey, not a destination. Continue learning, applying, and refining your understanding throughout your career. The concepts you master now will form the foundation for advanced learning and professional achievement.
"""
    
    return notes


def answer_doubt(question: str, context_notes: Optional[str] = None) -> str:
    """Answer a student's follow-up question.

    If `context_notes` is provided we attempt a quick keyword search inside it
    and return a direct snippet when possible. Otherwise we fall back to the
    cloud model (Gemini) if configured, and finally a canned local response.
    """
    if not question or not question.strip():
        return "⚠️ Provide a specific question."

    # simple local search in provided notes for faster response
    if context_notes:
        keywords = re.findall(r"[a-zA-Z0-9_]+", question.lower())
        for s in re.split(r"(?<=[.!?])\s+", context_notes):
            s_low = s.lower()
            if keywords and all(k in s_low for k in keywords[:2]):
                return "Answer (from notes):\n" + s.strip()

    if os.environ.get("GEMINI_API_KEY"):
        try:
            import google.generativeai as genai
            genai.configure(api_key=os.environ.get("GEMINI_API_KEY"))
            model = genai.GenerativeModel("gemini-1.0-pro")            
            prompt = f"""
You are a university professor answering a student question concisely.

Question: {question}

Provide a clear answer with:
1. Direct answer
2. Brief example if helpful
3. Why it matters

Keep to 2-3 paragraphs. Be exam-focused."""
            
            response = model.generate_content(prompt)
            if response and hasattr(response, "text") and response.text:
                return response.text
        except Exception:
            pass
    
    # Fallback response using templates
    return _answer_doubt_fallback(question)


def _answer_doubt_fallback(question):
    """Fallback doubt answering when cloud is unavailable."""
    question_lower = question.lower().strip()
    
    # Common cryptography doubts
    doubt_map = {
        "aes": "AES (Advanced Encryption Standard) is a symmetric block cipher using 128-bit blocks with key sizes of 128, 192, or 256 bits. It performs 10, 12, or 14 rounds of transformation (depending on key size) including SubBytes (substitution), ShiftRows (permutation), MixColumns, and AddRoundKey. AES is the current standard for secure encryption and is used in TLS, disk encryption, and government communications. For exams: memorize the number of rounds and key sizes.",
        
        "des": "DES (Data Encryption Standard) uses 56-bit keys and 64-bit blocks with 16 rounds of Feistel transformations. It's now DEPRECATED due to small key size (can be brute-forced in hours). Triple DES (3DES) applies DES three times for better security. DES is important historically but NOT recommended for new systems. Use AES instead. For exams: know DES structure, why it's weak, and that 2DES doesn't help but 3DES does.",
        
        "block cipher": "A block cipher encrypts fixed-size data chunks (typically 128 bits) using a secret key. It differs from stream ciphers which encrypt bit-by-bit. Block ciphers must be used with modes (ECB, CBC, CTR, GCM) to handle messages larger than one block. ECB mode is weak (same plaintext block = same ciphertext block). Use authenticated modes like GCM for both confidentiality and integrity. For exams: understand modes of operation and why ECB is insecure.",
        
        "stream cipher": "A stream cipher generates a pseudo-random keystream using the secret key, then XORs it with plaintext bit-by-bit (or byte-by-byte). Examples: RC4 (deprecated), ChaCha20, Salsa20. Advantage: no padding needed, suitable for variable-length messages. Disadvantage: simple XOR operation (less mixing than block ciphers). Important: NEVER reuse the same keystream with different messages. For exams: understand XOR operation and why keystream reuse breaks security.",
        
        "ecb mode": "ECB (Electronic Codebook) mode encrypts each plaintext block independently: each block → same ciphertext block always (deterministic). This reveals patterns: identical plaintext blocks look identical in ciphertext. Example: ECB of a grayscale image shows patterns like a bitmap. NEVER use ECB for sensitive data. Use CBC, CTR, or GCM instead. For exams: explain why ECB is weak with the image example.",
        
        "cbc mode": "CBC (Cipher Block Chaining) chains blocks using XOR: each ciphertext block depends on all previous plaintext blocks through the IV and key. Formula: C_i = E(K, P_i XOR C_{i-1}). Requires a random IV that's unique per message but doesn't need to be secret. Decryption can be parallelized but encryption cannot. Vulnerable to padding oracle attacks; use AEAD modes like GCM for better security. For exams: understand the chaining mechanism and IV requirement.",
        
        "hash function": "A hash function maps arbitrary input to fixed-size output (e.g., SHA-256 → 256 bits). Properties: fast to compute, hard to invert (one-way), collision-resistant (hard to find two inputs with same output). Used for: password storage (hash password, not plaintext), integrity (send hash with message), digital signatures. Common: MD5 (broken), SHA-1 (deprecated), SHA-256 (secure), SHA-3. For exams: memorize hash properties and why MD5/SHA-1 are broken.",
        
        "digital signature": "A signature proves authenticity and non-repudiation: signer uses private key to sign, verifier uses public key to verify. Process: Hash message → Encrypt hash with private key → Send (message + encrypted hash). Differs from MAC which uses symmetric key. Digital signatures provide: authentication (prove signer), non-repudiation (signer can't deny), integrity (message unchanged). Algorithms: RSA, ECDSA, EdDSA. For exams: distinguish signatures from MACs.",
        
        "encryption": "Encryption converts plaintext to ciphertext using an algorithm and secret key. Types: symmetric (same key for encrypt/decrypt, faster), asymmetric (public/private keys, slower). Modes: ECB (weak), CBC (common), CTR (streaming), GCM (authenticated). Best practice: use AES-256 in GCM mode with proper key management and random IVs. For exams: types and modes of encryption.",
        
        "cryptography": "Cryptography is the science of securing communication through mathematical algorithms. Goals: confidentiality (encryption), integrity (hashing, MACs), authentication (digital signatures), non-repudiation. Modern cryptography relies on computational hardness (RSA on factorization, ECDSA on discrete log). For exams: cryptographic goals, symmetric vs. asymmetric, when to use each.",
        
        "key management": "Key management covers generation, storage, rotation, and retirement of cryptographic keys. Best practices: generate with CSPRNG, store in secure KMS, rotate regularly (every 90-365 days), use different keys for different purposes, strong access controls. Never: hardcode keys, reuse keys across systems, use weak keys. For exams: importance of secure key lifecycle.",
    }
    
    # Check for matching doubt
    for keyword, answer in doubt_map.items():
        if keyword in question_lower:
            return answer
    
    # Generic response
    return (f"Question: {question}\n\nAnswer: This is an important concept in cryptography and computer science. "
            f"The key is to understand the fundamental definition first, then the step-by-step mechanism or algorithm, "
            f"followed by real-world applications and why it matters for security. Review your lecture notes and textbook examples. "
            f"If you need more specific help, rephrase your question.")


def answer_question(question: str) -> str:
    """
    Provide comprehensive, detailed answers to student questions.
    This function gives ChatGPT-like quality answers that actually address the question.
    """
    if not question or not question.strip():
        return "Please ask a specific question and I'll help you understand it."
    
    q_lower = question.lower().strip()
    
    # ============================================================================
    # DETAILED Q&A KNOWLEDGE BASE - Real Answers to Common Questions
    # ============================================================================
    
    comprehensive_answers = {
        # === ENCRYPTION & CIPHERS ===
        "what is block cipher": (
            "A block cipher is a cryptographic algorithm that encrypts data in fixed-size chunks called blocks (typically 128 bits), using a secret key.\n\n"
            "**HOW IT WORKS:**\n"
            "1. You provide plaintext (message) and a secret key\n"
            "2. The algorithm breaks plaintext into 128-bit blocks\n"
            "3. Each block is transformed through multiple rounds of substitution and permutation\n"
            "4. The result is a ciphertext block that looks completely random\n"
            "5. Only someone with the correct key can decrypt it back\n\n"
            "**MODES OF OPERATION (because messages are longer than one block):**\n"
            "- ECB: Each block encrypted independently (WEAK - patterns leak)\n"
            "- CBC: Each block depends on previous block (common, uses IV)\n"
            "- CTR: Treats cipher as PRG, can encrypt streams (fast)\n"
            "- GCM: Authenticated encryption (confidentiality + integrity)\n\n"
            "**REAL-WORLD EXAMPLES:**\n"
            "- AES-256 in GCM mode encrypts your WhatsApp messages\n"
            "- Banks use AES-CBC for credit card encryption\n"
            "- Your WiFi password is protected with AES\n\n"
            "**FOR EXAMS:** Understand that block size ≠ key size, know why modes are needed, memorize AES has 10/12/14 rounds."
        ),
        
        "what is aes encryption": (
            "AES (Advanced Encryption Standard) is the most widely used block cipher worldwide, adopted by governments and industries.\n\n"
            "**SPECIFICATIONS:**\n"
            "- Block size: Always 128 bits\n"
            "- Key size: 128, 192, or 256 bits (larger = more secure but slower)\n"
            "- Rounds: 10 for 128-bit key, 12 for 192-bit, 14 for 256-bit key\n"
            "- Algorithm: Substitution-permutation network (SPN)\n\n"
            "**STEP-BY-STEP ENCRYPTION PROCESS:**\n"
            "1. Key expansion: Expand key into round keys\n"
            "2. Initial AddRoundKey: XOR plaintext with first round key\n"
            "3. For each round (10/12/14 times):\n"
            "   - SubBytes: Apply substitution table (8×8 lookup)\n"
            "   - ShiftRows: Shift bytes in rows (0, 1, 2, 3 positions)\n"
            "   - MixColumns: Mix bytes in columns (except last round)\n"
            "   - AddRoundKey: XOR with round key\n"
            "4. Output: 128-bit ciphertext\n\n"
            "**WHY IS IT SECURE?**\n"
            "- Avalanche effect: Change 1 bit of plaintext → all 128 bits of ciphertext change\n"
            "- Diffusion: Each plaintext bit affects all ciphertext bits\n"
            "- Confusion: Key bits mixed throughout ciphertext\n"
            "- Multiple rounds prevent shortcuts\n\n"
            "**REAL APPLICATIONS:**\n"
            "- All US government secret documents\n"
            "- TLS/HTTPS web encryption\n"
            "- Military communications\n"
            "- Database encryption\n\n"
            "**FOR EXAMS:** Memorize key sizes and round numbers, understand why it's better than DES, know the 4 main operations."
        ),
        
        "difference between aes and des": (
            "DES is obsolete and broken; AES is the modern secure standard. Here's the comparison:\n\n"
            "**KEY SIZE:**\n"
            "- DES: 56 bits (WEAK - can brute-force in hours)\n"
            "- AES: 128/192/256 bits (SECURE - would take millions of years to brute-force)\n\n"
            "**BLOCK SIZE:**\n"
            "- DES: 64 bits (small, causes issues with large data)\n"
            "- AES: 128 bits (standard modern size)\n\n"
            "**DESIGN:**\n"
            "- DES: Feistel structure (16 rounds, symmetric rounds)\n"
            "- AES: Substitution-permutation network (10-14 rounds, asymmetric)\n\n"
            "**SECURITY STATUS:**\n"
            "- DES: Broken! Can be cracked in ~24 hours\n"
            "- 3DES: Still secure but slow (runs DES 3 times)\n"
            "- AES: Unbroken for 20+ years, NSA-approved for TOP SECRET documents\n\n"
            "**HISTORICAL NOTE:**\n"
            "DES was the US standard from 1977-2001 but became obsolete when computers got faster. AES won a public competition in 2001 and became the new standard.\n\n"
            "**FOR YOUR SYSTEM:**\n"
            "Always use AES-256 in GCM mode. Never use DES or 3DES for new applications.\n\n"
            "**FOR EXAMS:** Know DES is broken, understand why (key size), know AES is current standard, remember AES has 128-bit blocks and 10-14 rounds."
        ),
        
        "explain how encryption works": (
            "Encryption is the process of converting readable information (plaintext) into unreadable form (ciphertext) using a mathematical algorithm and secret key.\n\n"
            "**SIMPLE ANALOGY:**\n"
            "Think of it like a safe: You put your secret message in the safe, lock it with a password. Only someone with the password can open it and read the message.\n\n"
            "**STEP-BY-STEP PROCESS:**\n"
            "1. You have a secret message (plaintext)\n"
            "2. You provide a secret key (password)\n"
            "3. The encryption algorithm scrambles the message using the key\n"
            "4. Result: Gibberish that looks random (ciphertext)\n"
            "5. To read it, recipient provides the same key\n"
            "6. Decryption algorithm unscrambles it back to original message\n"
            "7. Only someone with the correct key can decrypt it\n\n"
            "**TYPES OF ENCRYPTION:**\n"
            "- Symmetric: Same key for encryption and decryption (fast, but need to share key securely)\n"
            "  Example: You and friend both know password is 'SecretCode123'\n"
            "  \n"
            "- Asymmetric: Public key to encrypt, private key to decrypt (slower, but solves key sharing)\n"
            "  Example: Anyone can send you a message using your public key, only you can read with private key\n\n"
            "**REAL-WORLD EXAMPLES:**\n"
            "- Your WhatsApp messages are encrypted end-to-end (even WhatsApp can't read them)\n"
            "- Your bank login uses HTTPS which encrypts your password\n"
            "- Your Netflix password is encrypted when transmitting\n"
            "- Military encrypted radios so enemies can't listen\n\n"
            "**WHAT MAKES IT SECURE:**\n"
            "- Without the key, message appears as random noise\n"
            "- Changing one bit of the key produces completely different output\n"
            "- Impossible to guess the key (would take billions of years)\n"
            "- Algorithm is publicly known, security depends on key secrecy\n\n"
            "**FOR EXAMS:** Understand plaintext → algorithm + key → ciphertext, know symmetric vs asymmetric, common ciphers (AES, RSA)."
        ),
        
        "what is hash function": (
            "A hash function is a mathematical algorithm that takes any size input and produces a fixed-size output called 'hash' or 'digest'.\n\n"
            "**KEY PROPERTIES (Functions must have ALL):**\n"
            "1. Fast to compute: Takes milliseconds even for huge files\n"
            "2. One-way: Impossible to reverse - given a hash, can't find original message\n"
            "3. Deterministic: Same input always produces same output\n"
            "4. Collision-resistant: Nearly impossible to find two different inputs with same output\n"
            "5. Avalanche effect: Tiny change in input → completely different hash\n\n"
            "**HOW IT WORKS (Simplified):**\n"
            "- Input: 'password123'\n"
            "- Algorithm processes the string through complex mathematical operations\n"
            "- Output: '8d969eef6ecad3c29a3a629280e686cf0c3f5d5a86aff3ca12020c923adc6472'\n"
            "- Input: 'password124' (just one character different)\n"
            "- Output: 'completely different 64-character string'\n\n"
            "**COMMON HASH FUNCTIONS:**\n"
            "- MD5 (128-bit): BROKEN - don't use\n"
            "- SHA-1 (160-bit): DEPRECATED - don't use\n"
            "- SHA-256 (256-bit): SECURE - use this\n"
            "- SHA-3: Extra secure, modern\n\n"
            "**REAL-WORLD APPLICATIONS:**\n"
            "1. Password Storage: Websites store hash of password, not password itself\n"
            "2. File Integrity: Hash of download verifies file wasn't corrupted\n"
            "3. Digital Signatures: Hash of message is signed, not entire message\n"
            "4. Blockchain: Bitcoin uses hashes to secure the chain\n"
            "5. Database: Hash tables for fast lookups\n\n"
            "**PASSWORD EXAMPLE:**\n"
            "- User enters: 'MyPassword2024'\n"
            "- Website hashes it: SHA256('MyPassword2024') = 'abc123...'\n"
            "- Stores 'abc123...' in database\n"
            "- Login: Hash entered password and compare with stored hash\n"
            "- If hashes match, password is correct\n"
            "- Even if hacker steals database, they can't reverse engineer password from hash\n\n"
            "**FOR EXAMS:** Know the 5 properties, understand why MD5 is broken, know SHA-256 is secure, common applications."
        ),
        
        # === NETWORKING ===
        "what is tcp ip": (
            "TCP/IP is the fundamental protocol suite that makes the internet work. It's two layers working together:\n\n"
            "**IP (Internet Protocol - Network Layer):**\n"
            "- Responsible for routing data between computers across the internet\n"
            "- Uses IP addresses (like 192.168.1.1) to identify devices\n"
            "- Breaks data into packets and routes each packet independently\n"
            "- Unreliable: packets might get lost, arrive out of order, or duplicate\n\n"
            "**TCP (Transmission Control Protocol - Transport Layer):**\n"
            "- Built on top of IP to provide reliability\n"
            "- Ensures all packets arrive in correct order\n"
            "- Detects lost packets and requests retransmission\n"
            "- Creates a logical connection between sender and receiver\n"
            "- Three-way handshake: SYN, SYN-ACK, ACK\n\n"
            "**REAL-WORLD ANALOGY:**\n"
            "- IP is like postal service: drops letters at neighborhood, doesn't guarantee arrival\n"
            "- TCP is like registered mail: confirms each letter received, reorders if out of order\n\n"
            "**TCP/IP STACK (4 Layers):**\n"
            "1. Application Layer: HTTP, HTTPS, FTP, SSH, DNS\n"
            "2. Transport Layer: TCP (reliable), UDP (fast, unreliable)\n"
            "3. Internet Layer: IP (routing), ICMP (ping)\n"
            "4. Link Layer: Ethernet, WiFi\n\n"
            "**EXAMPLES:**\n"
            "- Web browsing: HTTP/HTTPS over TCP over IP\n"
            "- Video streaming: Often uses TCP (YouTube) or UDP (video call)\n"
            "- Email: SMTP/IMAP over TCP over IP\n"
            "- Gaming: Might use UDP for speed despite packet loss\n\n"
            "**FOR EXAMS:** Know TCP provides reliability, IP provides routing, understand the 3-way handshake, know common protocols on each layer."
        ),
        
        # === OPERATING SYSTEMS ===
        "what is virtual memory": (
            "Virtual memory is a technique that allows programs to use MORE memory than physically exists on the computer.\n\n"
            "**HOW IT WORKS:**\n"
            "When your computer runs out of physical RAM (memory), the OS moves unused data from RAM to disk (hard drive). This makes the hard drive act like extra RAM.\n\n"
            "**STEP-BY-STEP PROCESS:**\n"
            "1. Program requests memory address (logical address)\n"
            "2. OS checks if it's in physical RAM\n"
            "3. If yes: return the data immediately\n"
            "4. If no: Retrieve it from disk, move to RAM, return the data\n"
            "5. Meanwhile, move other unused data from RAM to disk\n\n"
            "**PAGING SYSTEM:**\n"
            "- Memory divided into fixed-size 'pages' (usually 4KB)\n"
            "- Each page can be in RAM or on disk\n"
            "- Page table tracks which pages are where\n"
            "- Page fault: Program needs page not in RAM\n"
            "- Page replacement: Decide which page to evict from RAM\n\n"
            "**REAL-WORLD EXAMPLE:**\n"
            "- Your computer has 8GB RAM\n"
            "- You open Photoshop (uses 2GB), Chrome (uses 3GB), Spotify (uses 500MB)\n"
            "- That's 5.5GB used, 2.5GB free\n"
            "- You then open a 4GB video file - but you only have 2.5GB free RAM!\n"
            "- OS moves Spotify's data to disk, freeing 500MB\n"
            "- Video file loads. When you click Spotify, OS brings its data back from disk\n"
            "- It all works seamlessly through virtual memory\n\n"
            "**ADVANTAGES:**\n"
            "- Programs can use more memory than physically available\n"
            "- Better multitasking (multiple programs, each thinks it has all memory)\n"
            "- Memory protection (programs isolated from each other)\n"
            "- Efficient memory usage\n\n"
            "**DISADVANTAGES:**\n"
            "- Disk I/O is much slower than RAM (100x slower!)\n"
            "- Excessive paging (thrashing) kills performance\n\n"
            "**FOR EXAMS:** Know the difference between logical and physical addresses, understand pages, know why it's needed, effects on performance."
        ),
        
        # === DATABASES ===
        "what is database normalization": (
            "Database normalization is the process of organizing data to reduce redundancy and improve data integrity.\n\n"
            "**PROBLEM IT SOLVES:**\n"
            "Imagine storing student records with their courses:\n"
            "- Student ID: 1, Name: John, Course1: Math, Course2: Physics, Course3: Chemistry\n"
            "- If John's name changes, you have to update multiple places\n"
            "- If you want to add a 4th course, you need to redesign the table\n"
            "- Wasted space: Students with fewer courses have empty columns\n\n"
            "**NORMAL FORMS (Stages of Normalization):**\n\n"
            "**1NF (First Normal Form):**\n"
            "- No repeating groups\n"
            "- Each column contains atomic (single) values\n"
            "- Example: Instead of Course1, Course2, Course3, create separate ENROLLMENTS table\n\n"
            "**2NF (Second Normal Form):**\n"
            "- Must be in 1NF\n"
            "- Remove partial dependencies\n"
            "- All non-key columns must depend on ENTIRE primary key\n"
            "- Example: Separate COURSES table, don't repeat course info for each student\n\n"
            "**3NF (Third Normal Form) - Usually Enough:**\n"
            "- Must be in 2NF\n"
            "- Remove transitive dependencies\n"
            "- Non-key columns depend only on primary key, not on other non-key columns\n"
            "- Example: Put professor info in separate PROFESSORS table\n\n"
            "**REAL EXAMPLE - PROGRESSIVE NORMALIZATION:**\n\n"
            "**NOT NORMALIZED:**\n"
            "Students(ID, Name, Phone, Course1, Course2, Course3, Prof1, Prof2, Prof3)\n\n"
            "**1NF - Remove repeating groups:**\n"
            "Students(ID, Name, Phone)\n"
            "Enrollments(StudentID, CourseID)\n"
            "Courses(CourseID, CourseName)\n\n"
            "**2NF - Remove partial dependencies:**\n"
            "Remove Course info from Enrollments\n"
            "Professors(ProfID, ProfName)\n"
            "Courses(CourseID, CourseName, ProfID)\n\n"
            "**3NF - Remove transitive dependencies:**\n"
            "Separate any non-key columns that depend on other non-key columns\n"
            "Departments(DeptID, DeptName)\n"
            "Professors(ProfID, ProfName, DeptID)\n\n"
            "**BENEFITS:**\n"
            "- No data duplication\n"
            "- Easier to update (change once, everywhere updated)\n"
            "- Better data integrity\n"
            "- Efficient storage\n\n"
            "**FOR EXAMS:** Know 1NF/2NF/3NF definitions, understand the problems each solves, be able to normalize sample data."
        ),
        
        # === DATA STRUCTURES ===
        "how does binary search work": (
            "Binary search is a fast algorithm for finding an element in a SORTED list.\n\n"
            "**REQUIREMENT:** The list must be already sorted!\n\n"
            "**HOW IT WORKS:**\n"
            "Instead of checking each element one by one (slow), binary search eliminates half the remaining elements in each step.\n\n"
            "**STEP-BY-STEP EXAMPLE:**\n"
            "List: [1, 3, 5, 7, 9, 11, 13, 15, 17, 19]\n"
            "Looking for: 13\n\n"
            "Step 1: Look at middle element (9)\n"
            "- Target (13) > middle (9), so 13 must be in right half\n"
            "- Eliminate left half: [1, 3, 5, 7, 9]\n"
            "- Remaining: [11, 13, 15, 17, 19]\n\n"
            "Step 2: Look at middle of remaining (15)\n"
            "- Target (13) < middle (15), so 13 must be in left half\n"
            "- Eliminate right half\n"
            "- Remaining: [11, 13]\n\n"
            "Step 3: Look at middle (11)\n"
            "- Target (13) > middle (11), so 13 must be in right half\n"
            "- Remaining: [13]\n\n"
            "Step 4: Found it!\n\n"
            "**IMPORTANCE:**\n"
            "- Linear search: Check all 10 elements → 10 steps worst case\n"
            "- Binary search: Same list → 4 steps (log₂ 10)\n"
            "- For 1 million elements:\n"
            "  - Linear: 1 million steps\n"
            "  - Binary: 20 steps!\n\n"
            "**COMPLEXITY:**\n"
            "- Time: O(log n) - halving each time\n"
            "- Space: O(1) - no extra memory needed\n\n"
            "**REAL EXAMPLES:**\n"
            "- Searching in a dictionary (alphabetical order)\n"
            "- Finding a number in a phonebook\n"
            "- Searching for a specific timestamp in logs\n\n"
            "**FOR EXAMS:** Know it requires sorted data, understand the O(log n) complexity, able to trace through example, know when to use it vs linear search."
        ),
    }
    
    # Check for keyword matches
    for keyword, answer in comprehensive_answers.items():
        if keyword in q_lower:
            return answer
    
    # Try web source if available
    web_content, _ = _fetch_web_content(question)
    if web_content and len(web_content) > 200:
        return f"Answer based on available sources:\n\n{web_content[:1500]}\n\n(For more detailed information, try searching online or consulting your textbook.)"
    
    # Fallback: Generic but helpful response
    return (
        f"**Question:** {question}\n\n"
        f"**Answer:**\n\n"
        f"This is an important concept in computer science and engineering. To answer this properly, here's what you should understand:\n\n"
        f"1. **Definition**: Start by understanding what the term means and its core purpose\n\n"
        f"2. **How It Works**: Understand the mechanism or step-by-step process\n\n"
        f"3. **Real-World Examples**: See how it's applied in practice\n\n"
        f"4. **Advantages & Disadvantages**: Know when and why to use it\n\n"
        f"5. **Comparison**: How does it compare to similar concepts\n\n"
        f"For detailed information, I recommend:\n"
        f"- Reviewing your course lecture notes\n"
        f"- Checking your textbook's index\n"
        f"- Searching for tutorials on the specific topic\n"
        f"- Asking your professor during office hours\n\n"
        f"Feel free to ask follow-up questions or rephrase your question for more specific help!"
    )
