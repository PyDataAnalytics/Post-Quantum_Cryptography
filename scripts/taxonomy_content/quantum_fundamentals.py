"""Category 1 - Quantum Computing Fundamentals."""

from ._schema import topic

ENTRIES = [
    topic(
        "Principles of quantum computing",
        nature="foundational",
        confidence="high",
        one_line="The computational model behind the quantum threat: how quantum computers represent and process information, and what they can and cannot do faster than classical machines.",
        applies_when=[
            "Introductions, surveys and lecture notes on quantum computation written for a cryptographic or security audience",
            "Explanations of why quantum computers break some cryptographic problems but leave others standing",
            "Fault tolerance and scaling arguments, as far as they decide when cryptanalysis becomes practical",
        ],
        does_not_apply_when=[
            "The question is about one specific algorithm (Shor's algorithm, Grover's algorithm, or Quantum algorithms relevant to cryptography)",
            "The subject is quantum key distribution or quantum networking, which is quantum cryptography rather than post-quantum cryptography",
        ],
        user_signals=[
            "how do quantum computers work",
            "quantum computing basics",
            "quantum computation for cryptographers",
            "quantum advantage",
            "why quantum breaks crypto",
            "intro to quantum computing",
        ],
        similar=["Qubits, superposition, and entanglement"],
        related=[
            "Quantum gates and quantum circuits",
            "Quantum algorithms relevant to cryptography",
            "Quantum computing threat models and timelines",
        ],
        threat=(
            "moderate",
            "Frames the threat: large fault-tolerant machines solve factoring and discrete logarithms efficiently, while no comparable speedup is known for lattice, code or hash problems",
        ),
        event=(
            "moderate",
            "Shor (1994) and Grover (1996) turned quantum computing into a cryptographic concern; error-correction demonstrations since 2023 keep the timeline debate live",
        ),
        artifacts=(
            "moderate",
            "Textbooks and lecture notes (Nielsen and Chuang; de Wolf), simulators and SDKs such as Qiskit and Cirq",
        ),
        controls=(
            "light",
            "Not itself a control; it tells you which primitives must be replaced and which only need larger parameters",
        ),
        standards=(
            "light",
            "NIST IR 8105 (2016) gave the first official framing of the quantum impact on deployed cryptography",
        ),
        research=(
            "heavy",
            "Quantum complexity (BQP), fault-tolerant architectures and error correction are large, active fields",
        ),
    ),
    topic(
        "Qubits, superposition, and entanglement",
        nature="foundational",
        confidence="high",
        one_line="The physical and logical carriers of quantum information: qubit quality, error correction, and how many physical qubits one reliable logical qubit costs.",
        applies_when=[
            "Work on logical qubits, error rates and error-correction overhead that feeds cryptanalytic resource estimates",
            "Explanations of superposition and entanglement as the resources quantum algorithms rely on",
            "Hardware progress reports read for what they imply about running cryptographically relevant computations",
        ],
        does_not_apply_when=[
            "The focus is gate-level circuit construction or gate counts (Quantum gates and quantum circuits)",
            "Entanglement is used for key distribution or teleportation rather than computation",
        ],
        user_signals=[
            "logical qubits",
            "physical vs logical qubits",
            "quantum error correction",
            "surface code overhead",
            "qubit error rate",
            "how many qubits to break RSA",
        ],
        similar=["Principles of quantum computing", "Quantum gates and quantum circuits"],
        related=[
            "Quantum computing threat models and timelines",
            "Shor's algorithm and its impact on RSA and ECC",
        ],
        threat=(
            "moderate",
            "Qubit count and quality set how far today's machines are from cryptographic relevance",
        ),
        event=(
            "moderate",
            "Below-threshold surface-code experiments (2023-2024) showed logical error rates falling as code distance grows",
        ),
        artifacts=(
            "light",
            "Vendor roadmaps and device specifications; error-correction decoders and simulators such as Stim",
        ),
        controls=(
            "empty",
            "None directly - hardware capability is outside a defender's control",
        ),
        standards=("empty", "No cryptographic standards address qubit technology"),
        research=(
            "heavy",
            "Surface and LDPC codes, magic-state distillation and architecture co-design dominate the literature",
        ),
    ),
    topic(
        "Quantum gates and quantum circuits",
        nature="foundational",
        confidence="high",
        one_line="Building quantum algorithms out of gates: circuit width, depth and T or Toffoli counts for the arithmetic that attacks on cryptography need.",
        applies_when=[
            "Concrete circuits for modular exponentiation, elliptic-curve point addition, or AES and SHA oracles",
            "Gate-count, depth and width optimisation that changes the cost of a cryptanalytic computation",
            "Reversible arithmetic building blocks used inside Shor-style or Grover-style attacks",
        ],
        does_not_apply_when=[
            "The contribution is the algorithmic idea rather than its circuit (Quantum algorithms relevant to cryptography)",
            "The paper is about qubit hardware or error correction rather than circuits (Qubits, superposition, and entanglement)",
        ],
        user_signals=[
            "quantum circuit for modular exponentiation",
            "Toffoli count",
            "T-count",
            "circuit depth",
            "quantum circuit for AES",
            "reversible arithmetic",
        ],
        similar=["Qubits, superposition, and entanglement"],
        related=[
            "Shor's algorithm and its impact on RSA and ECC",
            "Grover's algorithm and its impact on symmetric cryptography",
            "Quantum security levels and security estimations",
        ],
        threat=(
            "moderate",
            "Each circuit improvement lowers the resources an attacker needs, moving the practical threat closer",
        ),
        event=(
            "moderate",
            "Successive resource estimates for RSA-2048 fell from about a billion qubits (2012) to about 20 million (2019) and under one million (2025)",
        ),
        artifacts=(
            "moderate",
            "Open circuit implementations and resource estimators such as Q# resource estimation and Qualtran",
        ),
        controls=("empty", "None directly; results inform parameter and timeline choices"),
        standards=(
            "light",
            "NIST security categories are defined by reference to the gate cost of attacking AES and SHA",
        ),
        research=(
            "heavy",
            "Windowed arithmetic, lattice surgery layouts and depth-width trade-offs are active lines of work",
        ),
    ),
    topic(
        "Quantum algorithms relevant to cryptography",
        nature="foundational",
        confidence="high",
        one_line="The family of quantum algorithms with cryptographic consequences beyond the two famous ones: hidden-subgroup, period-finding, collision and quantum-walk methods.",
        applies_when=[
            "Algorithms such as Simon's, Kuperberg's, collision finding (BHT) and quantum walks, and what they do to cryptographic problems",
            "Surveys comparing which hardness assumptions fall to which quantum technique",
            "New quantum algorithmic ideas whose target is a problem used in cryptography",
        ],
        does_not_apply_when=[
            "The paper is specifically about factoring or discrete logarithms (Shor's algorithm and its impact on RSA and ECC)",
            "The paper is specifically about unstructured key search (Grover's algorithm and its impact on symmetric cryptography)",
        ],
        user_signals=[
            "hidden subgroup problem",
            "Simon's algorithm",
            "Kuperberg",
            "quantum collision finding",
            "quantum walk attack",
            "which quantum algorithms threaten crypto",
        ],
        similar=[
            "Shor's algorithm and its impact on RSA and ECC",
            "Grover's algorithm and its impact on symmetric cryptography",
            "Quantum cryptanalysis",
        ],
        related=["Principles of quantum computing", "Computational complexity theory"],
        threat=(
            "heavy",
            "Abelian hidden-subgroup methods break RSA, DH and ECC; dihedral variants give subexponential attacks on some isogeny schemes; Simon-type attacks hit certain symmetric modes under superposition queries",
        ),
        event=(
            "moderate",
            "Simon (1994), Shor (1994), Grover (1996), Brassard-Hoyer-Tapp (1998) and Kuperberg (2005) are the landmarks",
        ),
        artifacts=("light", "Mostly theoretical; small-scale demonstrations on simulators"),
        controls=(
            "moderate",
            "Scheme design avoids structures with efficient hidden-subgroup solutions; parameters absorb known speedups",
        ),
        standards=(
            "light",
            "Standards cite these algorithms as motivation rather than specifying anything about them",
        ),
        research=(
            "heavy",
            "Whether quantum algorithms can exploit lattice or code structure remains the central open question",
        ),
    ),
    topic(
        "Shor's algorithm and its impact on RSA and ECC",
        nature="foundational",
        confidence="high",
        one_line="Shor's polynomial-time quantum algorithm for factoring and discrete logarithms, and the resources needed to break deployed RSA, Diffie-Hellman and elliptic-curve keys with it.",
        applies_when=[
            "Analyses, variants and optimisations of Shor's algorithm for factoring or discrete logarithms",
            "Resource estimates for breaking RSA-2048, P-256 or other deployed public-key parameters",
            "Assessments of what the algorithm means for RSA, DH, ECDH, ECDSA and EdDSA in practice",
        ],
        does_not_apply_when=[
            "The focus is when such a machine will exist or how to plan around it (Quantum computing threat models and timelines)",
            "The quantum attack targets a post-quantum scheme rather than RSA or ECC (Quantum cryptanalysis)",
        ],
        user_signals=[
            "Shor's algorithm",
            "break RSA with a quantum computer",
            "quantum factoring",
            "ECC discrete log quantum",
            "RSA-2048 qubits",
            "is ECC quantum safe",
        ],
        similar=[
            "Quantum algorithms relevant to cryptography",
            "Quantum computing threat models and timelines",
        ],
        related=[
            "Quantum gates and quantum circuits",
            "Number theory and modular arithmetic",
            "Migration from RSA and ECC",
        ],
        threat=(
            "heavy",
            "Complete break of all widely deployed public-key cryptography once a large fault-tolerant quantum computer exists",
        ),
        event=(
            "heavy",
            "Shor (1994); Gidney and Ekera (2019) estimated about 20 million noisy qubits for RSA-2048, and Gidney (2025) lowered that to under one million",
        ),
        artifacts=(
            "moderate",
            "Published circuits and estimators; demonstrations so far factor only toy numbers",
        ),
        controls=(
            "heavy",
            "No parameter increase helps - the only mitigation is migrating to post-quantum or hybrid schemes",
        ),
        standards=(
            "heavy",
            "NIST IR 8547 schedules the deprecation of RSA, DH and ECC after 2030 and their disallowance after 2035",
        ),
        research=(
            "heavy",
            "Regev's 2023 variant, Ekera-Hastad discrete-log methods and continued circuit optimisation",
        ),
    ),
    topic(
        "Grover's algorithm and its impact on symmetric cryptography",
        nature="foundational",
        confidence="high",
        one_line="Grover's quadratic speedup for unstructured search, and what it really costs to apply it to AES keys, hash preimages and other symmetric targets.",
        applies_when=[
            "Grover key-search or preimage attacks on AES, SHA-2, SHA-3 and lightweight ciphers, including oracle circuits",
            "Analyses of how depth limits and poor parallelisation blunt the quadratic speedup in practice",
            "Arguments about whether symmetric key and digest lengths need to double",
        ],
        does_not_apply_when=[
            "The paper evaluates symmetric primitives against the whole range of quantum attacks, not just search (Symmetric cryptography)",
            "Grover search is applied to a non-cryptographic problem",
        ],
        user_signals=[
            "Grover's algorithm",
            "Grover attack on AES",
            "quantum key search",
            "is AES-128 quantum safe",
            "halve the key length",
            "quantum preimage attack",
        ],
        similar=["Quantum algorithms relevant to cryptography", "Symmetric cryptography"],
        related=[
            "Quantum gates and quantum circuits",
            "Quantum security levels and security estimations",
        ],
        threat=(
            "moderate",
            "At most a square-root speedup that parallelises badly; AES-256 and SHA-384 keep a comfortable margin",
        ),
        event=(
            "moderate",
            "Grover (1996); Grassl et al. (2016) and Jaques et al. (2020) gave concrete AES oracle costs",
        ),
        artifacts=("moderate", "Open-source Grover oracle implementations for AES and LowMC"),
        controls=(
            "heavy",
            "Use 256-bit keys and adequately long digests; no change of primitive is required",
        ),
        standards=(
            "moderate",
            "NIST security categories 1, 3 and 5 are anchored to key search on AES-128, AES-192 and AES-256",
        ),
        research=(
            "moderate",
            "Depth-limited cost models, parallel Grover and oracle optimisation for new ciphers",
        ),
    ),
    topic(
        "Quantum computing threat models and timelines",
        nature="foundational",
        confidence="medium",
        one_line="When a cryptographically relevant quantum computer might exist, who would have it, and how to reason about that uncertainty.",
        applies_when=[
            "Forecasts, expert surveys and roadmap analyses about the arrival of cryptographically relevant quantum computers",
            "Adversary models: which actors gain the capability first and what they can do with it",
            "Translating hardware progress and algorithmic resource estimates into dates and probabilities",
        ],
        does_not_apply_when=[
            "The work assesses an organisation's own exposure and priorities (Quantum risk assessment)",
            "The work is about the algorithm and its resource needs rather than the calendar (Shor's algorithm and its impact on RSA and ECC)",
        ],
        user_signals=[
            "when will quantum computers break encryption",
            "Q-Day",
            "CRQC",
            "quantum threat timeline",
            "Mosca's theorem",
            "how urgent is PQC",
        ],
        similar=["Shor's algorithm and its impact on RSA and ECC", "Quantum risk assessment"],
        related=[
            "Harvest-now-decrypt-later threats",
            "Qubits, superposition, and entanglement",
            "Regulatory compliance and standards",
        ],
        threat=(
            "heavy",
            "A well-resourced state actor is the expected first holder; recorded traffic makes the threat retroactive",
        ),
        event=(
            "moderate",
            "Annual expert surveys (Global Risk Institute) and each new resource estimate shift the consensus window",
        ),
        artifacts=(
            "light",
            "Survey reports, vendor roadmaps and open resource-estimation tools",
        ),
        controls=(
            "moderate",
            "Mosca's inequality: migrate when data lifetime plus migration time exceeds the time to a capable machine",
        ),
        standards=(
            "moderate",
            "Government transition deadlines (NIST IR 8547, CNSA 2.0) encode an official view of the timeline",
        ),
        research=(
            "moderate",
            "Forecasting methodology, hardware scaling models and algorithmic progress tracking",
        ),
    ),
]
