"""Category 5 - Cryptanalysis and Security Analysis."""

from ._schema import topic

ENTRIES = [
    topic(
        "Quantum cryptanalysis",
        nature="cryptanalytic",
        confidence="high",
        one_line="Attacks that use a quantum computer against post-quantum candidates themselves: quantum speedups for sieving, decoding, algebraic and isogeny attacks.",
        applies_when=[
            "Quantum versions of lattice sieving, information-set decoding or algebraic solving, and their concrete cost",
            "Quantum attacks on isogeny or other post-quantum assumptions",
            "Cost models for quantum attacks on post-quantum schemes, including memory and depth constraints",
        ],
        does_not_apply_when=[
            "The quantum attack targets RSA or ECC (Shor's algorithm and its impact on RSA and ECC)",
            "The attack uses only classical computation (Classical cryptanalysis)",
        ],
        user_signals=[
            "quantum attack on lattice schemes",
            "quantum sieving",
            "quantum information set decoding",
            "quantum speedup for cryptanalysis",
            "quantum attack on CSIDH",
            "quantum security of Kyber",
        ],
        similar=["Quantum algorithms relevant to cryptography", "Classical cryptanalysis"],
        related=[
            "Lattice reduction algorithms (LLL and BKZ)",
            "Quantum security levels and security estimations",
            "Isogeny-based cryptography",
        ],
        threat=(
            "moderate",
            "Known quantum speedups against lattice and code problems are modest and are already priced into parameters",
        ),
        event=(
            "moderate",
            "A 2024 preprint claiming a quantum algorithm for lattice problems was withdrawn after a flaw was found, a reminder of how closely the area is watched",
        ),
        artifacts=("light", "Cost estimators that include quantum sieving exponents"),
        controls=(
            "moderate",
            "Parameters chosen with quantum cost models; diversity of assumptions",
        ),
        standards=(
            "moderate",
            "NIST security categories express required resistance to quantum as well as classical attack",
        ),
        research=(
            "heavy",
            "Quantum sieving with realistic memory models, quantum walks for decoding, dihedral hidden-subgroup attacks",
        ),
    ),
    topic(
        "Classical cryptanalysis",
        nature="cryptanalytic",
        confidence="high",
        one_line="Attacks on post-quantum schemes that need no quantum computer: algebraic, combinatorial and structural breaks, including the ones that eliminated candidates.",
        applies_when=[
            "Key-recovery, forgery or distinguishing attacks on post-quantum schemes using classical computation",
            "Algebraic attacks on multivariate schemes, torsion-point attacks on isogenies, structural attacks on code-based schemes",
            "Post-mortems of broken candidates and what they imply for surviving ones",
        ],
        does_not_apply_when=[
            "The contribution is a lattice-reduction algorithm or its analysis (Lattice reduction algorithms (LLL and BKZ))",
            "The attack exploits physical leakage rather than mathematics (Side-channel attacks)",
        ],
        user_signals=[
            "attack on SIDH",
            "Rainbow broken",
            "key recovery attack",
            "MinRank attack",
            "cryptanalysis of NIST candidate",
            "broken post-quantum scheme",
        ],
        similar=["Quantum cryptanalysis", "Lattice reduction algorithms (LLL and BKZ)"],
        related=[
            "Multivariate cryptography",
            "Isogeny-based cryptography",
            "Code-based cryptography",
            "NIST PQC standardization process",
        ],
        threat=(
            "heavy",
            "The realistic near-term risk: several candidates were broken on laptops, not quantum computers",
        ),
        event=(
            "heavy",
            "2022 saw Rainbow broken in a weekend on a laptop and SIKE broken in about an hour",
        ),
        artifacts=("moderate", "Published attack scripts, usually in SageMath or Magma"),
        controls=(
            "moderate",
            "Prefer long-studied assumptions; hybrid deployment hedges against a classical break",
        ),
        standards=(
            "moderate",
            "Breaks directly shaped NIST's selections and its request for more signature diversity",
        ),
        research=(
            "heavy",
            "Algebraic attack complexity, attacks on new signature candidates, hint-based attacks",
        ),
    ),
    topic(
        "Lattice reduction algorithms (LLL and BKZ)",
        nature="cryptanalytic",
        confidence="high",
        one_line="The algorithms that find short lattice vectors - LLL, BKZ, enumeration and sieving - and therefore determine how large lattice parameters must be.",
        applies_when=[
            "Improvements to or analyses of LLL, BKZ, enumeration and sieving",
            "Primal, dual and hybrid attack strategies against LWE and NTRU built on reduction",
            "Records and experiments from lattice challenges",
        ],
        does_not_apply_when=[
            "The paper turns attack costs into security-level claims for schemes (Quantum security levels and security estimations)",
            "The attack on the scheme is not lattice reduction (Classical cryptanalysis)",
        ],
        user_signals=[
            "BKZ",
            "LLL",
            "lattice sieving",
            "lattice enumeration",
            "primal attack",
            "dual attack",
            "G6K",
        ],
        similar=[
            "Lattice theory and geometry of numbers",
            "Classical cryptanalysis",
            "Quantum security levels and security estimations",
        ],
        related=["Lattice-based cryptography", "Quantum cryptanalysis"],
        threat=(
            "heavy",
            "The best known attacks on all standardized lattice schemes are reduction-based",
        ),
        event=(
            "moderate",
            "LLL (1982), BKZ (1994), BKZ 2.0 (2011), the G6K sieving framework (2019); a 2022 dual-attack report triggered a long debate about its validity",
        ),
        artifacts=(
            "heavy",
            "fplll, G6K and GPU sieving code; the Darmstadt lattice challenges",
        ),
        controls=("moderate", "Parameters set with margin over the best known reduction cost"),
        standards=(
            "moderate",
            "Core-SVP style estimates underpin the parameter sets in FIPS 203 and FIPS 204",
        ),
        research=(
            "heavy",
            "Sieving in practice, dual-attack heuristics, reduction for structured lattices",
        ),
    ),
    topic(
        "Side-channel attacks",
        nature="cryptanalytic",
        confidence="high",
        one_line="Recovering secrets from the physical behaviour of post-quantum implementations - power, electromagnetic emanation, timing, cache - and the masking and hiding countermeasures.",
        applies_when=[
            "Side-channel attacks on implementations of post-quantum schemes across leakage types",
            "Masking, shuffling and other countermeasures for post-quantum implementations and their cost",
            "Leakage assessment methodology and surveys for post-quantum cryptography",
        ],
        does_not_apply_when=[
            "The work concentrates on timing or power measurement specifically (Timing and power analysis)",
            "The attacker actively induces errors (Fault injection attacks)",
        ],
        user_signals=[
            "side-channel attack on Kyber",
            "masking Dilithium",
            "electromagnetic analysis",
            "leakage",
            "protected implementation",
            "higher-order masking",
        ],
        similar=["Timing and power analysis", "Fault injection attacks"],
        related=[
            "Constant-time implementations",
            "IoT and embedded-device cryptography",
            "ML-KEM (FIPS 203)",
            "Hardware acceleration and FPGA implementations",
        ],
        threat=(
            "heavy",
            "Unprotected lattice implementations leak keys from few traces; decapsulation oracles amplify small leaks",
        ),
        event=(
            "moderate",
            "Single-trace and chosen-ciphertext side-channel attacks on Kyber and Dilithium implementations were published repeatedly from 2019 onward",
        ),
        artifacts=(
            "moderate",
            "Masked implementations, leakage-evaluation platforms such as ChipWhisperer",
        ),
        controls=(
            "heavy",
            "Masking, shuffling, constant-time code and protected hardware; all carry real overhead",
        ),
        standards=(
            "light",
            "Evaluation follows general schemes such as FIPS 140-3 and Common Criteria rather than PQC-specific ones",
        ),
        research=(
            "heavy",
            "Efficient high-order masking, masking-friendly scheme design, machine-learning-assisted attacks",
        ),
    ),
    topic(
        "Timing and power analysis",
        nature="cryptanalytic",
        confidence="high",
        one_line="The two most common leakage channels examined closely: secret-dependent execution time, and simple, differential or correlation power analysis of post-quantum code.",
        applies_when=[
            "Timing attacks on post-quantum implementations, including remote and compiler-induced leaks",
            "Simple, differential, correlation and template power analysis of specific operations such as the NTT or sampling",
            "Measurement setups and trace-count results for these two channels",
        ],
        does_not_apply_when=[
            "The paper is about writing or verifying leak-free code rather than attacking (Constant-time implementations)",
            "The paper covers side channels broadly or countermeasures in general (Side-channel attacks)",
        ],
        user_signals=[
            "timing attack",
            "KyberSlash",
            "power analysis",
            "correlation power analysis",
            "simple power analysis",
            "secret-dependent timing",
        ],
        similar=["Side-channel attacks", "Constant-time implementations"],
        related=["Fault injection attacks", "Number theory and modular arithmetic"],
        threat=(
            "heavy",
            "Timing leaks can be exploited remotely; power analysis needs physical access but few traces",
        ),
        event=(
            "heavy",
            "KyberSlash (2023) and Clangover (2024) exposed timing leaks in widely used Kyber code, the latter introduced by the compiler",
        ),
        artifacts=(
            "moderate",
            "Leak-detection tools (dudect, valgrind-based checks) and public trace sets",
        ),
        controls=(
            "heavy",
            "Constant-time coding, compiler-output inspection, masking against power analysis",
        ),
        standards=(
            "light",
            "ISO/IEC 17825 covers timing and power leakage testing generically",
        ),
        research=(
            "heavy",
            "Compiler-induced leakage, attacks on the NTT and samplers, trace-efficient key recovery",
        ),
    ),
    topic(
        "Fault injection attacks",
        nature="cryptanalytic",
        confidence="high",
        one_line="Active physical attacks that corrupt a computation - by glitching, lasers or Rowhammer - so that faulty outputs of post-quantum schemes reveal the key.",
        applies_when=[
            "Fault attacks on signing, decapsulation or key generation of post-quantum schemes",
            "Software-induced faults such as Rowhammer applied to post-quantum implementations",
            "Fault countermeasures and their evaluation",
        ],
        does_not_apply_when=[
            "The attacker only observes leakage and injects nothing (Side-channel attacks)",
            "Faults are studied for reliability rather than as attacks",
        ],
        user_signals=[
            "fault attack",
            "fault injection",
            "differential fault analysis",
            "Rowhammer",
            "glitching",
            "loop-abort fault",
        ],
        similar=["Side-channel attacks"],
        related=[
            "Timing and power analysis",
            "ML-DSA (FIPS 204)",
            "SLH-DSA (FIPS 205)",
            "IoT and embedded-device cryptography",
        ],
        threat=(
            "moderate",
            "Deterministic signing is especially exposed; a single faulty signature can suffice",
        ),
        event=(
            "moderate",
            "Differential fault attacks on deterministic Dilithium (2018) motivated hedged signing; Rowhammer key recovery was shown against several schemes",
        ),
        artifacts=("light", "Fault-injection rigs and simulation frameworks"),
        controls=(
            "heavy",
            "Hedged or randomised signing, verify-after-sign, redundancy and infective computation",
        ),
        standards=(
            "moderate",
            "FIPS 204 makes hedged signing the default partly for this reason",
        ),
        research=(
            "heavy",
            "Fault models for the NTT and samplers, combined fault and side-channel attacks",
        ),
    ),
    topic(
        "Security proofs and reductions",
        nature="cryptanalytic",
        confidence="high",
        one_line="Proving that breaking a scheme implies solving its underlying hard problem, including the transforms and oracle models that post-quantum proofs depend on.",
        applies_when=[
            "Proofs for the Fujisaki-Okamoto and Fiat-Shamir transforms, especially in the quantum random oracle model",
            "IND-CCA, EUF-CMA and stronger notions such as binding, proven for post-quantum schemes",
            "Tightness of reductions and its effect on parameter choice",
        ],
        does_not_apply_when=[
            "The result is about the hardness of the underlying problem itself (Computational complexity theory)",
            "The proof is machine-checked against real code (Formal verification of PQC implementations)",
        ],
        user_signals=[
            "Fujisaki-Okamoto transform",
            "QROM proof",
            "IND-CCA security",
            "tight reduction",
            "Fiat-Shamir with aborts proof",
            "provable security",
        ],
        similar=[
            "Computational complexity theory",
            "Formal verification of PQC implementations",
        ],
        related=[
            "Hash functions and algebraic structures",
            "Probability theory and statistics",
            "Key derivation and combination mechanisms",
        ],
        threat=(
            "moderate",
            "Gaps and errors in proofs can hide real weaknesses; non-tight reductions leave parameters unjustified",
        ),
        event=(
            "moderate",
            "Flaws in the original Fiat-Shamir-with-aborts proof were repaired in 2023; binding properties of KEMs became a design criterion",
        ),
        artifacts=(
            "light",
            "Proof assistants and frameworks such as EasyCrypt for checking arguments",
        ),
        controls=(
            "moderate",
            "Use transforms with QROM proofs; hash the public key and ciphertext into derived keys",
        ),
        standards=(
            "moderate",
            "FIPS 203 adopts an implicit-rejection Fujisaki-Okamoto variant; NIST SP 800-227 discusses KEM security properties",
        ),
        research=(
            "heavy",
            "Tighter QROM reductions, multi-user security, binding and misuse-resistance notions",
        ),
    ),
    topic(
        "Quantum security levels and security estimations",
        nature="cryptanalytic",
        confidence="medium",
        one_line="Turning attack algorithms into numbers: NIST's five security categories, bit-security claims, and the cost models and estimators used to justify parameter sets.",
        applies_when=[
            "Concrete security estimates for specific parameter sets against classical and quantum attacks",
            "Cost models (core-SVP, gate counts, memory costs) and disagreements about them",
            "Tools that automate estimation, and proposals for defining security levels",
        ],
        does_not_apply_when=[
            "The contribution is the attack algorithm rather than the estimate (Lattice reduction algorithms (LLL and BKZ))",
            "The paper assesses organisational exposure rather than cryptographic strength (Quantum risk assessment)",
        ],
        user_signals=[
            "NIST security level",
            "security category",
            "bit security",
            "core-SVP",
            "lattice estimator",
            "how secure is Kyber-512",
        ],
        similar=["Lattice reduction algorithms (LLL and BKZ)"],
        related=[
            "Quantum cryptanalysis",
            "Key and signature sizes",
            "Grover's algorithm and its impact on symmetric cryptography",
            "Quantum gates and quantum circuits",
        ],
        threat=(
            "moderate",
            "Over-optimistic estimates would leave deployed parameters below their claimed level",
        ),
        event=(
            "moderate",
            "A public dispute over whether Kyber-512 meets category 1 ran through 2023",
        ),
        artifacts=("moderate", "The open-source lattice estimator and scheme-specific scripts"),
        controls=(
            "moderate",
            "Choose category 3 or 5 parameter sets where margin matters; CNSA 2.0 requires category 5",
        ),
        standards=(
            "heavy",
            "NIST's call defined categories 1 to 5 relative to AES key search and SHA collision search",
        ),
        research=(
            "heavy",
            "Realistic memory and gate cost models, estimator accuracy, security-level definitions",
        ),
    ),
]
