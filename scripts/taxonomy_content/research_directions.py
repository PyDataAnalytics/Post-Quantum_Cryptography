"""Category 10 - Research and Emerging Directions."""

from ._schema import topic

ENTRIES = [
    topic(
        "Improved lattice-based cryptography",
        nature="frontier",
        confidence="medium",
        one_line="Research pushing lattice schemes past the current standards: new assumptions, smaller signatures, easier masking, and threshold-friendly designs.",
        applies_when=[
            "New lattice constructions and assumptions such as the lattice isomorphism problem and module-NTRU",
            "Next-generation lattice signatures and KEMs aimed at smaller size or simpler protected implementation",
            "Improvements to the standardized lattice schemes that go beyond implementation tuning",
        ],
        does_not_apply_when=[
            "The paper presents the established lattice family or its standard assumptions (Lattice-based cryptography)",
            "The paper is an implementation optimisation of an existing scheme",
        ],
        user_signals=[
            "new lattice signature",
            "Hawk",
            "lattice isomorphism problem",
            "smaller than Dilithium",
            "masking-friendly lattice signature",
            "next-generation lattice scheme",
        ],
        similar=["Lattice-based cryptography"],
        related=[
            "FN-DSA (FALCON)",
            "Post-quantum digital signatures",
            "Post-quantum multiparty computation",
            "Lattice theory and geometry of numbers",
        ],
        threat=(
            "moderate",
            "Newer assumptions have had less cryptanalysis than Module-LWE and deserve more caution",
        ),
        event=(
            "moderate",
            "Lattice candidates in NIST's additional-signatures process and masking-oriented designs followed the 2022 selections",
        ),
        artifacts=("light", "Research prototypes and submission packages"),
        controls=("light", "Treat as experimental until analysis matures"),
        standards=(
            "light",
            "None yet; some designs are candidates in ongoing standardization calls",
        ),
        research=(
            "heavy",
            "Hash-and-sign without floating point, hint-based compression, new structured assumptions",
        ),
    ),
    topic(
        "Quantum-resistant zero-knowledge proofs",
        nature="frontier",
        confidence="medium",
        one_line="Zero-knowledge and succinct proof systems that stay sound and private against quantum attackers, built from lattices, hashes or codes.",
        applies_when=[
            "Lattice-based and hash-based zero-knowledge proofs and succinct arguments",
            "Post-quantum security analysis of existing proof systems, including proofs in the quantum random oracle model",
            "Efficiency improvements that bring post-quantum proof sizes and prover costs down",
        ],
        does_not_apply_when=[
            "The proof system relies on pairings or discrete logarithms and makes no post-quantum claim",
            "The paper uses in-the-head proof techniques only to build a signature scheme (Post-quantum digital signatures)",
        ],
        user_signals=[
            "post-quantum zero-knowledge",
            "lattice-based SNARK",
            "zk-STARK",
            "post-quantum SNARK",
            "hash-based proof system",
            "quantum-safe ZK",
        ],
        similar=["Post-quantum multiparty computation"],
        related=[
            "Quantum-resistant blockchain protocols",
            "Hash functions and algebraic structures",
            "Security proofs and reductions",
            "Quantum-safe identity and authentication systems",
        ],
        threat=(
            "moderate",
            "Pairing-based SNARKs in production fall to Shor's algorithm; rewinding proofs need care against quantum provers",
        ),
        event=(
            "moderate",
            "Hash-based STARK-style systems reached production in blockchains; compact lattice proof systems appeared from 2022 onward",
        ),
        artifacts=(
            "moderate",
            "Open-source provers for hash-based systems; research code for lattice-based ones",
        ),
        controls=(
            "light",
            "Prefer transparent hash-based systems where quantum resistance matters now",
        ),
        standards=(
            "light",
            "Community standardization efforts are early; no formal post-quantum ZK standard",
        ),
        research=(
            "heavy",
            "Succinct lattice arguments, folding schemes from lattices, QROM soundness",
        ),
    ),
    topic(
        "Post-quantum multiparty computation",
        nature="frontier",
        confidence="medium",
        one_line="Secure multiparty and threshold protocols with quantum-resistant building blocks, including distributed key generation and threshold signing for the new standards.",
        applies_when=[
            "Threshold versions of post-quantum signatures and KEMs",
            "Multiparty computation whose components (oblivious transfer, commitments) are post-quantum",
            "Distributed key generation and custody for post-quantum keys",
        ],
        does_not_apply_when=[
            "The focus is computing on encrypted data with a single key holder (Post-quantum homomorphic encryption)",
            "The focus is proving statements in zero knowledge (Quantum-resistant zero-knowledge proofs)",
        ],
        user_signals=[
            "threshold ML-DSA",
            "threshold Dilithium",
            "post-quantum MPC",
            "post-quantum oblivious transfer",
            "distributed key generation lattice",
            "threshold post-quantum signature",
        ],
        similar=[
            "Quantum-resistant zero-knowledge proofs",
            "Post-quantum homomorphic encryption",
        ],
        related=[
            "Improved lattice-based cryptography",
            "ML-DSA (FIPS 204)",
            "Key management and certificate lifecycle",
        ],
        threat=(
            "moderate",
            "Threshold custody widely used for elliptic-curve keys has no equally efficient post-quantum counterpart yet",
        ),
        event=(
            "moderate",
            "NIST's threshold-cryptography call (NIST IR 8214C) invited post-quantum threshold schemes",
        ),
        artifacts=("light", "Research prototypes of threshold lattice signatures"),
        controls=("light", "Interim use of secret-shared keys inside trusted hardware"),
        standards=("light", "NIST's threshold call is the main standardization venue"),
        research=(
            "heavy",
            "Efficient threshold ML-DSA, threshold-friendly signature designs, post-quantum OT extension",
        ),
    ),
    topic(
        "Post-quantum homomorphic encryption",
        nature="frontier",
        confidence="medium",
        one_line="Computing on encrypted data with lattice-based homomorphic schemes, viewed through their quantum resistance and concrete security.",
        applies_when=[
            "Fully and levelled homomorphic encryption schemes (BGV, BFV, CKKS, TFHE) and their security against quantum attackers",
            "Parameter selection and security estimation for homomorphic encryption",
            "Advances in bootstrapping and efficiency that bear on secure parameterisation",
        ],
        does_not_apply_when=[
            "The paper applies homomorphic encryption to a use case without discussing the scheme or its security",
            "The focus is interactive computation among several parties (Post-quantum multiparty computation)",
        ],
        user_signals=[
            "fully homomorphic encryption",
            "FHE",
            "CKKS",
            "TFHE",
            "is FHE quantum safe",
            "homomorphic encryption parameters",
        ],
        similar=["Post-quantum multiparty computation"],
        related=[
            "Lattice-based cryptography",
            "Quantum security levels and security estimations",
            "Lattice reduction algorithms (LLL and BKZ)",
        ],
        threat=(
            "moderate",
            "Large moduli weaken the underlying LWE instance; approximate schemes need care against key recovery from decryptions",
        ),
        event=(
            "moderate",
            "A 2021 passive attack on CKKS showed approximate decryption results can leak the key if released unprotected",
        ),
        artifacts=(
            "heavy",
            "Mature open libraries such as OpenFHE, Microsoft SEAL, Lattigo and TFHE-rs",
        ),
        controls=(
            "moderate",
            "Follow community security tables; add noise flooding where decryptions are shared",
        ),
        standards=(
            "moderate",
            "The HomomorphicEncryption.org community standard; ISO/IEC work on fully homomorphic encryption",
        ),
        research=(
            "heavy",
            "Faster bootstrapping, hardware acceleration, tighter security estimates",
        ),
    ),
    topic(
        "Quantum-resistant blockchain protocols",
        nature="frontier",
        confidence="medium",
        one_line="New ledger, consensus and transaction designs that are quantum-resistant from the outset rather than retrofitted.",
        applies_when=[
            "Blockchain and consensus protocols designed around post-quantum signatures or hash-based constructions",
            "Signature aggregation and compression techniques that make post-quantum transactions affordable",
            "Post-quantum smart-contract platforms, wallets and account-abstraction designs",
        ],
        does_not_apply_when=[
            "The paper analyses the quantum vulnerability or migration of an existing chain (Blockchain and distributed ledger security)",
            "The blockchain work has no post-quantum element",
        ],
        user_signals=[
            "quantum-resistant blockchain",
            "post-quantum consensus",
            "post-quantum signature aggregation",
            "hash-based blockchain signatures",
            "quantum-secure ledger",
            "post-quantum wallet",
        ],
        similar=["Blockchain and distributed ledger security"],
        related=[
            "Hash-based cryptography",
            "Quantum-resistant zero-knowledge proofs",
            "Post-quantum digital signatures",
            "Key and signature sizes",
        ],
        threat=(
            "moderate",
            "Signature size, not security, is the binding constraint: post-quantum signatures cost orders of magnitude more block space",
        ),
        event=(
            "moderate",
            "Ledgers built on hash-based or lattice signatures launched from 2018 onward; major chains began research programmes on post-quantum signatures",
        ),
        artifacts=(
            "moderate",
            "Open-source quantum-resistant ledgers and prototype aggregation schemes",
        ),
        controls=(
            "light",
            "Design for signature agility so the scheme can be replaced by governance",
        ),
        standards=("empty", "No formal standards"),
        research=(
            "heavy",
            "Aggregation via post-quantum proofs, stateless hash-based signing for validators",
        ),
    ),
    topic(
        "Formal verification of PQC implementations",
        nature="frontier",
        confidence="high",
        one_line="Machine-checked proofs that post-quantum code is functionally correct, memory-safe and constant-time, and that it matches the specification it claims to implement.",
        applies_when=[
            "Formally verified implementations of post-quantum schemes and the toolchains that produce them",
            "Machine-checked security proofs connected to executable specifications",
            "Verification of properties such as constant-time behaviour and absence of undefined behaviour",
        ],
        does_not_apply_when=[
            "The proof is a pen-and-paper security reduction (Security proofs and reductions)",
            "The paper tests for timing leaks without proving their absence (Constant-time implementations)",
        ],
        user_signals=[
            "formally verified Kyber",
            "verified ML-KEM",
            "EasyCrypt",
            "Jasmin",
            "machine-checked proof",
            "high-assurance cryptography",
        ],
        similar=["Security proofs and reductions"],
        related=[
            "Constant-time implementations",
            "Software implementation of PQC algorithms",
            "ML-KEM (FIPS 203)",
            "Secure messaging",
        ],
        threat=(
            "moderate",
            "Subtle bugs in complex new code - missed reductions, bounds errors, timing leaks - are what verification targets",
        ),
        event=(
            "moderate",
            "Machine-checked correctness and security proofs for Kyber implementations appeared in 2023-2024, and verified ML-KEM code entered production libraries",
        ),
        artifacts=(
            "moderate",
            "libjade, libcrux and mlkem-native; toolchains including Jasmin, EasyCrypt, hax and CBMC",
        ),
        controls=("moderate", "Adopt verified implementations where available"),
        standards=("light", "No requirement for formal verification in current validation schemes"),
        research=(
            "heavy",
            "Verified ML-DSA, verification of vectorised code, linking proofs from specification to binary",
        ),
    ),
    topic(
        "Quantum-safe identity and authentication systems",
        nature="frontier",
        confidence="low",
        one_line="Research on identity systems that survive quantum attack: post-quantum credentials, identity-based schemes, electronic identity and privacy-preserving authentication.",
        applies_when=[
            "Post-quantum anonymous credentials, group and ring signatures, and identity-based encryption",
            "Quantum-safe designs for national electronic identity, digital wallets and decentralised identity",
            "New authentication system architectures built on post-quantum primitives",
        ],
        does_not_apply_when=[
            "The paper upgrades an existing login or remote-access protocol (SSH and secure authentication)",
            "The paper is about certificate formats and CA operations (Public-key infrastructure (PKI))",
        ],
        user_signals=[
            "post-quantum anonymous credentials",
            "quantum-safe digital identity",
            "post-quantum identity-based encryption",
            "post-quantum eID",
            "quantum-safe wallet credentials",
            "post-quantum group signature",
        ],
        similar=["SSH and secure authentication"],
        related=[
            "Public-key infrastructure (PKI)",
            "Quantum-resistant zero-knowledge proofs",
            "Post-quantum digital signatures",
        ],
        threat=(
            "moderate",
            "Identity credentials are long-lived, and privacy features in today's systems lean on quantum-vulnerable pairings",
        ),
        event=(
            "light",
            "Digital-identity wallet programmes created demand for post-quantum credentials with selective disclosure",
        ),
        artifacts=("light", "Research prototypes"),
        controls=("light", "Hybrid issuance and crypto-agile credential formats in the interim"),
        standards=("light", "Standardization is at an early, exploratory stage"),
        research=(
            "heavy",
            "Efficient lattice-based anonymous credentials, post-quantum blind and group signatures",
        ),
    ),
]
