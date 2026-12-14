"""Category 2 - Mathematical Foundations."""

from ._schema import topic

ENTRIES = [
    topic(
        "Number theory and modular arithmetic",
        nature="foundational",
        confidence="high",
        one_line="The integer arithmetic underneath both the schemes being retired and their replacements: modular reduction, the number-theoretic transform, factoring and discrete logarithms.",
        applies_when=[
            "Modular reduction techniques (Montgomery, Barrett) and the number-theoretic transform as used in lattice schemes",
            "The number-theoretic problems behind RSA and ECC, treated as mathematics rather than as a quantum target",
            "Choices of moduli and their arithmetic consequences for scheme design",
        ],
        does_not_apply_when=[
            "The object of study is arithmetic in polynomial rings or extension fields (Finite fields and polynomial rings)",
            "The work is pure number theory with no cryptographic use",
        ],
        user_signals=[
            "number theoretic transform",
            "NTT",
            "Montgomery reduction",
            "Barrett reduction",
            "modular arithmetic",
            "choice of modulus q",
        ],
        similar=["Finite fields and polynomial rings"],
        related=[
            "Shor's algorithm and its impact on RSA and ECC",
            "Software implementation of PQC algorithms",
            "Isogeny-based cryptography",
        ],
        threat=(
            "light",
            "Arithmetic shortcuts are a classic source of timing leaks and correctness bugs",
        ),
        event=(
            "light",
            "KyberSlash (2023) traced a timing leak to a secret-dependent division in modular reduction code",
        ),
        artifacts=(
            "heavy",
            "Reference and optimised NTT and reduction routines in every lattice implementation",
        ),
        controls=(
            "moderate",
            "Constant-time reduction, lazy-reduction bounds checked by tools or proofs",
        ),
        standards=(
            "moderate",
            "FIPS 203 and FIPS 204 fix the moduli (3329 and 8380417) and specify the NTT exactly",
        ),
        research=(
            "moderate",
            "Faster NTTs, incomplete NTTs and reduction strategies for new moduli",
        ),
    ),
    topic(
        "Computational complexity theory",
        nature="foundational",
        confidence="high",
        one_line="The hardness landscape post-quantum security rests on: which problems are believed hard for quantum computers, and how worst-case hardness connects to the average case.",
        applies_when=[
            "Hardness results and reductions for lattice, decoding, multivariate and isogeny problems",
            "Worst-case to average-case reductions and their quantitative meaning",
            "Quantum complexity classes and what they imply about candidate hard problems",
        ],
        does_not_apply_when=[
            "The reduction proves the security of a specific scheme or transform (Security proofs and reductions)",
            "The work estimates concrete attack cost rather than asymptotic hardness (Quantum security levels and security estimations)",
        ],
        user_signals=[
            "worst-case to average-case",
            "NP-hard",
            "hardness assumption",
            "BQP",
            "is LWE hard",
            "complexity of SVP",
        ],
        similar=["Security proofs and reductions", "Lattice theory and geometry of numbers"],
        related=[
            "Quantum algorithms relevant to cryptography",
            "Lattice-based cryptography",
            "Code-based cryptography",
        ],
        threat=(
            "moderate",
            "A new algorithm for an assumed-hard problem would undermine every scheme built on it",
        ),
        event=(
            "moderate",
            "Ajtai (1996) and Regev (2005) connected average-case lattice problems to worst-case hardness",
        ),
        artifacts=("empty", "Theoretical; no operational artifacts"),
        controls=(
            "light",
            "Diversity of assumptions across standardized schemes hedges against a single failure",
        ),
        standards=(
            "light",
            "NIST chose HQC as a second KEM specifically for its different hardness assumption",
        ),
        research=(
            "heavy",
            "Fine-grained hardness, the gap between structured and unstructured lattices, quantum reductions",
        ),
    ),
    topic(
        "Lattice theory and geometry of numbers",
        nature="foundational",
        confidence="high",
        one_line="The mathematics of point lattices: short and close vectors, ideal and module lattices, Gaussian measures and the geometric invariants that scheme security is stated in.",
        applies_when=[
            "Structural results about lattices, ideal lattices and module lattices used in cryptography",
            "The shortest and closest vector problems and their variants as mathematical objects",
            "Gaussian measures, smoothing parameters and transference results",
        ],
        does_not_apply_when=[
            "The paper builds an encryption or signature scheme (Lattice-based cryptography)",
            "The paper presents an algorithm for finding short vectors (Lattice reduction algorithms (LLL and BKZ))",
        ],
        user_signals=[
            "shortest vector problem",
            "closest vector problem",
            "ideal lattices",
            "module lattices",
            "smoothing parameter",
            "geometry of numbers",
        ],
        similar=[
            "Lattice-based cryptography",
            "Lattice reduction algorithms (LLL and BKZ)",
            "Computational complexity theory",
        ],
        related=["Probability theory and statistics", "Finite fields and polynomial rings"],
        threat=(
            "moderate",
            "Extra algebraic structure in ideal and module lattices is the main place a surprise attack could come from",
        ),
        event=(
            "moderate",
            "Quantum algorithms for short vectors in ideal lattices (2016 onward) prompted scrutiny of structured assumptions",
        ),
        artifacts=("light", "Computer-algebra tooling such as fplll and SageMath"),
        controls=(
            "light",
            "Conservative choices: module rank above one, unstructured fallbacks such as FrodoKEM",
        ),
        standards=("empty", "No standards at this level of abstraction"),
        research=(
            "heavy",
            "Micciancio-Regev Gaussian techniques, ideal-SVP algorithms and module-lattice structure",
        ),
    ),
    topic(
        "Probability theory and statistics",
        nature="foundational",
        confidence="medium",
        one_line="The probabilistic toolkit of post-quantum design and analysis: error distributions, discrete Gaussians, rejection sampling, divergence measures and failure probabilities.",
        applies_when=[
            "Analysis of error and secret distributions in LWE-type schemes",
            "Statistical distance and Renyi divergence arguments in security proofs",
            "Decryption-failure and rejection-rate calculations that set parameters",
        ],
        does_not_apply_when=[
            "The concern is how random bits are generated and protected in an implementation (Secure random number generation)",
            "The statistics serve an unrelated application",
        ],
        user_signals=[
            "discrete Gaussian",
            "Renyi divergence",
            "centered binomial distribution",
            "rejection sampling",
            "decryption failure probability",
            "error distribution",
        ],
        similar=["Secure random number generation"],
        related=[
            "Lattice-based cryptography",
            "Security proofs and reductions",
            "Lattice theory and geometry of numbers",
        ],
        threat=(
            "moderate",
            "Distribution mismatches leak secrets: decryption-failure attacks and biased-nonce or biased-sample attacks",
        ),
        event=(
            "light",
            "Failure-boosting attacks on early lattice KEM parameters led to much lower target failure rates",
        ),
        artifacts=(
            "moderate",
            "Sampler implementations and statistical test suites for their output",
        ),
        controls=(
            "moderate",
            "Negligible failure probabilities, simpler distributions such as centered binomial in place of Gaussians",
        ),
        standards=(
            "moderate",
            "FIPS 203 and FIPS 204 specify the exact sampling procedures and rejection bounds",
        ),
        research=(
            "moderate",
            "Renyi-based proofs, tighter failure analysis and sampler precision requirements",
        ),
    ),
    topic(
        "Finite fields and polynomial rings",
        nature="foundational",
        confidence="high",
        one_line="The algebra that gives structured schemes their efficiency: cyclotomic and other polynomial rings, extension fields, and fast multiplication in them.",
        applies_when=[
            "Ring choices such as power-of-two cyclotomics and their algebraic properties",
            "Polynomial multiplication algorithms (NTT-based, Toom-Cook, Karatsuba) for cryptographic rings",
            "Finite-field arithmetic for code-based, multivariate and isogeny schemes",
        ],
        does_not_apply_when=[
            "The focus is integer modular reduction rather than ring structure (Number theory and modular arithmetic)",
            "The paper reports an optimised implementation on a specific platform (Software implementation of PQC algorithms)",
        ],
        user_signals=[
            "cyclotomic ring",
            "polynomial ring Rq",
            "polynomial multiplication",
            "Toom-Cook",
            "finite field arithmetic",
            "GF(2^m)",
        ],
        similar=["Number theory and modular arithmetic"],
        related=[
            "Lattice-based cryptography",
            "Software implementation of PQC algorithms",
            "Lattice theory and geometry of numbers",
        ],
        threat=(
            "light",
            "Ring structure is what attacks on structured lattices try to exploit",
        ),
        event=(
            "light",
            "NTRU Prime argued for rings without the subfields and automorphisms of cyclotomics",
        ),
        artifacts=(
            "moderate",
            "Multiplication kernels shared across libraries; computer-algebra packages",
        ),
        controls=(
            "light",
            "Ring selection as a design-time hedge: module rank, non-cyclotomic options",
        ),
        standards=(
            "moderate",
            "The ring Z_q[X]/(X^256+1) is fixed by FIPS 203 and FIPS 204",
        ),
        research=(
            "moderate",
            "Multiplication for NTT-unfriendly rings, algebraic attacks exploiting ring structure",
        ),
    ),
    topic(
        "Error-correcting codes",
        nature="foundational",
        confidence="high",
        one_line="The coding theory that code-based schemes are built from: Goppa, quasi-cyclic, MDPC and rank-metric codes, and the hardness of decoding a random linear code.",
        applies_when=[
            "Properties of code families used in cryptography and how distinguishable they are from random codes",
            "Decoding algorithms and decoding-failure behaviour relevant to cryptographic use",
            "Hardness of generic decoding in the Hamming and rank metrics",
        ],
        does_not_apply_when=[
            "The paper builds or attacks a cryptosystem rather than studying the codes (Code-based cryptography)",
            "The codes are studied for communication or storage, or for quantum error correction",
        ],
        user_signals=[
            "Goppa codes",
            "quasi-cyclic codes",
            "MDPC",
            "rank metric",
            "syndrome decoding hardness",
            "decoding failure rate",
        ],
        similar=["Code-based cryptography"],
        related=["Classic McEliece", "HQC", "Computational complexity theory"],
        threat=(
            "moderate",
            "Structure in a code family can allow key recovery; decoding failures can leak the secret key",
        ),
        event=(
            "moderate",
            "Many structured code proposals were broken; binary Goppa codes have withstood attack since 1978",
        ),
        artifacts=("light", "Decoder implementations and code-construction tooling"),
        controls=(
            "moderate",
            "Conservative code families, and decoders with provably negligible failure rates",
        ),
        standards=(
            "light",
            "Standardized schemes fix the code family: binary Goppa (Classic McEliece), concatenated Reed-Muller and Reed-Solomon (HQC)",
        ),
        research=(
            "heavy",
            "Decoding-failure analysis for QC-MDPC, rank-metric cryptography, distinguishers for structured codes",
        ),
    ),
    topic(
        "Hash functions and algebraic structures",
        nature="foundational",
        confidence="medium",
        one_line="Two kinds of building block every scheme leans on: hash functions modelled as random oracles, and the groups, rings, modules and group actions that constructions are defined over.",
        applies_when=[
            "Security properties of hash functions against quantum adversaries, and the quantum random oracle model",
            "Extendable-output functions as used for seed expansion and sampling inside schemes",
            "Abstract algebraic frameworks such as cryptographic group actions",
        ],
        does_not_apply_when=[
            "The paper builds signatures out of hash functions (Hash-based cryptography)",
            "The paper assesses symmetric primitives' overall post-quantum security margin (Symmetric cryptography)",
        ],
        user_signals=[
            "quantum random oracle model",
            "QROM",
            "SHAKE",
            "collision resistance against quantum",
            "group action",
            "extendable output function",
        ],
        similar=["Hash-based cryptography", "Symmetric cryptography"],
        related=[
            "Security proofs and reductions",
            "Isogeny-based cryptography",
            "Finite fields and polynomial rings",
        ],
        threat=(
            "light",
            "Quantum collision search gives at most a cube-root speedup; structural weaknesses matter more than generic ones",
        ),
        event=(
            "light",
            "The quantum random oracle model (2011) changed how hash-based transforms have to be proven",
        ),
        artifacts=(
            "heavy",
            "SHA-3 and SHAKE implementations, which dominate the runtime of several schemes",
        ),
        controls=(
            "moderate",
            "Domain separation and adequately long outputs",
        ),
        standards=(
            "heavy",
            "FIPS 202 (SHA-3, SHAKE) and FIPS 180-4 (SHA-2) are normative dependencies of the PQC standards",
        ),
        research=(
            "moderate",
            "QROM proof techniques, group-action cryptography, algebraic hash constructions",
        ),
    ),
]
