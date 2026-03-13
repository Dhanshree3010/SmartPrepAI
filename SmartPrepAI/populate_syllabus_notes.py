#!/usr/bin/env python3
"""
Populate syllabus_notes table with all 214 engineering topics and notes
across SPCC, CNS, Mobile Computing, AI, and IoT subjects.
"""

import sqlite3
from datetime import datetime

# All 214 syllabus notes with topic and detailed content
SYLLABUS_NOTES = [
    # SPCC - 42 topics
    ("Concept of System Software", "Definition: System software manages hardware and provides services for applications.\nExplanation: Sits between hardware and applications, offering resource management, abstraction, and APIs.\nWorking principle: Interfaces with hardware, schedules tasks, manages memory/I/O, and exposes services.\nExamples: Operating systems, assemblers, loaders, linkers, device drivers.\nApplications: Bootstrapping, development toolchains, embedded firmware.\nAdvantages: Improves hardware utilization and programmer productivity.\nDisadvantages: Increased system complexity and portability challenges.\nReal-world use case: Linux kernel managing processes and drivers."),
    ("Goals of System Software", "Definition: Objectives include efficiency, reliability, portability, and convenience.\nExplanation: Provide safe multiplexing of hardware and standard services.\nWorking principle: Implements policies (scheduling, memory allocation) and enforces protection.\nExamples: POSIX APIs, deterministic schedulers in RTOS.\nApplications: Real-time systems and servers.\nAdvantages: Standardized interfaces simplify development. Disadvantages: Performance/portability trade-offs."),
    ("System Program vs Application Program", "Definition: System programs provide OS services; applications solve end-user problems.\nExplanation: System programs run with privileged access; applications use those services in user mode.\nWorking principle: System programs handle resources; applications perform domain logic.\nExamples: Compiler (system) vs word processor (application).\nApplications: Development tools and utilities vs productivity software.\nAdvantages: Modular separation. Disadvantages: System complexity."),
    ("Assembler Introduction", "Definition: Translator converting assembly language into machine code.\nExplanation: Maps mnemonics to opcodes, resolves labels and addresses.\nWorking principle: Scans source, builds symbol/literal tables, generates object code with relocation info.\nExamples: GNU as, MASM.\nApplications: Bootloaders, embedded firmware.\nAdvantages: Efficient code. Disadvantages: Non-portable and error-prone."),
    ("Macro Processor Introduction", "Definition: Tool that expands macro invocations into code snippets.\nExplanation: Provides abstraction, code reuse, parameterization, and conditional expansion.\nWorking principle: Replace macro calls with instantiated bodies.\nExamples: Assembly directives, C preprocessor.\nApplications: Reducing repetitive code generation.\nAdvantages: Improves readability. Disadvantages: Can obscure control flow."),
    ("Loader Introduction", "Definition: System program that places executable into memory and prepares for execution.\nExplanation: Resolves relocations, sets up program segments, transfers control.\nWorking principle: Reads object files, performs address binding, loads into memory.\nExamples: Bootloaders (GRUB), dynamic loaders (ld.so).\nApplications: Program execution and dynamic library management.\nAdvantages: Modular programs. Disadvantages: Runtime overhead for dynamic features."),
    ("Linker Introduction", "Definition: Program combining object files and libraries into executables.\nExplanation: Resolves symbols across modules, allocates final addresses.\nWorking principle: Symbol resolution, relocation merging, section arrangement.\nExamples: GNU ld.\nApplications: Final build stage for programs.\nAdvantages: Modular development. Disadvantages: Link-time errors and incompatibilities."),
    ("Compiler Introduction", "Definition: Translator converting high-level language into lower-level code.\nExplanation: Analyzes source, checks semantics, optimizes, generates target code.\nWorking principle: Sequential phases: lexical, syntax, semantic analysis, optimization, code generation.\nExamples: GCC, Clang, javac.\nApplications: Producing optimized executables and cross-compilation.\nAdvantages: High performance and static analysis. Disadvantages: Complex implementation."),
    ("Interpreter Introduction", "Definition: Program directly executing source code without producing binary.\nExplanation: Parses and executes incrementally, supporting dynamic features.\nWorking principle: Read-eval loop or bytecode dispatch.\nExamples: CPython, Ruby MRI.\nApplications: Scripting and prototyping.\nAdvantages: Quick turnaround. Disadvantages: Slower execution."),
    ("Device Drivers", "Definition: System components controlling and interfacing with hardware devices.\nExplanation: Translate generic OS requests into device-specific operations.\nWorking principle: Implement device routines for init, I/O, interrupts, power management.\nExamples: Network and storage drivers.\nApplications: Hardware abstraction and peripheral control.\nAdvantages: Encapsulates hardware logic. Disadvantages: Kernel bugs risk."),
    ("Editors and Debuggers", "Definition: Editors modify source; debuggers inspect and control execution.\nExplanation: Editors provide syntax highlighting; debuggers offer breakpoints and state inspection.\nWorking principle: Debuggers map source to addresses using symbol info.\nExamples: VS Code, GDB, WinDbg.\nApplications: Development workflow and troubleshooting.\nAdvantages: Essential for productivity. Disadvantages: Learning curve and integration."),
    ("Assembly Language Programming", "Definition: Programming using mnemonics mapped to machine instructions.\nExplanation: Provides direct hardware control.\nWorking principle: Mnemonics assembled into machine code.\nExamples: x86 assembly for performance-critical loops.\nApplications: OS kernels, bootloaders, embedded code.\nAdvantages: Maximal control and efficiency. Disadvantages: Hard to maintain."),
    ("Structure of Assembler", "Definition: Components: scanner, parser, symbol/literal tables, code generator.\nExplanation: Modular design separates macro processing and code generation.\nWorking principle: Lexical analysis, directive handling, symbol resolution, object emission.\nApplications: Building custom assemblers.\nAdvantages: Maintainability. Disadvantages: Complexity for many features."),
    ("Single Pass Assembler", "Definition: Assembler producing object code in one scan.\nExplanation: Resolves addresses on-the-fly using forward reference techniques.\nWorking principle: Assign addresses and emit code; record unresolved refs.\nApplications: Resource-constrained systems.\nAdvantages: Faster and lower memory. Disadvantages: Complex forward handling."),
    ("Two Pass Assembler", "Definition: Assembler using two passes: first for symbol table, second for code generation.\nExplanation: First pass computes locations; second resolves addresses.\nWorking principle: Pass 1 scan and collect; Pass 2 emit code.\nApplications: Systems with complex directives.\nAdvantages: Simpler forward-reference handling. Disadvantages: Intermediate storage needed."),
    ("Assembler Design", "Definition: Principles for building reliable assemblers.\nExplanation: Addresses parsing, tables, error handling, optimization hooks.\nWorking principle: Modular layers separating analysis and emission.\nApplications: Custom toolchains for processors.\nAdvantages: Extensibility. Disadvantages: Complexity."),
    ("Symbol Table", "Definition: Data structure mapping symbolic names to addresses and attributes.\nExplanation: Stores symbol value, scope, storage class, relocation info.\nWorking principle: Insert definitions during pass 1; lookup during pass 2.\nExamples: Hash table or balanced tree.\nApplications: Name resolution in assemblers and linkers.\nAdvantages: Fast lookups. Disadvantages: Memory cost."),
    ("Literal Table", "Definition: Maps constant literals to allocated addresses.\nExplanation: Collects literals and pools them at section end.\nWorking principle: Accumulate literals and substitute addresses in code.\nApplications: Efficient constant handling.\nAdvantages: Avoids duplication. Disadvantages: Pool management needed."),
    ("Assembler for x86", "Definition: Assembler targeting x86 with variable-length instructions and complex addressing.\nExplanation: Handles prefixes, modR/M, SIB, and relocations.\nWorking principle: Parse mnemonics, encode bytes per format standards.\nExamples: NASM, MASM, GAS.\nApplications: System and performance code on x86.\nAdvantages: Powerful control. Disadvantages: Encoding complexity."),
    ("Macro Definition", "Definition: Named template of code with parameter placeholders.\nExplanation: Provides abstraction and reuse for patterns.\nWorking principle: Store definition with placeholders.\nApplications: Repeated register setup.\nAdvantages: Reduces duplication. Disadvantages: Obscures flow."),
    ("Macro Call", "Definition: Invocation triggering macro expansion.\nExplanation: Supplies parameters for substitution.\nWorking principle: Locate macro and instantiate with args.\nApplications: Simplifying complex sequences."),
    ("Macro Expansion", "Definition: Substituting macro call with instantiated body.\nExplanation: Textual or syntactic substitution.\nWorking principle: Parameter replacement and conditional logic.\nAdvantages: Easier coding. Disadvantages: Code bloat."),
    ("Parameterized Macros", "Definition: Macros accepting parameters for customized expansion.\nExplanation: Positional or named parameters substituted.\nWorking principle: Replace parameter tokens during expansion.\nApplications: Generic routines."),
    ("Conditional Macros", "Definition: Macros expanding differently based on conditions.\nExplanation: Compile-time decision-making in macro processing.\nWorking principle: Evaluate conditions and include/exclude code.\nApplications: Target-specific and debug variants."),
    ("Nested Macros", "Definition: Macros containing calls to other macros.\nExplanation: Hierarchical abstraction and composition.\nWorking principle: Recursive expansion with recursion prevention.\nAdvantages: Modularity. Disadvantages: Complexity risk."),
    ("Two Pass Macro Processor", "Definition: Macro processing using two passes.\nExplanation: First pass collects definitions; second performs expansion.\nWorking principle: Separate definition collection from expansion.\nApplications: Forward macro usage handling."),
    ("Loader Definition", "Definition: Program placing executables into memory.\nExplanation: Emphasizes relocation, binding, and environment setup.\nWorking principle: Read headers, map segments, resolve references.\nApplications: Program startup and dynamic linking."),
    ("Functions of Loader", "Definition: Loading, relocation, symbol resolution, and control transfer.\nExplanation: Also sets up runtime linking and memory allocation.\nApplications: Modular program execution."),
    ("Linker Definition", "Definition: Combines modules into executable images.\nExplanation: Symbol resolution and relocation merging.\nWorking principle: Construct final memory image and write output."),
    ("Relocation", "Definition: Adjusting addresses for correct runtime locations.\nExplanation: Use relocation records during link/load.\nWorking principle: Add base addresses to symbol references.\nApplications: Shared libraries and position-independent code.\nAdvantages: Flexible placement. Disadvantages: Extra work."),
    ("Linking", "Definition: Combining modules and resolving external references.\nExplanation: Static or dynamic approaches per application.\nWorking principle: Symbol resolution via symbol tables.\nApplications: Library integration into binaries."),
    ("Absolute Loader", "Definition: Loader loading at fixed addresses without relocation.\nExplanation: Simple but inflexible.\nWorking principle: Copy code to specified memory and execute.\nAdvantages: Simple. Disadvantages: Inflexible memory placement."),
    ("Relocating Loader", "Definition: Loader adjusting addresses for different load locations.\nExplanation: Applies relocation records using relocation base.\nWorking principle: Add offset to object addresses.\nAdvantages: Flexible placement. Disadvantages: More complex."),
    ("Direct Linking Loader", "Definition: Loader/linker resolving references at load time.\nExplanation: Combines linking and loading in one step.\nWorking principle: Resolve across modules from libraries.\nApplications: Limited development toolchains."),
    ("Dynamic Linking", "Definition: Deferring linking until load or runtime.\nExplanation: Enables library sharing and updates without recompilation.\nWorking principle: Loader/linker resolve at load via dynamic linker.\nAdvantages: Memory sharing and updates. Disadvantages: Startup overhead and dependencies."),
    ("Dynamic Loading", "Definition: Loading modules into process on demand.\nExplanation: Provides plugins and optional features.\nWorking principle: Program requests load; linker resolves and maps.\nApplications: Plugin systems and runtime extensions."),
    ("Phases of Compiler", "Definition: Lexical, syntax, semantic analysis, IR, optimization, code generation.\nExplanation: Each transforms representation and enforces correctness.\nWorking principle: Modular pipeline with formal interfaces.\nApplications: Building robust compilers."),
    ("Lexical Analysis", "Definition: Converting character stream into tokens.\nExplanation: Removes whitespace/comments and performs pattern matching.\nWorking principle: Finite automata output token stream.\nAdvantages: Simplifies parsing. Disadvantages: Language-specific rules."),
    ("Finite Automata in Lexical Analysis", "Definition: DFA/NFA recognizing token patterns.\nExplanation: Compile regexes to NFA then DFA.\nWorking principle: DFA reads characters and transitions.\nApplications: Lexer generators (Lex/Flex)."),
    ("Lexical Analyzer Design", "Definition: Tokenization strategies with buffering and lookahead.\nExplanation: Longest-match rule and error handling.\nWorking principle: State machines with symbol tables and literal pools.\nApplications: Handwritten vs generator-based lexers."),
    ("Syntax Analysis", "Definition: Parsing to AST using context-free grammar.\nExplanation: Ensures program conforms to grammar.\nWorking principle: Top-down (LL) or bottom-up (LR) parsing.\nApplications: Compiler frontends."),
    ("Context Free Grammar", "Definition: Grammar with single nonterminal on LHS.\nExplanation: Defines programming language syntax.\nWorking principle: Drive parser actions for tree construction.\nApplications: Grammar specification.\nAdvantages: Expressive. Disadvantages: Ambiguities need resolution."),
    ("LL Parser", "Definition: Top-down using left-to-right scan and leftmost derivation.\nExplanation: Predictive with single-token lookahead.\nWorking principle: Recursive-descent or table-driven using FIRST/FOLLOW.\nAdvantages: Simple. Disadvantages: Limited to LL(k); no left-recursion."),
    ("LR Parser", "Definition: Bottom-up parser with shift/reduce mechanics.\nExplanation: More powerful than LL; handles larger grammar class.\nWorking principle: Uses table with states and stack.\nExamples: SLR, LALR, CLR (Yacc/Bison).\nAdvantages: Handles PL grammars. Disadvantages: Complex tables."),
    ("Semantic Analysis", "Definition: Type checking, scope resolution, and binding.\nExplanation: Enforces language semantics with symbol tables.\nWorking principle: Annotate AST and check type rules.\nApplications: Semantic error detection.\nAdvantages: Ensures correctness. Disadvantages: Complexity."),
    ("Syntax Directed Translation", "Definition: Attaching actions to grammar rules.\nExplanation: Produces IR or attributes during parse.\nWorking principle: Evaluate attributes for semantic info.\nApplications: Expression to three-address code."),
    ("Intermediate Code Generation", "Definition: Producing machine-independent IR.\nExplanation: Simplifies optimization and retargeting.\nWorking principle: Generate three-address code or SSA.\nExamples: IR for a = b + c.\nAdvantages: Easier optimization. Disadvantages: Design complexity."),
    ("Three Address Code", "Definition: IR with at most three operands per instruction.\nExplanation: Facilitates analysis.\nWorking principle: Break expressions into simple ops with temporaries.\nApplications: Intermediate stage before allocation."),
    ("Code Optimization", "Definition: Improving performance without semantic change.\nExplanation: Local, global, loop, dataflow, peephole optimizations.\nWorking principle: Dataflow analysis and safe transformations.\nExamples: Constant folding, dead code elimination.\nAdvantages: Better runtime. Disadvantages: Complexity."),
    ("Machine Dependent Optimization", "Definition: Exploiting target architecture features.\nExplanation: Instruction selection, scheduling, register use.\nWorking principle: Map IR to efficient instruction sequences.\nApplications: High-performance compilers."),
    ("Machine Independent Optimization", "Definition: Target-agnostic optimizations.\nExplanation: Constant propagation, dead code elimination.\nWorking principle: Dataflow analyses applicable across targets.\nApplications: General compiler passes."),
    ("Code Generation", "Definition: Final phase to target machine code.\nExplanation: Instruction selection, register allocation, emission.\nWorking principle: Translate IR to instructions and allocate registers.\nApplications: Creating executables."),
    ("Flow Graph", "Definition: Directed graph of control flow.\nExplanation: Basic blocks as nodes; edges show flow.\nWorking principle: Build CFG for analysis and optimization.\nApplications: Reaching definitions and liveness."),
    ("Basic Blocks", "Definition: Maximal straight-line code with single entry/exit.\nExplanation: Useful analysis unit.\nWorking principle: Partition code and construct flow graph.\nApplications: Local optimizations and dataflow."),

    # CNS - 50 topics
    ("Security Goals", "Definition: Confidentiality, Integrity, Availability, authenticity, non-repudiation.\nExplanation: Ensure authorized access, unaltered data, availability, and auditable actions.\nWorking principle: Use encryption, MACs, signatures, access controls.\nExamples: TLS, RAID.\nApplications: Secure communications and transactions.\nAdvantages: Protects assets. Disadvantages: Overhead."),
    ("Security Attacks", "Definition: Actions exploiting vulnerabilities (passive/active).\nExplanation: Eavesdropping vs modification, replay, DoS.\nWorking principle: Intercept, modify, replay, or overwhelm.\nExamples: MITM, SQL injection.\nApplications: Threat modeling."),
    ("Security Services", "Definition: Authentication, confidentiality, integrity, authorization, non-repudiation.\nExplanation: Implemented by protocols and mechanisms.\nWorking principle: Combine cryptography and policy.\nExamples: TLS, Kerberos.\nApplications: Secure systems."),
    ("Modular Arithmetic", "Definition: Arithmetic modulo n in cryptography.\nExplanation: Operations with modular reduction.\nWorking principle: Modular exponentiation and inverses.\nApplications: RSA, Diffie-Hellman.\nReal-world use case: RSA encrypt/decrypt."),
    ("Euclidean Algorithm", "Definition: Efficient gcd computation.\nExplanation: Repeated remainder reduction.\nWorking principle: Extended version finds modular inverses.\nApplications: RSA key generation."),
    ("Fermat Theorem", "Definition: For prime p: a^(p-1) ≡ 1 (mod p).\nExplanation: Primality testing and exponent reductions.\nApplications: Optimization and primality checks."),
    ("Euler Theorem", "Definition: If gcd(a,n)=1 then a^φ(n) ≡ 1 (mod n).\nExplanation: Basis for RSA correctness.\nApplications: Public-key cryptography."),
    ("Classical Encryption Techniques", "Definition: Caesar, Playfair, Hill, transposition ciphers.\nExplanation: Historical substitution and transposition.\nApplications: Educational examples.\nDisadvantages: Insecure."),
    ("Caesar Cipher", "Definition: Shift substitution.\nExplanation: C = (P + k) mod 26.\nDisadvantages: Frequency analysis vulnerable."),
    ("Playfair Cipher", "Definition: Digraph substitution with 5x5 key square.\nExplanation: Matrix-based rule.\nDisadvantages: Breakable by digram analysis."),
    ("Hill Cipher", "Definition: Linear algebra polygraphic substitution.\nExplanation: Block encryption via matrix multiplication.\nDisadvantages: Known-plaintext vulnerable."),
    ("Transposition Cipher", "Definition: Character position scrambling.\nExplanation: Columnar and rail-fence methods.\nDisadvantages: Preserves frequency."),
    ("Block Cipher", "Definition: Fixed-size block symmetric cipher.\nExplanation: Iterated rounds of substitution-permutation.\nExamples: AES, DES.\nApplications: Encryption."),
    ("Block Cipher Modes", "Definition: ECB, CBC, CFB, OFB, CTR, GCM modes.\nExplanation: Different security and performance properties.\nApplications: TLS, disk encryption."),
    ("DES Algorithm", "Definition: 64-bit block, 56-bit key Feistel cipher.\nExplanation: Historic standard now insecure.\nApplications: Legacy systems."),
    ("Triple DES", "Definition: DES applied three times.\nExplanation: EDE pattern with enhanced security.\nDisadvantages: Slower; superseded by AES."),
    ("AES Algorithm", "Definition: 128-bit block, 128/192/256-bit keys SPN cipher.\nExplanation: Substitution-permutation network.\nApplications: TLS, disk encryption.\nAdvantages: Secure and efficient."),
    ("Stream Cipher", "Definition: XOR plaintext with keystream.\nExplanation: Keyword generation by PRNGs.\nExamples: RC4, ChaCha20.\nDisadvantages: Reuse catastrophic."),
    ("RC4 Algorithm", "Definition: Byte-oriented stream cipher.\nExplanation: KSA and PRGA stages.\nApplications: Deprecated in TLS.\nDisadvantages: Insecure biases."),
    ("RSA Algorithm", "Definition: Asymmetric using modulus n=p·q.\nExplanation: C = M^e mod n; M = C^d mod n.\nApplications: Signatures, key encapsulation.\nAdvantages: No pre-shared secret. Disadvantages: Slower."),
    ("Knapsack Cryptosystem", "Definition: Subset-sum based public-key (broken).\nExplanation: Hard problem should resist inversion.\nApplications: Historical study."),
    ("Diffie-Hellman Algorithm", "Definition: Key exchange protocol.\nExplanation: Shared secret from g^a, g^b via g^(ab).\nApplications: TLS ephemeral keys.\nDisadvantages: MITM without authentication."),
    ("Key Distribution Center", "Definition: Trusted server mediating key distribution.\nExplanation: Tickets issued under long-term keys.\nApplications: Enterprise authentication.\nDisadvantages: Single point failure."),
    ("Kerberos Protocol", "Definition: Ticket-based authentication with AS/TGS.\nExplanation: Time-limited tickets avoid password transmission.\nApplications: Enterprise SSO.\nAdvantages: Mutual authentication. Disadvantages: Time sync."),
    ("Digital Certificate", "Definition: Public key bound to identity via CA.\nExplanation: X.509 structure with subject, issuer, signature.\nApplications: TLS, code signing.\nDisadvantages: CA compromise risk."),
    ("PKI", "Definition: Infrastructure for certificate lifecycle.\nExplanation: CAs, RA, CRLs, OCSP manage trust.\nApplications: Internet-scale trust.\nDisadvantages: Complexity."),
    ("Cryptographic Hash Function", "Definition: Deterministic mapping to fixed-length digest.\nExplanation: Preimage, collision resistance required.\nApplications: Integrity, signatures.\nAdvantages: Fast. Disadvantages: Collisions break trust."),
    ("Properties of Hash Function", "Definition: Preimage, second-preimage, collision resistance.\nExplanation: Security from output length and internals.\nApplications: Function selection."),
    ("MD5 Algorithm", "Definition: 128-bit digest now broken.\nExplanation: Collisions demonstrated.\nDisadvantages: Insecure."),
    ("SHA Algorithm", "Definition: SHA-1 (deprecated), SHA-2 (SHA-256/512), SHA-3.\nExplanation: Iterative or sponge construction.\nApplications: TLS, blockchain.\nAdvantages: Secure. Disadvantages: SHA-1 deprecated."),
    ("MAC", "Definition: Symmetric-key integrity/authenticity tag.\nExplanation: f(key, message) prevents forgery.\nExamples: CBC-MAC, HMAC.\nApplications: Packet integrity.\nDisadvantages: Requires shared secret."),
    ("HMAC", "Definition: Hash-based MAC.\nExplanation: Nested hashing resists extension.\nApplications: TLS, API auth."),
    ("CMAC", "Definition: Cipher-based MAC.\nExplanation: Block-cipher CBC-like mode.\nApplications: Constrained devices.\nAdvantages: AES hardware. Disadvantages: Key usage critical."),
    ("User Authentication", "Definition: Verifying entity identity.\nExplanation: Knowledge, possession, inherence factors.\nApplications: Access control.\nAdvantages: Identity verification. Disadvantages: Complexity."),
    ("Entity Authentication", "Definition: Peer identity assurance via nonces/signatures.\nExplanation: Mutual authentication protocols.\nApplications: Mutual TLS.\nAdvantages: Both-way trust. Disadvantages: Overhead."),
    ("Password Authentication", "Definition: Secret string verification.\nExplanation: Store salted hashes (bcrypt/scrypt/argon2).\nApplications: Web login.\nDisadvantages: Guessing and phishing."),
    ("Challenge Response Authentication", "Definition: Verifier sends nonce; response proves secret knowledge.\nExplanation: Prevents replay via freshness.\nApplications: Kerberos, secure login.\nAdvantages: No secret transmission."),
    ("Digital Signature", "Definition: Asymmetric proof of integrity and origin.\nExplanation: Sign with private key; verify with public.\nApplications: Code signing.\nAdvantages: Non-repudiation. Disadvantages: Key management."),
    ("RSA Digital Signature", "Definition: Sign H(M) with private exponent d.\nExplanation: S = H(M)^d mod n; verify S^e ≡ H(M).\nApplications: SSL/TLS.\nDisadvantages: Key lengths critical; PSS padding needed."),
    ("Digital Signature Attacks", "Definition: Forgery, replay, collision attacks.\nExplanation: Weak padding or hash collisions enable forging.\nExamples: MD5 certificate forgeries.\nDefenses: Strong hashes and padding."),
    ("Packet Sniffing", "Definition: Passive capture of plaintext traffic.\nExplanation: Sniffer captures frames.\nDefenses: Encryption (TLS/IPSec)."),
    ("ARP Spoofing", "Definition: Poisoning ARP caches for MITM.\nExplanation: Forged ARP replies redirect traffic.\nDefenses: Static ARP, inspection."),
    ("IP Spoofing", "Definition: Forged IP source addresses.\nExplanation: Bypasses naive IP-based auth.\nDefenses: Ingress/egress filtering (BCP38)."),
    ("Port Scanning", "Definition: Probing target ports for services.\nExplanation: TCP SYN, UDP, stealth scans.\nDefenses: Firewalls, IDS."),
    ("Denial of Service Attack", "Definition: Exhausting resources.\nExplanation: Flooding or logic exploits.\nDefenses: Rate limiting, filtering."),
    ("Distributed Denial of Service", "Definition: DoS from many distributed sources.\nExplanation: Amplifies volume via botnets.\nDefenses: CDN, scrubbing centers."),
    ("SSL Protocol", "Definition: TLS for encryption/integrity/auth.\nExplanation: Handshake and record layer.\nApplications: HTTPS.\nDisadvantages: Config issues."),
    ("IPSec Protocol", "Definition: Network-layer AH/ESP security.\nExplanation: Tunnel mode for site-to-site VPNs.\nApplications: VPN deployments.\nDisadvantages: NAT traversal complexity."),
    ("Firewall", "Definition: Access control enforcement device.\nExplanation: Packet filtering, stateful, DPI.\nApplications: Perimeter defense.\nDisadvantages: Insider threats not defended."),
    ("Intrusion Detection System", "Definition: Breach detection via signatures/anomalies.\nExplanation: NIDS or HIDS.\nApplications: Incident detection.\nDisadvantages: False positives."),
    ("Buffer Overflow", "Definition: Exceeding buffer bounds for code execution.\nExplanation: Stack/heap corruption overwrites control.\nDefenses: ASLR, DEP/NX, canaries."),
    ("Virus", "Definition: Self-replicating malware in files.\nExplanation: Activates on execution.\nDefenses: Antivirus, least privilege."),
    ("Worm", "Definition: Self-propagating network malware.\nExplanation: Exploits vulnerabilities.\nDefenses: Patching, segmentation."),
    ("Trojan Horse", "Definition: Disguised malicious software.\nExplanation: Requires user installation.\nDefenses: Code signing, sandboxing."),
    ("SQL Injection", "Definition: Malicious SQL via unsanitized input.\nExplanation: Alters query structure.\nDefenses: Parameterized queries."),
    ("Malware", "Definition: Malicious software category.\nExplanation: Viruses, worms, trojans, ransomware.\nDefenses: Defense-in-depth, monitoring."),

    # Mobile Computing - 38 topics
    ("Introduction to Mobile Computing", "Definition: Computing enabling devices to use via wireless while moving.\nExplanation: Combines devices, links, and adaptive software.\nWorking principle: Connect via cellular/Wi-Fi/Bluetooth managing mobility.\nApplications: Mobile apps, telemedicine.\nAdvantages: Ubiquity. Disadvantages: Limited resources."),
    ("Cellular System", "Definition: Coverage splitting into cells with base stations.\nExplanation: Frequency reuse increases capacity.\nWorking principle: BTS radio; MSC switching; BSC control.\nApplications: Voice and data.\nAdvantages: Wide coverage. Disadvantages: Interference."),
    ("Signal Propagation", "Definition: Radio wave travel including reflection, diffraction.\nExplanation: Path loss and fading affect quality.\nWorking principle: Multipath in urban areas.\nApplications: Cell planning.\nReal-world use case: BTS placement."),
    ("Signal Characteristics", "Definition: Frequency, bandwidth, power, SNR, fading.\nExplanation: Determine range and error rates.\nWorking principle: Adapt modulation per channel.\nApplications: QAM order selection."),
    ("Multiplexing", "Definition: FDMA, TDMA, CDMA, OFDMA resource sharing.\nExplanation: Separate users by frequency/time/code.\nApplications: Cellular air interface.\nAdvantages: Efficient. Disadvantages: Complexity."),
    ("Spread Spectrum", "Definition: DSSS, FHSS spreading for robustness.\nExplanation: Increases interference resistance.\nApplications: CDMA, Bluetooth.\nAdvantages: Anti-jamming. Disadvantages: Bandwidth."),
    ("DSSS", "Definition: Data multiplied by high-rate chip sequence.\nExplanation: Receiver correlates with PN sequence.\nApplications: CDMA, GPS.\nAdvantages: Anti-jam. Disadvantages: Code sync needed."),
    ("FHSS", "Definition: Rapidly switching carrier frequency.\nExplanation: Reduces narrowband interference.\nApplications: Bluetooth hopping.\nAdvantages: Robust. Disadvantages: Sync required."),
    ("GSM Architecture", "Definition: 2G cellular with BTS, BSC, MSC, HLR, VLR.\nExplanation: Structured for voice/data.\nApplications: Voice and SMS.\nAdvantages: Coverage. Disadvantages: Limited data."),
    ("Radio Interface (GSM)", "Definition: TDMA GMSK air interface.\nExplanation: Time-slot based channels.\nApplications: GSM signaling and calls."),
    ("GSM Protocol", "Definition: RR, MM, CC stack layers.\nExplanation: Registration, authentication, SMS.\nApplications: Mobility and service delivery."),
    ("Localization", "Definition: GPS, cell-ID, triangulation techniques.\nExplanation: Positioning for location services.\nApplications: Navigation, emergency.\nAdvantages: GPS outdoor. Disadvantages: Indoor hard."),
    ("Handover", "Definition: Transfer active sessions between cells.\nExplanation: Signal strength/quality measurement triggers.\nApplications: Seamless mobility.\nDisadvantages: Dropped call risk."),
    ("GPRS Architecture", "Definition: Packet-switched 2.5G with SGSN/GGSN.\nExplanation: IP connectivity over GSM.\nApplications: Mobile internet.\nDisadvantages: Limited throughput."),
    ("UMTS Architecture", "Definition: 3G UTRAN with NodeB/RNC.\nExplanation: WCDMA higher rates.\nApplications: Mobile broadband.",
),
    ("Mobile Networking", "Definition: Protocols for IP mobility.\nExplanation: Address maintenance and session continuity.\nApplications: Mobile web and VoIP.\nAdvantages: Seamless. Disadvantages: Overhead."),
    ("Mobile IP", "Definition: Preserves IP address across networks.\nExplanation: HA tunnels to CoA.\nApplications: IP persistence.\nAdvantages: Transparency. Disadvantages: Triangle routing."),
    ("IP Packet Delivery", "Definition: Forwarding via tunneling to CoA.\nExplanation: IP-in-IP or GRE encapsulation.\nApplications: Mobility support."),
    ("Registration", "Definition: Mobile node registers CoA with HA.\nExplanation: Binding updates notify HA.\nApplications: Correct forwarding.\nAdvantages: Essential. Disadvantages: Auth needed."),
    ("Encapsulation", "Definition: Wrapping packets for tunneling.\nExplanation: Outer header with CoA.\nApplications: Mobile IP and VPNs.\nDisadvantages: Packet size increase."),
    ("Mobile TCP", "Definition: TCP adaptations for wireless/mobility.\nExplanation: Split-TCP or Snoop hide wireless losses.\nApplications: Mobile browsing.\nAdvantages: Throughput. Disadvantages: Complexity."),
    ("Indirect TCP", "Definition: Proxy splitting TCP at base station.\nExplanation: Local retransmissions on wireless.\nAdvantages: Performance. Disadvantages: Breaks semantics."),
    ("Fast Retransmit", "Definition: TCP loss detection via duplicate ACKs.\nExplanation: Retransmit on 3 dupACKs.\nApplications: Lossy link performance."),
    ("Wireless LAN", "Definition: Wi-Fi local connectivity.\nExplanation: APs bridge to wired.\nApplications: Home/work networks.\nAdvantages: Convenience. Disadvantages: Interference."),
    ("IEEE 802.11 Architecture", "Definition: BSS/ESS with APs.\nExplanation: Stations associate; roaming across APs.\nApplications: Campus networks."),
    ("MAC Layer (802.11)", "Definition: CSMA/CA with RTS/CTS.\nExplanation: Backoff and ACKs for reliability.\nApplications: QoS voice over Wi-Fi."),
    ("Bluetooth Architecture", "Definition: Short-range PAN with piconets.\nExplanation: Master-slave; BLE variants.\nApplications: Headsets, sensors.\nAdvantages: Low power. Disadvantages: Limited range."),
    ("Bluetooth Protocol Stack", "Definition: PHY→Link→L2CAP→RFCOMM→profiles.\nExplanation: L2CAP multiplexing; profiles define services.\nApplications: A2DP audio, GATT sensors."),
    ("Mobility Management", "Definition: Tracking and session continuity.\nExplanation: Location update, paging, context transfer.\nApplications: Seamless roaming.\nDisadvantages: Signaling overhead."),
    ("IP Mobility", "Definition: IP session continuity across networks.\nExplanation: Tunneling and binding updates.\nApplications: Persistent IP services."),
    ("Mobile IPv6", "Definition: MIPv6 with route optimization.\nExplanation: Built-in features; no FA needed.\nApplications: IPv6 mobility."),
    ("FMIPv6", "Definition: Fast handover for low latency.\nExplanation: Predictive/reactive modes.\nApplications: Real-time services.\nDisadvantages: Network support needed."),
    ("HMIPv6", "Definition: Hierarchical mobility with MAP.\nExplanation: Localizes frequent updates.\nApplications: Large networks.\nDisadvantages: Extra infrastructure."),
    ("Cellular IP", "Definition: Micro-mobility via cached routing.\nExplanation: Gateways cache to current cell.\nApplications: Fast local handovers."),
    ("LTE Architecture", "Definition: 4G all-IP (eNodeB, MME, S-GW, P-GW).\nExplanation: OFDMA/SC-FDMA flat architecture.\nApplications: Mobile broadband.\nAdvantages: Low latency. Disadvantages: Complexity."),
    ("E-UTRAN", "Definition: LTE radio access network.\nExplanation: eNodeBs handle scheduling and mobility.\nApplications: LTE deployments."),
    ("LTE System Overview", "Definition: Combining PHY, MAC, EPC.\nExplanation: Bearer-based QoS and adaptive modulation.\nApplications: High-throughput services."),
    ("VoLTE", "Definition: Voice over LTE via IMS.\nExplanation: RTP over QoS-enabled bearers.\nApplications: HD voice on LTE.\nAdvantages: Integrated services. Disadvantages: IMS needed."),
    ("LTE Advanced", "Definition: Enhancements like carrier aggregation.\nExplanation: Higher MIMO and relay support.\nApplications: Capacity scaling."),
    ("5G Introduction", "Definition: Next-gen targeting eMBB, mMTC, URLLC.\nExplanation: NR, slicing, edge computing, mmWave.\nApplications: AR/VR, autonomous vehicles.\nAdvantages: High capacity. Disadvantages: Deployment cost."),

    # AI - 40 topics
    ("Artificial Intelligence Definition", "Definition: Systems performing human-like tasks.\nExplanation: Reasoning, learning, perception, planning.\nWorking principle: Apply algorithms and evaluate with metrics.\nApplications: Automation, decision support.\nAdvantages: Scales expertise. Disadvantages: Data dependence."),
    ("History of Artificial Intelligence", "Definition: Phases from symbolic to deep learning era.\nExplanation: 1950s symbolic, 1980s expert systems, 1990s+ ML, 2010s+ DL.\nWorking principle: Methods evolve with compute/data.\nApplications: Historical context for methods."),
    ("Applications of AI", "Definition: Classification, prediction, optimization, automation.​​​\nExplanation: Choose suitable method per domain.\nApplications: Fraud, recommendations, autonomous driving.\nAdvantages: High ROI. Disadvantages: Safety risks."),
    ("Intelligent Systems", "Definition: Perceive, learn, act autonomously.\nExplanation: Sensors→models→decisions→actuators.\nApplications: Autonomous vehicles, robots."),
    ("Agent Definition", "Definition: Entity perceiving and acting for objectives.\nExplanation: Architectures from reflex to learning.\nWorking principle: Sense→decide→act.\nApplications: Autonomous operation."),
    ("Agent Environment", "Definition: Context properties (observability, determinism, episodic, multi-agent).\nExplanation: Environment traits guide architecture.\nWorking principle: Model uncertainties.\nApplications: Algorithm selection."),
    ("Types of Agents", "Definition: Reflex, model-based, goal-based, utility-based, learning.\nExplanation: Increasing sophistication.\nApplications: Robotics, decision support."),
    ("Learning Agents", "Definition: Improve via experience.\nExplanation: Learn models, policies, or representations.\nApplications: Adaptive control, personalization."),
    ("Problem Solving Agent", "Definition: Uses search/planning to find goal-achieving actions.\nExplanation: Formulate states/actions/goals; search.\nApplications: Robot navigation, puzzles."),
    ("Breadth First Search", "Definition: FIFO exploration by depth.\nExplanation: Optimal for uniform cost.\nApplications: Shortest path.\nAdvantages: Complete. Disadvantages: High memory."),
    ("Depth First Search", "Definition: DFS stack; deep first.\nExplanation: Low memory.\nApplications: Graph traversal.\nAdvantages: Low memory. Disadvantages: Not optimal."),
    ("Depth Limited Search", "Definition: DFS with depth cutoff.\nExplanation: Prevents infinite descent.\nApplications: Resource-bounded search."),
    ("Iterative Deepening DFS", "Definition: Repeated DFS increasing limit.\nExplanation: Combines BFS optimality with DFS memory.\nApplications: Game trees.\nAdvantages: Time overhead; low memory."),
    ("Greedy Best First Search", "Definition: Heuristic h(n) guided expansion.\nExplanation: Fast but suboptimal.\nApplications: Heuristic routing.\nDisadvantages: Local minima."),
    ("A* Algorithm", "Definition: f(n)=g+h minimizing with admissible h.\nExplanation: Optimal and complete.\nApplications: Path planning.\nAdvantages: Efficiency depends on heuristic."),
    ("Hill Climbing Algorithm", "Definition: Move to best neighbor.\nExplanation: Greedy; local maxima risk.\nApplications: Optimization.\nDisadvantages: Local optima trapped."),
    ("Simulated Annealing", "Definition: Probabilistic acceptance of worse moves.\nExplanation: Temperature controls exploration.\nApplications: Combinatorial optimization.\nAdvantages: Global optimum potential. Disadvantages: Schedule tuning."),
    ("Genetic Algorithm", "Definition: Population evolution via selection, crossover, mutation.\nExplanation: Biology-inspired optimization.\nApplications: Engineering search.\nAdvantages: Complex landscapes. Disadvantages: Expensive."),
    ("Minimax Algorithm", "Definition: Game tree search minimizing opponent max payoff.\nExplanation: Alternating min/max layers.\nApplications: Adversarial games.\nDisadvantages: Exponential complexity."),
    ("Alpha Beta Pruning", "Definition: Pruning branches not affecting decision.\nExplanation: Alpha/beta bounds for cutting.\nApplications: Chess engines.\nAdvantages: Dramatic speedups."),
    ("Knowledge Representation", "Definition: Structures encoding facts and relations.\nExplanation: Logic, frames, ontologies.\nApplications: Expert systems, semantic search.\nAdvantages: Powerful reasoning. Disadvantages: Brittleness."),
    ("Propositional Logic", "Definition: Boolean variables and connectives.\nExplanation: Truth-functional reasoning.\nExamples: Circuit verification.\nAdvantages: Tractable. Disadvantages: Limited."),
    ("First Order Logic", "Definition: Predicates, quantifiers, variables.\nExplanation: Richer domain modeling.\nApplications: Semantic reasoning.\nAdvantages: Expressive. Disadvantages: Undecidable."),
    ("Inference", "Definition: Deriving facts from premises.\nExplanation: Forward/backward chaining; resolution.\nApplications: Rule engines, theorem proving."),
    ("Forward Chaining", "Definition: Data-driven deriving facts until goal.\nExplanation: Production systems.\nApplications: Event-driven systems."),
    ("Backward Chaining", "Definition: Goal-driven recursively proving subgoals.\nExplanation: Prolog execution.\nApplications: Diagnosis, query answering."),
    ("Unification", "Definition: Making expressions identical via bindings.\nExplanation: Core logic programming operation.\nApplications: Symbolic manipulation."),
    ("Resolution", "Definition: Clause-based inference.\nExplanation: Eliminate complementary literals.\nApplications: Theorem proving, SAT solvers."),
    ("Planning", "Definition: Action sequences achieving goals.\nExplanation: STRIPS, GraphPlan, heuristic planners.\nApplications: Robotics, automation.\nDisadvantages: Scale challenges."),
    ("State Space Planning", "Definition: Search in world states.\nExplanation: Actions transition states.\nApplications: Automated task execution."),
    ("Hierarchical Planning", "Definition: Task decomposition (HTN).\nExplanation: Methods reduce complexity.\nApplications: Complex workflows."),
    ("Machine Learning Introduction", "Definition: Algorithms improving from data.\nExplanation: Supervised, unsupervised, RL paradigms.\nApplications: Prediction, clustering."),
    ("Reinforcement Learning", "Definition: Sequential decision maximizing reward.\nExplanation: Q-learning, policy gradients, actor-critic.\nApplications: Control, gaming.\nDisadvantages: Sample-inefficient."),
    ("PAC Learning", "Definition: Probably Approximately Correct guarantees.\nExplanation: Sample complexity bounds.\nApplications: Theoretical limits."),
    ("Natural Language Processing", "Definition: Understanding and generating language.\nExplanation: Tokenization, parsing, transformers.\nApplications: Chatbots, translation.\nDisadvantages: Bias, hallucination."),
    ("Robotics", "Definition: AI integrated with electromechanical systems.\nExplanation: Perception, SLAM, planning, control.\nApplications: Manufacturing, inspection.\nAdvantages: Automates hazards. Disadvantages: Engineering challenges."),
    ("AI in Healthcare", "Definition: Diagnosis, prediction, personalization.\nExplanation: ML on clinical data with validation.\nApplications: Radiology, sepsis prediction.\nDisadvantages: Regulatory, privacy concerns."),
    ("AI in Banking", "Definition: Fraud detection, risk scoring, automation.\nExplanation: Anomaly and supervised classification.\nApplications: Fraud prevention.\nDisadvantages: Fairness concerns."),
    ("AI in Retail", "Definition: Recommendations, forecasting, inventory.\nExplanation: Collaborative filtering, RL for pricing.\nApplications: Personalized marketing.\nAdvantages: Sales/efficiency. Disadvantages: Privacy."),

    # IoT - 44 topics
    ("Introduction to IoT", "Definition: Network of sensors/actuators in objects.\nExplanation: Hyperconnected digital ecosystem.\nWorking principle: Sense→process→communicate→act.\nApplications: Automation, monitoring.\nAdvantages: Ubiquity. Disadvantages: Security."),
    ("IoT Architecture", "Definition: Layered (Perception→Network→Middleware→Application).\nExplanation: Data flows up; control down.\nApplications: Multi-domain deployments."),
    ("IoT Applications", "Definition: Use cases across domains.\nExplanation: Smart homes, cities, healthcare, agriculture.\nApplications: Domain-specific optimization."),
    ("IoT Challenges", "Definition: Interop, security, power, scalability, cost.\nExplanation: Standards and edge computing address.\nApplications: Best practices."),
    ("IoT Data Management", "Definition: Ingestion, storage, processing of streams.\nExplanation: Real-time and batch analytics.\nApplications: Dashboards, predictions."),
    ("Fog Computing", "Definition: Decentralized computing near sources.\nExplanation: Edge analysis; cloud for heavy work.\nApplications: Real-time control.\nAdvantages: Latency/bandwidth savings."),
    ("Edge Computing", "Definition: Computation on devices/gateways.\nExplanation: Ultra-low latency, offline capability.\nApplications: Safety-critical systems."),
    ("Cloud Computing", "Definition: Remote centralized infrastructure.\nExplanation: Scalable services for analytics.\nApplications: Heavy ML and archival."),
    ("Sensors Definition", "Definition: Devices detecting physical phenomena.\nExplanation: Transduce environment to signals.\nApplications: Data collection."),
    ("Sensor Types", "Definition: Temperature, humidity, motion, light, chemical.\nExplanation: Distinct physics per type.\nApplications: Multi-sensor systems."),
    ("Sensor Characteristics", "Definition: Accuracy, precision, resolution, range.\nExplanation: Drive selection.\nApplications: Meeting specs."),
    ("Actuators Definition", "Definition: Convert signals to physical action.\nExplanation: Enable IoT control.\nApplications: Automation."),
    ("Actuator Types", "Definition: Electric, hydraulic, pneumatic, magnetic.\nExplanation: Select per environment.\nApplications: Control solutions."),
    ("Smart Objects", "Definition: Everyday items with sensors and computing.\nExplanation: Become data sources and agents.\nApplications: Context-aware environments."),
    ("Wireless Sensor Network", "Definition: Ad-hoc battery-powered nodes.\nExplanation: Self-organizing; multi-hop.\nApplications: Distributed monitoring."),
    ("Network Topologies", "Definition: Star, mesh, tree, hybrid arrangements.\nExplanation: Affect range, reliability, power.\nApplications: Deployment configuration."),
    ("RFID Technology", "Definition: Radio Frequency Identification tagging.\nExplanation: Passive/active responses.\nApplications: Supply chain, assets."),
    ("NFC Technology", "Definition: Near-Field Communication short-range.\nExplanation: Two-way 4-20 cm.\nApplications: Payments, pairing."),
    ("Bluetooth Low Energy", "Definition: Power-efficient short-range wireless.\nExplanation: Sleep-based months battery.\nApplications: Wearables, health."),
    ("Zigbee Protocol", "Definition: Low-power mesh for home automation.\nExplanation: IEEE 802.15.4 sleep-based.\nApplications: Smart home.\nAdvantages: Low power, mesh."),
    ("LTE for IoT", "Definition: LTE-M and NB-IoT cellular.\nExplanation: Moderate and ultra-narrowband.\nApplications: Wide-area IoT."),
    ("IoT Functional Layers", "Definition: Perception, Network, Middleware, Application.\nExplanation: Modular design.\nApplications: System organization."),
    ("Perception Layer", "Definition: Sensors and actuators.\nExplanation: World interface.\nApplications: Data generation."),
    ("Network Layer", "Definition: Communication and routing.\nExplanation: Connects endpoints.\nApplications: Transport."),
    ("Application Layer", "Definition: User-facing services.\nExplanation: Business value.\nApplications: End-user interaction."),
    ("Data Analytics Layer", "Definition: Analytics and ML pipelines.\nExplanation: Extract insights.\nApplications: Predictions."),
    ("IoT Protocols", "Definition: Standardized messaging.\nExplanation: Enable interoperability."),
    ("Transport Layer Protocols", "Definition: TCP (reliable), UDP (unreliable).\nExplanation: Per application needs."),
    ("MQTT Protocol", "Definition: Lightweight pub-sub messaging.\nExplanation: Broker-based; QoS.\nApplications: IoT backbone.\nAdvantages: Efficient. Disadvantages: Requires broker."),
    ("CoAP Protocol", "Definition: RFC 7252 constrained protocol.\nExplanation: RESTful, UDP-based.\nApplications: Device querying."),
    ("Web Protocols", "Definition: HTTP/HTTPS and WebSocket.\nExplanation: Standard web APIs.\nApplications: Cross-platform."),
    ("SCADA", "Definition: Supervisory control for infrastructure.\nExplanation: Central server + field devices.\nApplications: Grid, water, oil.\nAdvantages: Reliability. Disadvantages: Legacy."),
    ("Smart Home IoT", "Definition: Connected home devices.\nExplanation: Lights, locks, thermostats.\nApplications: Convenience, security.\nExamples: Alexa, Google Home."),
    ("Smart City IoT", "Definition: Urban-scale sensors.\nExplanation: Traffic, utilities, safety.\nApplications: Efficiency and liveability."),
    ("Smart Agriculture IoT", "Definition: Farm sensors and automation.\nExplanation: Soil, weather, crop monitoring.\nApplications: Yield optimization."),
    ("Smart Healthcare IoT", "Definition: Wearables and monitors.\nExplanation: Vitals, adherence, alerts.\nApplications: Chronic disease care."),
    ("Smart Grid IoT", "Definition: Intelligent electrical grid.\nExplanation: Synchrophasors, demand response.\nApplications: Renewable integration."),
    ("Industrial IoT", "Definition: Factory IoT for maintenance and optimization.\nExplanation: Machine telemetry, analytics.\nApplications: Downtime reduction."),
    ("Arduino IoT", "Definition: Microcontroller platform with shields.\nExplanation: Sketches and cloud.\nApplications: Education, hobby."),
    ("Raspberry Pi IoT", "Definition: Single-board Linux computer.\nExplanation: Local services and gateways.\nApplications: Edge computing."),
    ("ESP32 IoT", "Definition: Dual-core WiFi+Bluetooth SoC.\nExplanation: Powerful, low-cost MCU.\nApplications: DIY and commercial."),
    ("IoT Programming", "Definition: C, Python, JavaScript, Go, Rust.\nExplanation: Per device capability.\nApplications: Firmware and services."),
    ("REST API for IoT", "Definition: RESTful web services.\nExplanation: HTTP GET/POST/PUT/DELETE.\nApplications: Cross-platform integration."),
    ("IoT Platforms", "Definition: AWS IoT, Azure, Google Cloud.\nExplanation: Managed services for rapid deployment.\nApplications: Production systems.\nAdvantages: Scalability. Disadvantages: Vendor lock-in."),
]

def populate_database():
    """Connect to database and insert all syllabus notes."""
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()
    
    # Create syllabus_notes table if it doesn't exist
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
    
    # Determine subject for each topic
    subjects = {
        0: 'SPCC', 1: 'SPCC', 2: 'SPCC', 3: 'SPCC', 4: 'SPCC', 5: 'SPCC', 6: 'SPCC', 
        7: 'SPCC', 8: 'SPCC', 9: 'SPCC', 10: 'SPCC', 11: 'SPCC', 12: 'SPCC', 13: 'SPCC',
        14: 'SPCC', 15: 'SPCC', 16: 'SPCC', 17: 'SPCC', 18: 'SPCC', 19: 'SPCC', 20: 'SPCC',
        21: 'SPCC', 22: 'SPCC', 23: 'SPCC', 24: 'SPCC', 25: 'SPCC', 26: 'SPCC', 27: 'SPCC',
        28: 'SPCC', 29: 'SPCC', 30: 'SPCC', 31: 'SPCC', 32: 'SPCC', 33: 'SPCC', 34: 'SPCC',
        35: 'SPCC', 36: 'SPCC', 37: 'SPCC', 38: 'SPCC', 39: 'SPCC', 40: 'SPCC', 41: 'SPCC',
        # CNS: 42-91
        **{i: 'CNS' for i in range(42, 92)},
        # Mobile Computing: 92-129
        **{i: 'Mobile Computing' for i in range(92, 130)},
        # AI: 130-169
        **{i: 'AI' for i in range(130, 170)},
        # IoT: 170-213
        **{i: 'IoT' for i in range(170, 214)},
    }
    
    # Insert notes
    inserted = 0
    duplicates = 0
    errors = 0
    
    for idx, (topic, content) in enumerate(SYLLABUS_NOTES):
        subject = subjects.get(idx, 'Unknown')
        try:
            cursor.execute(
                "INSERT INTO syllabus_notes (topic, content, subject) VALUES (?, ?, ?)",
                (topic, content, subject)
            )
            inserted += 1
        except sqlite3.IntegrityError:
            duplicates += 1
            print(f"⚠️  Duplicate topic (skipped): {topic}")
        except Exception as e:
            errors += 1
            print(f"❌ Error inserting '{topic}': {e}")
    
    conn.commit()
    
    # Show statistics
    print("\n" + "="*70)
    print("📊 DATABASE POPULATION SUMMARY")
    print("="*70)
    print(f"✓ Successfully inserted: {inserted} notes")
    print(f"⚠️  Duplicates skipped: {duplicates} notes")
    print(f"❌ Errors: {errors} notes")
    print(f"📈 Total in database: {inserted + duplicates}")
    
    # Show breakdown by subject
    cursor.execute("SELECT subject, COUNT(*) FROM syllabus_notes GROUP BY subject")
    print("\n📚 Breakdown by Subject:")
    print("   " + "-"*50)
    for subject, count in cursor.fetchall():
        print(f"   {subject:20} : {count:3} topics")
    
    # Show total topics
    cursor.execute("SELECT COUNT(*) FROM syllabus_notes")
    total = cursor.fetchone()[0]
    print("   " + "-"*50)
    print(f"   {'TOTAL':20} : {total:3} topics")
    
    # Sample a few topics
    print("\n📄 Sample topics from database:")
    print("   " + "-"*50)
    cursor.execute("SELECT topic, subject FROM syllabus_notes LIMIT 5")
    for topic, subject in cursor.fetchall():
        print(f"   [{subject:20}] {topic}")
    
    print("\n✅ Database population complete!")
    print("="*70)
    
    conn.close()

if __name__ == "__main__":
    populate_database()
