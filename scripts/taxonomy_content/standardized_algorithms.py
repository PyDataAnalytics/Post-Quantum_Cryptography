"""Category 4 - Standardized Post-Quantum Algorithms."""

from ._schema import topic

ENTRIES = [
    topic(
        "ML-KEM (FIPS 203)",
        nature="construction",
        confidence="high",
        one_line="NIST's primary key-encapsulation standard, derived from CRYSTALS-Kyber and based on Module-LWE, used to establish shared secrets.",
        applies_when=[
            "The ML-KEM or Kyber specification, its parameter sets and its design rationale",
            "Security analysis, attacks and proofs that target ML-KEM or Kyber specifically",
            "Differences between Kyber as submitted and ML-KEM as standardized",
        ],
        does_not_apply_when=[
            "The paper is about KEM-based key establishment in general or inside a protocol (Post-quantum key exchange)",
            "ML stands for machine learning",
        ],
        user_signals=[
            "ML-KEM",
            "Kyber",
            "CRYSTALS-Kyber",
            "FIPS 203",
            "ML-KEM-768",
            "Kyber768",
        ],
        similar=["Lattice-based cryptography", "Post-quantum key exchange"],
        related=[
            "HQC",
            "Hybrid key exchange",
            "Software implementation of PQC algorithms",
            "Side-channel attacks",
        ],
        threat=(
            "moderate",
            "Lattice attacks on Module-LWE, plus implementation attacks on decapsulation",
        ),
        event=(
            "heavy",
            "Selected in 2022, published as FIPS 203 in August 2024; KyberSlash timing leaks found in implementations in 2023",
        ),
        artifacts=(
            "heavy",
            "Implementations in OpenSSL, BoringSSL, AWS-LC, liboqs, mlkem-native and many more",
        ),
        controls=(
            "heavy",
            "Constant-time and masked decapsulation; input validation checks required by the standard",
        ),
        standards=(
            "heavy",
            "FIPS 203; RFC 9935 for X.509; RFC 10024 for hybrid TLS groups; NIST SP 800-227 on KEM use",
        ),
        research=(
            "heavy",
            "Side-channel and fault analysis, formal verification, binding properties, deployment studies",
        ),
    ),
    topic(
        "ML-DSA (FIPS 204)",
        nature="construction",
        confidence="high",
        one_line="NIST's primary digital-signature standard, derived from CRYSTALS-Dilithium and built with the Fiat-Shamir-with-aborts technique over module lattices.",
        applies_when=[
            "The ML-DSA or Dilithium specification, parameter sets and design rationale",
            "Security analysis, attacks and proofs targeting ML-DSA or Dilithium specifically",
            "Hedged versus deterministic signing, pre-hash variants and other standard-level details",
        ],
        does_not_apply_when=[
            "The paper surveys or compares post-quantum signatures generally (Post-quantum digital signatures)",
            "The paper is about the Falcon-derived standard (FN-DSA (FALCON))",
        ],
        user_signals=[
            "ML-DSA",
            "Dilithium",
            "CRYSTALS-Dilithium",
            "FIPS 204",
            "ML-DSA-65",
            "Fiat-Shamir with aborts",
        ],
        similar=[
            "Lattice-based cryptography",
            "FN-DSA (FALCON)",
            "Post-quantum digital signatures",
        ],
        related=[
            "Hybrid signatures",
            "Public-key infrastructure (PKI)",
            "Fault injection attacks",
        ],
        threat=(
            "moderate",
            "Lattice attacks on Module-LWE and Module-SIS; fault and side-channel attacks on signing",
        ),
        event=(
            "heavy",
            "Selected in 2022 and published as FIPS 204 in August 2024",
        ),
        artifacts=(
            "heavy",
            "Implementations across OpenSSL, BoringSSL, liboqs, HSM firmware and embedded libraries",
        ),
        controls=(
            "heavy",
            "Hedged signing by default, masking of the signing path, fault countermeasures",
        ),
        standards=(
            "heavy",
            "FIPS 204; RFC 9881 for X.509 certificates; RFC 10073 for composite ML-DSA",
        ),
        research=(
            "heavy",
            "Masking, threshold variants, signature-size reductions and verified implementations",
        ),
    ),
    topic(
        "SLH-DSA (FIPS 205)",
        nature="construction",
        confidence="high",
        one_line="NIST's stateless hash-based signature standard, derived from SPHINCS+, offering the most conservative assumptions at the price of large, slow signatures.",
        applies_when=[
            "The SLH-DSA or SPHINCS+ specification, its parameter sets and trade-offs",
            "Security analysis and proofs specific to SPHINCS+ and SLH-DSA",
            "Optimised or reduced-size variants proposed for the standard",
        ],
        does_not_apply_when=[
            "The paper covers hash-based signatures in general or stateful schemes (Hash-based cryptography)",
            "The paper compares signature schemes across families (Post-quantum digital signatures)",
        ],
        user_signals=[
            "SLH-DSA",
            "SPHINCS+",
            "FIPS 205",
            "stateless hash-based signature",
            "SPHINCS",
            "hypertree",
        ],
        similar=["Hash-based cryptography"],
        related=[
            "Post-quantum digital signatures",
            "Key and signature sizes",
            "Fault injection attacks",
        ],
        threat=(
            "light",
            "Security rests only on hash-function properties; fault attacks on signing are the main practical concern",
        ),
        event=(
            "moderate",
            "Selected in 2022 and published as FIPS 205 in August 2024; an early SHA-256 parameter issue was fixed before standardization",
        ),
        artifacts=(
            "moderate",
            "Implementations in OpenSSL, liboqs and firmware-signing toolchains",
        ),
        controls=(
            "moderate",
            "Fault detection on signing; parameter choice between small and fast variants",
        ),
        standards=(
            "heavy",
            "FIPS 205; signatures range from about 7.9 kB to about 49.9 kB depending on parameter set",
        ),
        research=(
            "moderate",
            "Smaller parameter sets for limited signature counts, faster verification, tighter proofs",
        ),
    ),
    topic(
        "FN-DSA (FALCON)",
        nature="construction",
        confidence="high",
        one_line="The compact lattice signature derived from Falcon: hash-and-sign over NTRU lattices with fast-Fourier Gaussian sampling, giving small signatures but delicate implementation.",
        applies_when=[
            "The Falcon or FN-DSA design, parameters and the progress of its standardization",
            "Implementation issues specific to Falcon: floating-point arithmetic and Gaussian sampling",
            "Security analysis and attacks specific to Falcon",
        ],
        does_not_apply_when=[
            "The paper is about the Dilithium-derived standard (ML-DSA (FIPS 204))",
            "Falcon refers to something other than the signature scheme",
        ],
        user_signals=[
            "FN-DSA",
            "Falcon signature",
            "FIPS 206",
            "Falcon-512",
            "NTRU lattice signature",
            "hash-and-sign lattice",
        ],
        similar=["ML-DSA (FIPS 204)"],
        related=[
            "Lattice-based cryptography",
            "Improved lattice-based cryptography",
            "Post-quantum digital signatures",
            "Constant-time implementations",
        ],
        threat=(
            "moderate",
            "Lattice attacks on NTRU; side channels in floating-point Gaussian sampling",
        ),
        event=(
            "moderate",
            "Selected in 2022; NIST submitted the draft of FIPS 206 for approval in August 2025 and the standard is still in development",
        ),
        artifacts=(
            "moderate",
            "Reference and constant-time implementations; deployments in some blockchain systems",
        ),
        controls=(
            "moderate",
            "Constant-time or integer-only samplers; restricting signing to controlled environments",
        ),
        standards=(
            "moderate",
            "FIPS 206 is in development; IETF drafts for FN-DSA in certificates track it",
        ),
        research=(
            "heavy",
            "Masking-friendly successors, floating-point-free signing, side-channel analysis",
        ),
    ),
    topic(
        "Classic McEliece",
        nature="construction",
        confidence="high",
        one_line="The conservative code-based KEM built on binary Goppa codes: tiny ciphertexts and decades of cryptanalysis, at the cost of public keys from hundreds of kilobytes to over a megabyte.",
        applies_when=[
            "The Classic McEliece submission, its parameter sets and security analysis",
            "Deployment studies dealing with its very large public keys",
            "Its standardization path outside the NIST selections",
        ],
        does_not_apply_when=[
            "The paper is about the quasi-cyclic KEM NIST selected (HQC)",
            "The paper treats code-based schemes as a family (Code-based cryptography)",
        ],
        user_signals=[
            "Classic McEliece",
            "McEliece KEM",
            "binary Goppa KEM",
            "mceliece348864",
            "megabyte public key",
            "Niederreiter KEM",
        ],
        similar=["Code-based cryptography", "HQC"],
        related=[
            "Error-correcting codes",
            "Key and signature sizes",
            "NIST PQC standardization process",
        ],
        threat=(
            "light",
            "Information-set decoding is the best known attack and has improved only modestly in decades",
        ),
        event=(
            "moderate",
            "A fourth-round NIST candidate; NIST chose HQC instead in March 2025 while noting McEliece's ISO standardization",
        ),
        artifacts=(
            "moderate",
            "Reference code, liboqs, and use in some VPN and messaging products",
        ),
        controls=(
            "moderate",
            "Use for long-lived static keys where key size is tolerable",
        ),
        standards=(
            "moderate",
            "Not selected by NIST; pursued through ISO/IEC and recommended by some national agencies such as BSI",
        ),
        research=(
            "moderate",
            "Key-size handling in protocols, faster key generation, side-channel protection of decoding",
        ),
    ),
    topic(
        "HQC",
        nature="construction",
        confidence="high",
        one_line="Hamming Quasi-Cyclic, the code-based KEM NIST selected in 2025 as a backup to ML-KEM that relies on a different hardness assumption.",
        applies_when=[
            "The HQC design, parameters, security proofs and the changes made for standardization",
            "Implementation and side-channel work specific to HQC",
            "Comparisons between HQC and the alternatives NIST considered, such as BIKE",
        ],
        does_not_apply_when=[
            "The paper is about the Goppa-code KEM (Classic McEliece)",
            "HQC stands for something other than Hamming Quasi-Cyclic",
        ],
        user_signals=[
            "HQC",
            "Hamming Quasi-Cyclic",
            "HQC-KEM",
            "FIPS 207",
            "backup KEM",
            "HQC vs BIKE",
        ],
        similar=["Code-based cryptography", "Classic McEliece"],
        related=[
            "ML-KEM (FIPS 203)",
            "Error-correcting codes",
            "NIST PQC standardization process",
        ],
        threat=(
            "moderate",
            "Decoding attacks on quasi-cyclic codes; timing side channels in decoding and sampling",
        ),
        event=(
            "heavy",
            "Selected on 11 March 2025 (NIST IR 8545); a draft standard is expected to be followed by a final one around 2027",
        ),
        artifacts=("moderate", "Reference and optimised implementations; liboqs integration"),
        controls=(
            "moderate",
            "Constant-time decoding; a Fujisaki-Okamoto variant aligned with FIPS 203",
        ),
        standards=(
            "moderate",
            "To be standardized by NIST as HQC-KEM, with FIPS 207 the expected designation",
        ),
        research=(
            "moderate",
            "Side-channel attacks and defences, faster arithmetic, binding properties",
        ),
    ),
    topic(
        "NIST PQC standardization process",
        nature="governance",
        confidence="high",
        one_line="The multi-round public competition through which NIST selected and standardized post-quantum algorithms, including its criteria, status reports and follow-on calls.",
        applies_when=[
            "Accounts and analyses of the process itself: rounds, criteria, selections and rationale",
            "NIST status reports and the additional digital-signature call",
            "Lessons learned and critiques of the standardization process",
        ],
        does_not_apply_when=[
            "The paper is about what regulators require organisations to do with the standards (Regulatory compliance and standards)",
            "The paper analyses one algorithm rather than the process",
        ],
        user_signals=[
            "NIST PQC competition",
            "NIST round 3",
            "fourth round",
            "additional signatures",
            "why did NIST choose Kyber",
            "NIST status report",
        ],
        similar=["Regulatory compliance and standards"],
        related=[
            "ML-KEM (FIPS 203)",
            "ML-DSA (FIPS 204)",
            "HQC",
            "Post-quantum digital signatures",
            "Multivariate cryptography",
        ],
        threat=(
            "light",
            "The process exists because of the quantum threat; candidates broken mid-process showed its value",
        ),
        event=(
            "heavy",
            "Call in 2016; first selections July 2022; FIPS 203, 204 and 205 in August 2024; HQC selected March 2025",
        ),
        artifacts=(
            "moderate",
            "Submission packages, the pqc-forum mailing list and conference proceedings",
        ),
        controls=("light", "Open, multi-year public scrutiny as the assurance mechanism"),
        standards=(
            "heavy",
            "NIST IR 8413 (third round) and NIST IR 8545 (fourth round) document the decisions",
        ),
        research=(
            "moderate",
            "Evaluation methodology, the additional-signatures candidates, post-mortems on broken schemes",
        ),
    ),
]
