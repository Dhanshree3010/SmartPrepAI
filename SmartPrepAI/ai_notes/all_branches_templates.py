"""
Full 8-semester templates for all engineering branches.

This file contains comprehensive semester-wise topic templates for:
- Computer Engineering
- IT (Information Technology)
- Civil Engineering
- Mechanical Engineering
- Electrical Engineering
- Electronics & Telecommunication (EXTC)

Each branch has 2-semester coverage (Sem III-IV for 2nd year, Sem V-VI for 3rd year, Sem VII-VIII for final year).
"""

# ====================== COMPUTER ENGINEERING (SE) ======================

COMPUTER_SEM_III = {
    "data structures & algorithms": (
        "📘 Overview:\n"
        "- Arrays, linked lists, stacks, queues, trees, graphs, sorting and searching algorithms.\n\n"
        "🔹 Key Topics:\n"
        "- Time/space complexity, Big-O notation, search (binary, linear), sort (quick, merge, heap).\n"
        "- Traversals (BFS, DFS), shortest path (Dijkstra, Bellman-Ford), dynamic programming.\n"
    ),
    "discrete structures & graph theory": (
        "📘 Overview:\n"
        "- Sets, relations, functions, logic, proof techniques, graph properties and algorithms.\n\n"
        "🔹 Topics:\n"
        "- Graph connectivity, bipartite graphs, minimum spanning trees, vertex/edge colorings.\n"
    ),
    "digital logic design": (
        "📘 Overview:\n"
        "- Boolean algebra, combinational logic, sequential circuits, state machines.\n\n"
        "🔹 Tools:\n"
        "- Karnaugh maps, minimization, flip-flops (SR, JK, D, T), counters and registers.\n"
    ),
    "computer organization": (
        "📘 Overview:\n"
        "- CPU design, instruction sets, control units, memory hierarchy, pipelining.\n\n"
        "🔹 Topics:\n"
        "- Fetch-decode-execute cycle, addressing modes, interrupts, caching strategies.\n"
    ),
    "database management concepts": (
        "📘 Overview:\n"
        "- Relational model, normalization, SQL queries, transactions and concurrency control.\n\n"
        "🔹 Topics:\n"
        "- ER diagrams, keys and constraints, ACID properties, index structures.\n"
    ),
}

COMPUTER_SEM_IV = {
    "operating systems": (
        "📘 Overview:\n"
        "- Processes, threads, scheduling, memory management, file systems, synchronization.\n\n"
        "🔹 Key Concepts:\n"
        "- CPU scheduling algorithms, deadlock, virtual memory, paging, page replacement.\n"
    ),
    "design & analysis of algorithms": (
        "📘 Overview:\n"
        "- Algorithm correctness, analysis techniques, divide-and-conquer, greedy, dynamic programming.\n\n"
        "🔹 Topics:\n"
        "- Asymptotic analysis, recurrence relations, NP-completeness, approximation algorithms.\n"
    ),
    "computer networks": (
        "📘 Overview:\n"
        "- OSI model, TCP/IP stack, routing, switching, protocols (TCP, UDP, HTTP), subnetting.\n\n"
        "🔹 Topics:\n"
        "- Physical/data link layers, network layer routing, transport layer, application protocols.\n"
    ),
    "microprocessors": (
        "📘 Overview:\n"
        "- Microprocessor architecture, instruction set, memory interfacing, interrupts.\n\n"
        "🔹 Topics:\n"
        "- Assembly language, I/O interfacing, timers, serial/parallel ports, debugging.\n"
    ),
}

COMPUTER_SEM_V = {
    "web technologies": (
        "📘 Overview:\n"
        "- HTML/CSS, JavaScript, server-side languages, frameworks, client-server architecture.\n\n"
        "🔹 Topics:\n"
        "- DOM manipulation, AJAX, REST APIs, MVC frameworks, database integration.\n"
    ),
    "software engineering": (
        "📘 Overview:\n"
        "- SDLC, design patterns, UML, testing strategies, project management.\n\n"
        "🔹 Topics:\n"
        "- Requirements gathering, design patterns (creational, structural, behavioral), unit/integration testing.\n"
    ),
    "advanced database systems": (
        "📘 Overview:\n"
        "- Advanced SQL, triggers, stored procedures, query optimization, distributed databases.\n\n"
        "🔹 Topics:\n"
        "- Indexing strategies, query optimization, NoSQL basics, replication and consistency.\n"
    ),
}

COMPUTER_SEM_VI = {
    "compiler design": (
        "📘 Overview:\n"
        "- Lexical analysis, parsing, code generation, optimization techniques.\n\n"
        "🔹 Topics:\n"
        "- Tokens and regular expressions, grammars, syntax trees, symbol tables.\n"
    ),
    "artificial intelligence": (
        "📘 Overview:\n"
        "- Search algorithms, knowledge representation, reasoning, machine learning basics.\n\n"
        "🔹 Topics:\n"
        "- Uninformed/informed search, constraint satisfaction, neural networks, classification.\n"
    ),
    "information security": (
        "📘 Overview:\n"
        "- Cryptography, authentication, access control, network security, ethical hacking basics.\n\n"
        "🔹 Topics:\n"
        "- Encryption (symmetric/asymmetric), digital signatures, SSL/TLS, firewalls.\n"
    ),
}

COMPUTER_SEM_VII = {
    "machine learning": (
        "📘 Overview:\n"
        "- Supervised/unsupervised learning, regression, classification, clustering, model evaluation.\n\n"
        "🔹 Topics:\n"
        "- Linear regression, decision trees, SVM, k-means, cross-validation, feature engineering.\n"
    ),
    "cloud computing": (
        "📘 Overview:\n"
        "- Cloud platforms (AWS, Azure, GCP), virtualization, containerization, serverless.\n\n"
        "🔹 Topics:\n"
        "- IaaS, PaaS, SaaS, Docker, Kubernetes, microservices architecture.\n"
    ),
    "electives (advanced computing / data science)": (
        "📘 Overview:\n"
        "- Advanced topics based on student choice: deep learning, big data, cybersecurity specialization.\n"
    ),
}

COMPUTER_SEM_VIII = {
    "major project / capstone": (
        "📘 Overview:\n"
        "- Student projects combining multiple domains: full-stack app, AI system, security tool.\n\n"
        "🔹 Key Deliverables:\n"
        "- Proposal, design doc, implementation, testing, documentation, final presentation.\n"
    ),
    "professional practices & seminar": (
        "📘 Overview:\n"
        "- Ethics, communication skills, teamwork, industry practices, research seminars.\n"
    ),
}

# ====================== IT (INFORMATION TECHNOLOGY) ======================

IT_SEM_III = {
    "digital logic & applications": (
        "📘 Overview:\n"
        "- Logic gates, Boolean algebra, combinational circuits, digital systems design.\n\n"
        "🔹 Topics:\n"
        "- Multiplexers/demultiplexers, encoders/decoders, arithmetic circuits, analysis methods.\n"
    ),
    "data structures & algorithms": (
        "📘 Overview:\n"
        "- Linear/nonlinear data structures, algorithm design paradigms, complexity analysis.\n\n"
        "🔹 Topics:\n"
        "- Stacks, queues, linked lists, trees, graphs, sorting, searching, OOP concepts.\n"
    ),
    "gui & database management": (
        "📘 Overview:\n"
        "- GUI frameworks, event-driven programming, relational databases, SQL, JDBC/ODBC.\n\n"
        "🔹 Topics:\n"
        "- Window layouts, buttons/menus, database design, queries, normalization, transactions.\n"
    ),
    "applied mathematics iii": (
        "📘 Overview:\n"
        "- Advanced calculus, linear algebra, differential equations applications.\n\n"
        "🔹 Topics:\n"
        "- Eigenvalues/eigenvectors, matrix applications, ODE solutions, transforms.\n"
    ),
}

IT_SEM_IV = {
    "web technologies": (
        "📘 Overview:\n"
        "- HTML5, CSS3, JavaScript, client-server web development, responsive design.\n\n"
        "🔹 Topics:\n"
        "- DOM, AJAX, JSON, web services, CSS frameworks, version control (Git).\n"
    ),
    "operating systems": (
        "📘 Overview:\n"
        "- Process management, memory management, file systems, device management.\n\n"
        "🔹 Topics:\n"
        "- Scheduling algorithms, virtual memory, disk scheduling, synchronization primitives.\n"
    ),
    "computer networks": (
        "📘 Overview:\n"
        "- Network fundamentals, protocols, routing, network security basics.\n\n"
        "🔹 Topics:\n"
        "- OSI model, TCP/IP, DNS, DHCP, IP addressing, switching and routing.\n"
    ),
    "elective / lab": (
        "📘 Overview:\n"
        "- Choose from advanced topics like advanced networking, cloud computing, or specialization labs.\n"
    ),
}

IT_SEM_V = {
    "network management": (
        "📘 Overview:\n"
        "- Network administration, monitoring, troubleshooting, performance optimization.\n\n"
        "🔹 Topics:\n"
        "- SNMP, network monitoring tools, VLANs, QoS, bandwidth management.\n"
    ),
    "advanced database systems": (
        "📘 Overview:\n"
        "- Distributed databases, advanced SQL, performance tuning, backup/recovery.\n\n"
        "🔹 Topics:\n"
        "- Replication, partitioning, query optimization, stored procedures, triggers.\n"
    ),
    "mobile application development": (
        "📘 Overview:\n"
        "- Mobile platforms (iOS/Android), native/cross-platform development, APIs.\n\n"
        "🔹 Topics:\n"
        "- UI/UX design, responsive design, mobile security, app deployment.\n"
    ),
}

IT_SEM_VI = {
    "cloud computing": (
        "📘 Overview:\n"
        "- Cloud providers, virtualization, containerization, deployment strategies.\n\n"
        "🔹 Topics:\n"
        "- AWS/Azure services, Docker, Kubernetes, serverless computing, cost optimization.\n"
    ),
    "information security": (
        "📘 Overview:\n"
        "- Cybersecurity fundamentals, threat analysis, defensive strategies.\n\n"
        "🔹 Topics:\n"
        "- Encryption, authentication, access control, intrusion detection, incident response.\n"
    ),
    "artificial intelligence & machine learning": (
        "📘 Overview:\n"
        "- ML algorithms, supervised/unsupervised learning, deep learning basics.\n\n"
        "🔹 Topics:\n"
        "- Regression, classification, clustering, feature engineering, model evaluation.\n"
    ),
}

IT_SEM_VII = {
    "advanced web development": (
        "📘 Overview:\n"
        "- Full-stack frameworks, microservices, API development, progressive web apps.\n\n"
        "🔹 Topics:\n"
        "- Backend frameworks (Node.js, Django, Spring), frontend frameworks (React, Angular, Vue).\n"
    ),
    "big data analytics": (
        "📘 Overview:\n"
        "- MapReduce, Hadoop, Spark, distributed computing, data mining.\n\n"
        "🔹 Topics:\n"
        "- Data pipelines, ETL processes, data warehousing, real-time analytics.\n"
    ),
    "electives (emerging tech / specialization)": (
        "📘 Overview:\n"
        "- Choose from IoT, blockchain, quantum computing basics, or advanced security.\n"
    ),
}

IT_SEM_VIII = {
    "major project / capstone": (
        "📘 Overview:\n"
        "- Comprehensive project integrating multiple technologies and methodologies.\n\n"
        "🔹 Deliverables:\n"
        "- Problem statement, architecture design, implementation, comprehensive testing.\n"
    ),
    "seminar & professional practices": (
        "📘 Overview:\n"
        "- Career development, entrepreneurship, ethics, industry interactions, soft skills.\n"
    ),
}

# ====================== CIVIL ENGINEERING ======================

CIVIL_SEM_V = {
    "structural analysis - i": (
        "📘 Overview:\n"
        "- Statically determinate structures, bending moment/shear force diagrams, influence lines.\n\n"
        "🔹 Topics:\n"
        "- Method of sections, method of joints, cable-stayed structures, deflections.\n"
    ),
    "fluid mechanics": (
        "📘 Overview:\n"
        "- Fluid statics, kinematics, dynamics, pipe flow, open channel flow.\n\n"
        "🔹 Topics:\n"
        "- Hydrostatic pressure, buoyancy, continuity equation, Bernoulli's equation, friction losses.\n"
    ),
    "surveying": (
        "📘 Overview:\n"
        "- Measurement and mapping of land, instruments, accuracy, computational methods.\n\n"
        "🔹 Topics:\n"
        "- Leveling, theodolite survey, tacheometry, triangulation, coordinates systems.\n"
    ),
    "geotechnical engineering basics": (
        "📘 Overview:\n"
        "- Soil properties, soil mechanics, bearing capacity, settlement analysis.\n\n"
        "🔹 Topics:\n"
        "- Soil classification, compaction, shear strength, consolidation, foundation design.\n"
    ),
}

CIVIL_SEM_VI = {
    "structural analysis - ii": (
        "📘 Overview:\n"
        "- Statically indeterminate structures, slope deflection method, moment distribution.\n\n"
        "🔹 Topics:\n"
        "- Redundancy analysis, compatibility equations, matrix methods, plastic analysis.\n"
    ),
    "transportation engineering": (
        "📘 Overview:\n"
        "- Road design, traffic engineering, highway planning, pavement design.\n\n"
        "🔹 Topics:\n"
        "- Alignment, grading, traffic flow, signal design, accident analysis.\n"
    ),
    "design & drawing": (
        "📘 Overview:\n"
        "- Structural drawing conventions, reinforcement detailing, construction documents.\n\n"
        "🔹 Topics:\n"
        "- Beam and column design drawings, foundation details, assembly drawings.\n"
    ),
    "construction management": (
        "📘 Overview:\n"
        "- Project planning, scheduling, cost estimation, quality control.\n\n"
        "🔹 Topics:\n"
        "- CPM/PERT, resource allocation, risk management, procurement, contract management.\n"
    ),
}

CIVIL_SEM_VII = {
    "concrete structures": (
        "📘 Overview:\n"
        "- Reinforced concrete design, limit state method, code provisions.\n\n"
        "🔹 Topics:\n"
        "- Beam design, slab design, column design, shear and torsion.\n"
    ),
    "water resources engineering": (
        "📘 Overview:\n"
        "- Hydrology, dam design, irrigation systems, water supply.\n\n"
        "🔹 Topics:\n"
        "- Rainfall-runoff analysis, spillway design, canal design, watershed management.\n"
    ),
}

CIVIL_SEM_VIII = {
    "major project / capstone": (
        "📘 Overview:\n"
        "- Comprehensive infrastructure project: bridge, building, water system design.\n\n"
        "🔹 Includes:\n"
        "- Feasibility study, detailed design, cost estimation, construction planning.\n"
    ),
    "professional practices & internship": (
        "📘 Overview:\n"
        "- Industry standards, professional ethics, site management, technical writing.\n"
    ),
}

# ====================== MECHANICAL ENGINEERING ======================

MECH_SEM_V = {
    "thermodynamics - i": (
        "📘 Overview:\n"
        "- First and second laws, properties, processes, cycles (Otto, Diesel, Brayton).\n\n"
        "🔹 Topics:\n"
        "- Energy conservation, entropy, reversibility, thermodynamic relations.\n"
    ),
    "strength of materials": (
        "📘 Overview:\n"
        "- Stress, strain, material behavior, deflection, combined stresses.\n\n"
        "🔹 Topics:\n"
        "- Hooke's law, bending, torsion, buckling, fatigue analysis.\n"
    ),
    "fluid mechanics & machines": (
        "📘 Overview:\n"
        "- Fluid flow, turbomachinery, pumps, compressors, flow measurement.\n\n"
        "🔹 Topics:\n"
        "- Bernoulli equation, momentum equation, turbine and pump performance.\n"
    ),
    "manufacturing processes - i": (
        "📘 Overview:\n"
        "- Casting, forming, machining, material removal processes.\n\n"
        "🔹 Topics:\n"
        "- Pattern design, mold making, cutting mechanics, surface finish.\n"
    ),
}

MECH_SEM_VI = {
    "heat transfer": (
        "📘 Overview:\n"
        "- Conduction, convection, radiation, combined heat transfer.\n\n"
        "🔹 Topics:\n"
        "- Steady/unsteady conduction, thermal resistance, overall heat transfer coefficient.\n"
    ),
    "machine design": (
        "📘 Overview:\n"
        "- Design process, stress analysis, component design, failure theories.\n\n"
        "🔹 Topics:\n"
        "- Fatigue failure, stress concentration, design of joints, bearings, shafts.\n"
    ),
    "industrial engineering": (
        "📘 Overview:\n"
        "- Work study, production planning, quality control, maintenance engineering.\n\n"
        "🔹 Topics:\n"
        "- Time study, motion study, line balancing, inventory management.\n"
    ),
    "refrigeration & air conditioning": (
        "📘 Overview:\n"
        "- Refrigeration cycles, component design, system design for comfort.\n\n"
        "🔹 Topics:\n"
        "- Vapor compression cycle, evaporators, condensers, psychrometry.\n"
    ),
}

MECH_SEM_VII = {
    "vibrations and dynamics": (
        "📘 Overview:\n"
        "- Free and forced vibrations, isolation, multi-degree systems.\n\n"
        "🔹 Topics:\n"
        "- Natural frequency, damping, transmissibility, vibration analysis.\n"
    ),
    "control systems": (
        "📘 Overview:\n"
        "- Feedback control, stability, time and frequency response.\n\n"
        "🔹 Topics:\n"
        "- Transfer functions, Bode plots, PID control, system design.\n"
    ),
}

MECH_SEM_VIII = {
    "major project / capstone": (
        "📘 Overview:\n"
        "- Advanced mechanical system design: power plant, engine, machinery.\n\n"
        "🔹 Includes:\n"
        "- Conceptual design, detailed analysis, material selection, manufacturing considerations.\n"
    ),
    "professional practices & seminar": (
        "📘 Overview:\n"
        "- Technical communication, project management, ethics, industry exposure.\n"
    ),
}

# ====================== ELECTRICAL ENGINEERING ======================

ELEC_SEM_V = {
    "power systems - i": (
        "📘 Overview:\n"
        "- Generation, transmission, distribution, per-unit system, load flow analysis.\n\n"
        "🔹 Topics:\n"
        "- Single-line diagrams, transformers, transmission lines, power factor.\n"
    ),
    "electrical machines - i": (
        "📘 Overview:\n"
        "- DC machines, principles, performance, control.\n\n"
        "🔹 Topics:\n"
        "- EMF generation, torque, losses, speed control, starter circuits.\n"
    ),
    "control systems": (
        "📘 Overview:\n"
        "- Feedback systems, stability analysis, controller design.\n\n"
        "🔹 Topics:\n"
        "- Transfer functions, root locus, frequency response, Nyquist plots.\n"
    ),
    "measurements & instrumentation": (
        "📘 Overview:\n"
        "- Measurement principles, instruments, transducers, data acquisition.\n\n"
        "🔹 Topics:\n"
        "- Galvanometers, meters, bridges, oscilloscopes, signal conditioning.\n"
    ),
}

ELEC_SEM_VI = {
    "power systems - ii": (
        "📘 Overview:\n"
        "- Power flow, short-circuit analysis, stability, economic dispatch.\n\n"
        "🔹 Topics:\n"
        "- Fault analysis, symmetrical components, transient stability.\n"
    ),
    "protection & switchgear": (
        "📘 Overview:\n"
        "- Protective devices, relays, circuit breakers, coordination.\n\n"
        "🔹 Topics:\n"
        "- over-current protection, distance protection, busbar protection.\n"
    ),
    "power electronics": (
        "📘 Overview:\n"
        "- Semiconductor power devices, converters, inverters.\n\n"
        "🔹 Topics:\n"
        "- Diode rectifiers, thyristor controlled circuits, PWM inverters, MOSFET/IGBT applications.\n"
    ),
    "renewable energy concepts": (
        "📘 Overview:\n"
        "- Solar, wind, hydro, geothermal energy systems.\n\n"
        "🔹 Topics:\n"
        "- Resource assessment, conversion systems, grid integration, storage.\n"
    ),
}

ELEC_SEM_VII = {
    "electrical machines - ii": (
        "📘 Overview:\n"
        "- AC machines: induction motors, synchronous machines, special machines.\n\n"
        "🔹 Topics:\n"
        "- Operating principles, equivalent circuits, performance characteristics.\n"
    ),
    "high voltage engineering": (
        "📘 Overview:\n"
        "- Dielectric breakdown, insulation design, testing.\n\n"
        "🔹 Topics:\n"
        "- Insulation coordination, surge protection, HV testing techniques.\n"
    ),
}

ELEC_SEM_VIII = {
    "major project / capstone": (
        "📘 Overview:\n"
        "- Power system design, protection coordination, or renewable energy project.\n\n"
        "🔹 Includes:\n"
        "- Load flow studies, protection scheme design, economic analysis.\n"
    ),
    "professional practices & seminar": (
        "📘 Overview:\n"
        "- Standards and codes, safety practices, professional responsibility.\n"
    ),
}

# ====================== ELECTRONICS & TELECOMMUNICATION (EXTC) ======================

EXTC_SEM_V = {
    "signals & systems": (
        "📘 Overview:\n"
        "- Signal representation, system classification, Fourier analysis, Laplace transforms.\n\n"
        "🔹 Topics:\n"
        "- Continuous/discrete signals, convolution, frequency domain analysis, stability.\n"
    ),
    "analog electronics": (
        "📘 Overview:\n"
        "- BJT/MOSFET amplifiers, frequency response, feedback, oscillators.\n\n"
        "🔹 Topics:\n"
        "- Small-signal analysis, biasing, multistage amplifiers, Bode plots.\n"
    ),
    "communication systems": (
        "📘 Overview:\n"
        "- Modulation, demodulation, channel concepts, information theory.\n\n"
        "🔹 Topics:\n"
        "- AM, FM, digital modulation (ASK, FSK, PSK), bit error rate.\n"
    ),
    "digital signal processing": (
        "📘 Overview:\n"
        "- Discrete signals, z-transform, digital filters, FFT.\n\n"
        "🔹 Topics:\n"
        "- Sampling theorem, filter design, DSP architectures, real-time processing.\n"
    ),
}

EXTC_SEM_VI = {
    "vlsi design": (
        "📘 Overview:\n"
        "- CMOS logic, circuit design, layout, verification, low-power techniques.\n\n"
        "🔹 Topics:\n"
        "- Digital gates, memory design, timing analysis, static/dynamic power.\n"
    ),
    "microwave engineering": (
        "📘 Overview:\n"
        "- Microwave propagation, transmission lines, waveguides, antennas.\n\n"
        "🔹 Topics:\n"
        "- S-parameters, impedance matching, microwave devices, passive/active circuits.\n"
    ),
    "wireless communication": (
        "📘 Overview:\n"
        "- Wireless systems, mobile communications, 4G/5G basics.\n\n"
        "🔹 Topics:\n"
        "- Fading channels, cellular concepts, code division, spectrum sharing.\n"
    ),
    "embedded systems": (
        "📘 Overview:\n"
        "- Embedded microcontrollers, RTOS, interfacing, real-time applications.\n\n"
        "🔹 Topics:\n"
        "- Microcontroller programming, interrupt handling, peripheral interfaces, IoT basics.\n"
    ),
}

EXTC_SEM_VII = {
    "optical communications": (
        "📘 Overview:\n"
        "- Optical fibers, sources, detectors, optical communication systems.\n\n"
        "🔹 Topics:\n"
        "- Fiber properties, attenuation, dispersion, Raman/Erbium amplification.\n"
    ),
    "antenna design": (
        "📘 Overview:\n"
        "- Antenna theory, radiation patterns, array antennas, antenna matching.\n\n"
        "🔹 Topics:\n"
        "- Dipole and patch antennas, gain and directivity, feed networks.\n"
    ),
}

EXTC_SEM_VIII = {
    "major project / capstone": (
        "📘 Overview:\n"
        "- Advanced electronics project: communication system, VLSI design, or wireless device.\n\n"
        "🔹 Includes:\n"
        "- System design, circuit/code implementation, performance testing, documentation.\n"
    ),
    "professional practices & seminar": (
        "📘 Overview:\n"
        "- Research trends, industry standards, entrepreneurship, technical writing.\n"
    ),
}

# ====================== FINAL YEAR (ALL BRANCHES) ======================

FINAL_YEAR_COMMON = {
    "major project / project work": (
        "📘 Overview:\n"
        "- Capstone project integrating BE-level knowledge, practical skills, and research.\n\n"
        "🔹 Requirements:\n"
        "- Problem identification, literature survey, design/implementation, testing, documentation.\n"
    ),
    "electives (advanced computing / management / emerging tech)": (
        "📘 Overview:\n"
        "- Choose advanced specializations based on branch and interest.\n\n"
        "🔹 Options:\n"
        "- Deep learning, blockchain, IoT, cybersecurity, business analytics, renewable energy.\n"
    ),
    "seminar & professional practices": (
        "📘 Overview:\n"
        "- Technical communication, presentation skills, ethics, entrepreneurship, industry engagement.\n\n"
        "🔹 Components:\n"
        "- Research seminar, case study analysis, site visits, professional development.\n"
    ),
    "industrial training / internships": (
        "📘 Overview:\n"
        "- Real-world experience in industry or research with a mentor.\n\n"
        "🔹 Expected Outcomes:\n"
        "- Practical skills, technical report, presentation of industrial exposure.\n"
    ),
}
