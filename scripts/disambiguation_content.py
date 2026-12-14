"""Authored disambiguation lines for Pass B.

Each entry is keyed by (source_name, similar_sibling_name) -> disambiguation text.

The text tells the matcher: "pick SOURCE when X, pick SIBLING when Y" - both
sides, balanced. One-sided does_not_apply_when references are NOT sufficient.

Authoring constraints:
- One sentence, ~15-30 words.
- Both sides explicit, in the format "Source for X; sibling for Y." with
  exactly ONE "; " - Pass B derives the reverse direction by swapping the two
  halves, so each similar pair is authored once.
- Name both topics (a recognisable part of each name is enough): the quality
  audit checks that a line refers to its sibling.
- Pull from each entry's applies_when, not invented framings.
"""

DISAMBIGUATIONS: dict[tuple[str, str], str] = {
    # ────────────────────────────────────────────────────────────────────────
    # Quantum Computing Fundamentals
    # ────────────────────────────────────────────────────────────────────────
    (
        "Principles of quantum computing",
        "Qubits, superposition, and entanglement",
    ): "Principles of quantum computing for the computational model and what it can do; Qubits, superposition, and entanglement for the carriers of quantum information and their error correction.",
    (
        "Qubits, superposition, and entanglement",
        "Quantum gates and quantum circuits",
    ): "Qubits, superposition, and entanglement for qubit quality, logical qubits and error-correction overhead; Quantum gates and quantum circuits for gate-level constructions and their width, depth and gate counts.",
    (
        "Quantum algorithms relevant to cryptography",
        "Shor's algorithm and its impact on RSA and ECC",
    ): "Quantum algorithms relevant to cryptography for the wider family such as Simon, Kuperberg and collision finding; Shor's algorithm for factoring and discrete logarithms and the break of RSA and ECC.",
    (
        "Quantum algorithms relevant to cryptography",
        "Grover's algorithm and its impact on symmetric cryptography",
    ): "Quantum algorithms relevant to cryptography for structured-problem algorithms and surveys across techniques; Grover's algorithm for unstructured search against keys and hash preimages.",
    (
        "Quantum algorithms relevant to cryptography",
        "Quantum cryptanalysis",
    ): "Quantum algorithms relevant to cryptography for the algorithmic toolbox and its classic targets; Quantum cryptanalysis for costed quantum attacks on post-quantum schemes themselves.",
    (
        "Shor's algorithm and its impact on RSA and ECC",
        "Quantum computing threat models and timelines",
    ): "Shor's algorithm for the algorithm and the resources it needs to break RSA and ECC; Quantum computing threat models and timelines for when such a machine may exist and who will have it.",
    (
        "Quantum computing threat models and timelines",
        "Quantum risk assessment",
    ): "Quantum computing threat models and timelines for forecasts that apply to everyone; Quantum risk assessment for judging one organisation's or system's own exposure and priorities.",
    (
        "Grover's algorithm and its impact on symmetric cryptography",
        "Symmetric cryptography",
    ): "Grover's algorithm for the cost of quantum search specifically; Symmetric cryptography for the overall post-quantum standing of ciphers, hashes and modes against every known quantum attack.",
    # ────────────────────────────────────────────────────────────────────────
    # Mathematical Foundations
    # ────────────────────────────────────────────────────────────────────────
    (
        "Number theory and modular arithmetic",
        "Finite fields and polynomial rings",
    ): "Number theory and modular arithmetic for integer reduction, moduli, factoring and discrete logarithms; Finite fields and polynomial rings for ring and field structure and polynomial multiplication.",
    (
        "Computational complexity theory",
        "Security proofs and reductions",
    ): "Computational complexity theory for how hard the underlying problems are; Security proofs and reductions for showing that breaking a particular scheme or transform would solve one of them.",
    (
        "Lattice theory and geometry of numbers",
        "Lattice-based cryptography",
    ): "Lattice theory and geometry of numbers for lattices as mathematical objects; Lattice-based cryptography for the encryption, KEM and signature schemes built on them.",
    (
        "Lattice theory and geometry of numbers",
        "Lattice reduction algorithms (LLL and BKZ)",
    ): "Lattice theory and geometry of numbers for structural and geometric results; Lattice reduction algorithms for the procedures that actually find short vectors and their running time.",
    (
        "Lattice theory and geometry of numbers",
        "Computational complexity theory",
    ): "Lattice theory and geometry of numbers for properties of lattices themselves; Computational complexity theory for hardness results and reductions between problems, lattice or otherwise.",
    (
        "Probability theory and statistics",
        "Secure random number generation",
    ): "Probability theory and statistics for the mathematics of distributions, divergences and failure probabilities; Secure random number generation for how implementations produce, expand and protect random bits.",
    (
        "Error-correcting codes",
        "Code-based cryptography",
    ): "Error-correcting codes for code families, decoders and decoding hardness; Code-based cryptography for the public-key schemes constructed from them.",
    (
        "Hash functions and algebraic structures",
        "Hash-based cryptography",
    ): "Hash functions and algebraic structures for hash security properties and the random oracle model; Hash-based cryptography for signature schemes built from hash functions and Merkle trees.",
    (
        "Hash functions and algebraic structures",
        "Symmetric cryptography",
    ): "Hash functions and algebraic structures for hashes as building blocks inside public-key schemes; Symmetric cryptography for how much post-quantum security margin ciphers and hashes retain.",
    # ────────────────────────────────────────────────────────────────────────
    # Post-Quantum Cryptographic Primitives
    # ────────────────────────────────────────────────────────────────────────
    (
        "Lattice-based cryptography",
        "Improved lattice-based cryptography",
    ): "Lattice-based cryptography for the established family and its standard assumptions; Improved lattice-based cryptography for new assumptions and next-generation designs beyond the current standards.",
    (
        "Lattice-based cryptography",
        "ML-KEM (FIPS 203)",
    ): "Lattice-based cryptography for the family and its design principles in general; ML-KEM for the standardized Kyber-derived KEM, its parameters and analysis specific to it.",
    (
        "Lattice-based cryptography",
        "ML-DSA (FIPS 204)",
    ): "Lattice-based cryptography for constructions and assumptions shared across lattice schemes; ML-DSA for the standardized Dilithium-derived signature scheme and work that targets it specifically.",
    (
        "Code-based cryptography",
        "Classic McEliece",
    ): "Code-based cryptography for the family of decoding-based schemes; Classic McEliece for the specific binary-Goppa KEM, its very large keys and its standardization outside NIST.",
    (
        "Code-based cryptography",
        "HQC",
    ): "Code-based cryptography for the family of decoding-based schemes as a whole; HQC for the quasi-cyclic KEM that NIST selected in 2025 and work specific to it.",
    (
        "Hash-based cryptography",
        "SLH-DSA (FIPS 205)",
    ): "Hash-based cryptography for one-time signatures, Merkle trees and stateful schemes such as XMSS and LMS; SLH-DSA for the standardized stateless scheme derived from SPHINCS+.",
    # ────────────────────────────────────────────────────────────────────────
    # Standardized Post-Quantum Algorithms
    # ────────────────────────────────────────────────────────────────────────
    (
        "ML-KEM (FIPS 203)",
        "Post-quantum key exchange",
    ): "ML-KEM for the algorithm itself, its specification and its security; Post-quantum key exchange for building key establishment and authenticated key exchange from KEMs in general.",
    (
        "ML-DSA (FIPS 204)",
        "FN-DSA (FALCON)",
    ): "ML-DSA for the Fiat-Shamir-with-aborts signature derived from Dilithium; FN-DSA for the hash-and-sign NTRU-lattice signature derived from Falcon, with its compact signatures and delicate sampling.",
    (
        "ML-DSA (FIPS 204)",
        "Post-quantum digital signatures",
    ): "ML-DSA for work on that one standard; Post-quantum digital signatures for comparisons across families and for choosing among signature schemes.",
    (
        "Classic McEliece",
        "HQC",
    ): "Classic McEliece for the Goppa-code KEM with very large public keys and the longest security track record; HQC for the quasi-cyclic KEM with moderate sizes that NIST chose as its ML-KEM backup.",
    (
        "NIST PQC standardization process",
        "Regulatory compliance and standards",
    ): "NIST PQC standardization process for how algorithms were evaluated and selected; Regulatory compliance and standards for what organisations are then required to deploy and by which dates.",
    # ────────────────────────────────────────────────────────────────────────
    # Cryptanalysis and Security Analysis
    # ────────────────────────────────────────────────────────────────────────
    (
        "Quantum cryptanalysis",
        "Classical cryptanalysis",
    ): "Quantum cryptanalysis for attacks on post-quantum schemes that need a quantum computer; Classical cryptanalysis for mathematical attacks on them that run on ordinary hardware.",
    (
        "Classical cryptanalysis",
        "Lattice reduction algorithms (LLL and BKZ)",
    ): "Classical cryptanalysis for algebraic, combinatorial and structural attacks across all families; Lattice reduction algorithms for LLL, BKZ, sieving and the attacks on lattice schemes built from them.",
    (
        "Lattice reduction algorithms (LLL and BKZ)",
        "Quantum security levels and security estimations",
    ): "Lattice reduction algorithms for the attack algorithms and their analysis; Quantum security levels and security estimations for converting attack costs into bit-security claims and NIST categories.",
    (
        "Side-channel attacks",
        "Timing and power analysis",
    ): "Side-channel attacks for leakage-based attacks and countermeasures across all channels; Timing and power analysis for work focused on those two channels and their measurement.",
    (
        "Side-channel attacks",
        "Fault injection attacks",
    ): "Side-channel attacks when the attacker passively observes leakage from a device; Fault injection attacks when the attacker actively disturbs the computation and exploits faulty outputs.",
    (
        "Timing and power analysis",
        "Constant-time implementations",
    ): "Timing and power analysis for mounting and measuring the attacks; Constant-time implementations for writing and verifying code that has no secret-dependent timing to exploit.",
    (
        "Security proofs and reductions",
        "Formal verification of PQC implementations",
    ): "Security proofs and reductions for pen-and-paper arguments about schemes and transforms; Formal verification of PQC implementations for machine-checked proofs about actual code and executable specifications.",
    # ────────────────────────────────────────────────────────────────────────
    # Cryptographic Protocols and Applications
    # ────────────────────────────────────────────────────────────────────────
    (
        "Post-quantum key exchange",
        "Hybrid key exchange",
    ): "Post-quantum key exchange for key establishment from post-quantum KEMs alone; Hybrid key exchange when a classical exchange such as X25519 is combined with the post-quantum one.",
    (
        "Post-quantum key exchange",
        "TLS 1.3 and post-quantum TLS",
    ): "Post-quantum key exchange for protocol-independent constructions and KEM comparisons; TLS 1.3 and post-quantum TLS for the TLS handshake specifically, its deployment and measurement.",
    (
        "Post-quantum digital signatures",
        "Hybrid signatures",
    ): "Post-quantum digital signatures for the landscape of quantum-resistant schemes by themselves; Hybrid signatures when a classical signature is paired with a post-quantum one.",
    (
        "Public-key infrastructure (PKI)",
        "Key management and certificate lifecycle",
    ): "Public-key infrastructure for certificate formats, chains and trust architecture; Key management and certificate lifecycle for operating keys and certificates day to day in HSMs and management systems.",
    (
        "VPN and IPsec",
        "SSH and secure authentication",
    ): "VPN and IPsec for network tunnels and IKEv2 or WireGuard key exchange; SSH and secure authentication for remote login and user or device authentication protocols.",
    (
        "SSH and secure authentication",
        "Quantum-safe identity and authentication systems",
    ): "SSH and secure authentication for post-quantum upgrades to deployed login protocols; Quantum-safe identity and authentication systems for research on new credential and identity designs.",
    (
        "Blockchain and distributed ledger security",
        "Quantum-resistant blockchain protocols",
    ): "Blockchain and distributed ledger security for the quantum exposure and migration of existing chains; Quantum-resistant blockchain protocols for new ledger designs that are post-quantum from the start.",
    (
        "IoT and embedded-device cryptography",
        "Memory and computational requirements",
    ): "IoT and embedded-device cryptography for deploying post-quantum schemes in constrained devices and their protocols; Memory and computational requirements for measuring and shrinking RAM, stack and cycle budgets on any platform.",
    # ────────────────────────────────────────────────────────────────────────
    # Hybrid Cryptography
    # ────────────────────────────────────────────────────────────────────────
    (
        "Classical and post-quantum cryptographic combinations",
        "Hybrid key exchange",
    ): "Classical and post-quantum cryptographic combinations for the general rationale and policy of hybrids; Hybrid key exchange for hybrid key establishment constructions and their deployment.",
    (
        "Classical and post-quantum cryptographic combinations",
        "Hybrid signatures",
    ): "Classical and post-quantum cryptographic combinations for hybrids discussed in general; Hybrid signatures for composite and parallel signature constructions and their specific security properties.",
    (
        "Hybrid key exchange",
        "Key derivation and combination mechanisms",
    ): "Hybrid key exchange for concrete hybrid KEMs and their use in protocols; Key derivation and combination mechanisms for the combiner function itself and proofs about it.",
    (
        "Classical-PQC interoperability",
        "Downgrade attack prevention",
    ): "Classical-PQC interoperability when peers fail to connect or negotiate for benign reasons; Downgrade attack prevention when an active attacker forces the weaker algorithm.",
    (
        "Migration from RSA and ECC",
        "Migration strategies for enterprise systems",
    ): "Migration from RSA and ECC for the technical replacement of algorithms inside protocols and products; Migration strategies for enterprise systems for organisational planning, sequencing and governance.",
    # ────────────────────────────────────────────────────────────────────────
    # Implementation and Performance
    # ────────────────────────────────────────────────────────────────────────
    (
        "Software implementation of PQC algorithms",
        "Hardware acceleration and FPGA implementations",
    ): "Software implementation of PQC algorithms for code running on general-purpose processors; Hardware acceleration and FPGA implementations for FPGA, ASIC and co-processor designs.",
    (
        "Software implementation of PQC algorithms",
        "Cryptographic library integration",
    ): "Software implementation of PQC algorithms for writing and optimising the algorithm code; Cryptographic library integration for exposing it through the libraries, providers and APIs that applications use.",
    (
        "Software implementation of PQC algorithms",
        "Constant-time implementations",
    ): "Software implementation of PQC algorithms for speed and correctness of the code in general; Constant-time implementations when the point is eliminating or verifying secret-dependent timing.",
    (
        "Memory and computational requirements",
        "Latency and throughput benchmarks",
    ): "Memory and computational requirements for RAM, stack and code-size budgets; Latency and throughput benchmarks for measured speed of operations, handshakes and servers.",
    (
        "Key and signature sizes",
        "Latency and throughput benchmarks",
    ): "Key and signature sizes for bytes on the wire and in storage and their protocol effects; Latency and throughput benchmarks for time measurements of operations and connections.",
    # ────────────────────────────────────────────────────────────────────────
    # PQC Migration and Crypto-Agility
    # ────────────────────────────────────────────────────────────────────────
    (
        "Cryptographic inventory and dependency mapping",
        "Quantum risk assessment",
    ): "Cryptographic inventory and dependency mapping for discovering where cryptography is used; Quantum risk assessment for scoring and prioritising that exposure once it is known.",
    (
        "Quantum risk assessment",
        "Harvest-now-decrypt-later threats",
    ): "Quantum risk assessment for overall methodologies covering all quantum risks to an organisation; Harvest-now-decrypt-later threats for the specific threat of recorded traffic being decrypted in future.",
    (
        "Harvest-now-decrypt-later threats",
        "Long-term data confidentiality",
    ): "Harvest-now-decrypt-later threats for the attacker's record-and-wait strategy against communications; Long-term data confidentiality for the defender's problem of keeping stored data secret for decades.",
    (
        "Cryptographic agility",
        "Migration strategies for enterprise systems",
    ): "Cryptographic agility for the lasting ability to swap algorithms cheaply; Migration strategies for enterprise systems for planning and executing this particular transition to post-quantum algorithms.",
    # ────────────────────────────────────────────────────────────────────────
    # Research and Emerging Directions
    # ────────────────────────────────────────────────────────────────────────
    (
        "Quantum-resistant zero-knowledge proofs",
        "Post-quantum multiparty computation",
    ): "Quantum-resistant zero-knowledge proofs for proving statements without revealing witnesses; Post-quantum multiparty computation for several parties jointly computing or signing, including threshold schemes.",
    (
        "Post-quantum multiparty computation",
        "Post-quantum homomorphic encryption",
    ): "Post-quantum multiparty computation for interactive protocols among several parties; Post-quantum homomorphic encryption for one party computing on data encrypted under another's key.",
}
