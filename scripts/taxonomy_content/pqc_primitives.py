"""Category 3 - Post-Quantum Cryptographic Primitives."""

from ._schema import topic

ENTRIES = [
    topic(
        "Lattice-based cryptography",
        nature="construction",
        confidence="high",
        one_line="Encryption, key encapsulation and signatures whose security reduces to lattice problems such as LWE, Ring-LWE, Module-LWE, SIS and NTRU.",
        applies_when=[
            "Constructions and design principles for lattice-based encryption, KEMs and signatures",
            "The LWE, Ring-LWE, Module-LWE, SIS and NTRU assumptions as the basis of schemes",
            "Surveys and comparisons of the lattice family as a whole",
        ],
        does_not_apply_when=[
            "The paper is about one standardized instance (ML-KEM (FIPS 203), ML-DSA (FIPS 204) or FN-DSA (FALCON))",
            "The paper studies lattices as mathematical objects without building a scheme (Lattice theory and geometry of numbers)",
        ],
        user_signals=[
            "learning with errors",
            "LWE",
            "Ring-LWE",
            "Module-LWE",
            "SIS",
            "NTRU",
            "lattice-based encryption",
        ],
        similar=[
            "Lattice theory and geometry of numbers",
            "Improved lattice-based cryptography",
            "ML-KEM (FIPS 203)",
            "ML-DSA (FIPS 204)",
        ],
        related=[
            "FN-DSA (FALCON)",
            "Lattice reduction algorithms (LLL and BKZ)",
            "Post-quantum homomorphic encryption",
        ],
        threat=(
            "moderate",
            "Lattice reduction (primal and dual attacks) sets parameters; algebraic structure and decryption failures are the watched risks",
        ),
        event=(
            "heavy",
            "Regev's LWE (2005), Ring-LWE (2010), NewHope and Kyber deployments, and three of NIST's first selections being lattice schemes",
        ),
        artifacts=(
            "heavy",
            "Mature open implementations in liboqs, PQClean and mainstream TLS libraries",
        ),
        controls=(
            "moderate",
            "Conservative parameter sets, module structure, masking and constant-time code",
        ),
        standards=(
            "heavy",
            "FIPS 203 and FIPS 204 are lattice-based; FIPS 206 (FN-DSA) is in development",
        ),
        research=(
            "heavy",
            "The most active PQC family: new assumptions, compact signatures, advanced functionality",
        ),
    ),
    topic(
        "Code-based cryptography",
        nature="construction",
        confidence="high",
        one_line="Public-key schemes whose security rests on the hardness of decoding random linear codes, from McEliece's 1978 system to modern quasi-cyclic KEMs.",
        applies_when=[
            "McEliece and Niederreiter style encryption and their modern KEM descendants",
            "Quasi-cyclic schemes such as BIKE and HQC considered as a design family",
            "Code-based signatures and the syndrome-decoding assumption",
        ],
        does_not_apply_when=[
            "The paper studies code families or decoders without a cryptosystem (Error-correcting codes)",
            "The paper is specifically about the Classic McEliece or HQC submissions",
        ],
        user_signals=[
            "McEliece cryptosystem",
            "Niederreiter",
            "syndrome decoding",
            "information set decoding",
            "QC-MDPC",
            "code-based KEM",
        ],
        similar=["Error-correcting codes", "Classic McEliece", "HQC"],
        related=["Classical cryptanalysis", "Post-quantum digital signatures"],
        threat=(
            "moderate",
            "Information-set decoding sets parameters; structural and decoding-failure attacks target specific code families",
        ),
        event=(
            "moderate",
            "McEliece (1978); NIST selected HQC in March 2025 as a code-based complement to ML-KEM",
        ),
        artifacts=("moderate", "Implementations in liboqs and the submission packages"),
        controls=(
            "moderate",
            "Large conservative keys (McEliece) or provably low failure rates (HQC)",
        ),
        standards=(
            "moderate",
            "HQC is being standardized by NIST; Classic McEliece is pursued through ISO",
        ),
        research=(
            "heavy",
            "Faster information-set decoding, rank-metric schemes, signatures from MPC-in-the-head",
        ),
    ),
    topic(
        "Hash-based cryptography",
        nature="construction",
        confidence="high",
        one_line="Signatures whose only assumption is the security of a hash function: one-time signatures combined through Merkle trees, in stateful and stateless forms.",
        applies_when=[
            "One-time and few-time signatures (Lamport, Winternitz, FORS) and Merkle-tree constructions",
            "Stateful schemes XMSS and LMS, including the problem of managing state",
            "Design trade-offs among signature size, signing time and number of signatures",
        ],
        does_not_apply_when=[
            "The paper is specifically about the standardized stateless scheme (SLH-DSA (FIPS 205))",
            "The paper studies hash functions themselves or the random oracle model (Hash functions and algebraic structures)",
        ],
        user_signals=[
            "hash-based signatures",
            "Merkle tree signature",
            "XMSS",
            "LMS",
            "Winternitz",
            "stateful signatures",
        ],
        similar=["Hash functions and algebraic structures", "SLH-DSA (FIPS 205)"],
        related=[
            "Post-quantum digital signatures",
            "Key management and certificate lifecycle",
            "Quantum-resistant blockchain protocols",
        ],
        threat=(
            "light",
            "Security reduces to hash properties; the practical danger is reusing one-time state",
        ),
        event=(
            "moderate",
            "Merkle (1979); XMSS and LMS published as RFCs in 2018-2019 and approved by NIST in 2020",
        ),
        artifacts=(
            "moderate",
            "Reference code, HSM support for stateful schemes, firmware-signing deployments",
        ),
        controls=(
            "heavy",
            "Hardware-enforced state management, or stateless designs that remove the problem",
        ),
        standards=(
            "heavy",
            "RFC 8391 (XMSS), RFC 8554 (LMS), NIST SP 800-208, and FIPS 205 for the stateless variant",
        ),
        research=(
            "moderate",
            "Smaller and faster stateless signatures, tight multi-target proofs, verified implementations",
        ),
    ),
    topic(
        "Multivariate cryptography",
        nature="construction",
        confidence="high",
        one_line="Schemes, mostly signatures, built on the difficulty of solving systems of multivariate quadratic equations over finite fields.",
        applies_when=[
            "Oil-and-vinegar signatures and their variants (UOV, MAYO, SNOVA, QR-UOV)",
            "The MQ and MinRank problems as cryptographic assumptions",
            "Design and parameter selection for multivariate schemes",
        ],
        does_not_apply_when=[
            "The paper's contribution is an attack rather than a design (Classical cryptanalysis)",
            "Multivariate is used in the statistical sense",
        ],
        user_signals=[
            "multivariate quadratic",
            "MQ problem",
            "UOV",
            "oil and vinegar",
            "MAYO signature",
            "Rainbow signature",
        ],
        related=[
            "Post-quantum digital signatures",
            "Classical cryptanalysis",
            "NIST PQC standardization process",
        ],
        threat=(
            "heavy",
            "Algebraic attacks (Groebner bases, MinRank, intersection attacks) have broken many proposals",
        ),
        event=(
            "heavy",
            "Rainbow, a third-round NIST finalist, was broken in 2022; GeMSS fell shortly before",
        ),
        artifacts=("light", "Submission packages and liboqs integrations for current candidates"),
        controls=(
            "moderate",
            "Return to plain UOV with conservative parameters; key-compression variants under scrutiny",
        ),
        standards=(
            "light",
            "No multivariate standard yet; several candidates are in NIST's additional-signatures process",
        ),
        research=(
            "heavy",
            "Compact UOV variants, improved algebraic attacks and their complexity analysis",
        ),
    ),
    topic(
        "Isogeny-based cryptography",
        nature="construction",
        confidence="high",
        one_line="Schemes built on the difficulty of finding isogenies between elliptic curves, prized for very small keys and signatures.",
        applies_when=[
            "Key exchange and signatures from supersingular isogenies (CSIDH, SQIsign and successors)",
            "The isogeny path-finding and endomorphism-ring problems as assumptions",
            "Efficiency and parameter questions specific to isogeny schemes",
        ],
        does_not_apply_when=[
            "The paper is about classical elliptic-curve cryptography (ECDH, ECDSA)",
            "The contribution is an attack on an isogeny scheme (Classical cryptanalysis or Quantum cryptanalysis)",
        ],
        user_signals=[
            "isogeny",
            "supersingular isogeny",
            "SIDH",
            "SIKE",
            "CSIDH",
            "SQIsign",
        ],
        related=[
            "Classical cryptanalysis",
            "Quantum cryptanalysis",
            "Post-quantum digital signatures",
            "Number theory and modular arithmetic",
        ],
        threat=(
            "heavy",
            "Torsion-point attacks broke SIDH outright; CSIDH faces subexponential quantum attacks",
        ),
        event=(
            "heavy",
            "SIDH and SIKE were broken in 2022 by Castryck and Decru, then Maino-Martindale and Robert",
        ),
        artifacts=("light", "Research libraries and the SQIsign submission code"),
        controls=(
            "moderate",
            "Schemes that reveal no torsion-point images; higher-dimensional techniques now used constructively",
        ),
        standards=(
            "light",
            "No standard; SQIsign is a candidate in NIST's additional-signatures process",
        ),
        research=(
            "heavy",
            "Higher-dimensional isogenies, faster SQIsign variants, CSIDH quantum security",
        ),
    ),
    topic(
        "Symmetric cryptography",
        nature="construction",
        confidence="medium",
        one_line="How AES, SHA-2, SHA-3 and other symmetric primitives hold up against quantum attackers, and how much security margin they keep.",
        applies_when=[
            "Post-quantum security assessments of block ciphers, hash functions, MACs and modes",
            "Quantum attacks on symmetric constructions beyond plain key search, including superposition-query attacks",
            "Recommendations on symmetric key and output lengths for the post-quantum era",
        ],
        does_not_apply_when=[
            "The paper is specifically about the cost of Grover search (Grover's algorithm and its impact on symmetric cryptography)",
            "The paper is classical-only symmetric design or cryptanalysis with no quantum consideration",
        ],
        user_signals=[
            "is AES quantum safe",
            "AES-256 post-quantum",
            "SHA-3 quantum security",
            "symmetric key length quantum",
            "security margin",
            "quantum attack on block cipher modes",
        ],
        similar=[
            "Grover's algorithm and its impact on symmetric cryptography",
            "Hash functions and algebraic structures",
        ],
        related=["Hash-based cryptography", "Quantum security levels and security estimations"],
        threat=(
            "light",
            "Generic quantum attacks cost at most a square root; Simon-based breaks need superposition access an attacker rarely has",
        ),
        event=(
            "light",
            "Kaplan et al. (2016) broke several modes in the superposition-query model",
        ),
        artifacts=("heavy", "Existing symmetric libraries need no replacement"),
        controls=(
            "heavy",
            "Prefer AES-256 and SHA-384 or longer; avoid constructions weak under superposition queries where that model applies",
        ),
        standards=(
            "moderate",
            "NIST IR 8547 keeps approved symmetric algorithms; CNSA 2.0 mandates AES-256 and SHA-384 or SHA-512",
        ),
        research=(
            "moderate",
            "Quantum cryptanalysis of ciphers and modes, quantum-secure MACs and PRFs",
        ),
    ),
]
