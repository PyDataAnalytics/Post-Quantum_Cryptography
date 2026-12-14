"""Category 7 - Hybrid Cryptography."""

from ._schema import topic

ENTRIES = [
    topic(
        "Classical and post-quantum cryptographic combinations",
        nature="protocol",
        confidence="high",
        one_line="The general case for and against running a traditional and a post-quantum algorithm together so the result is secure if either one holds.",
        applies_when=[
            "Rationale, terminology and taxonomy of post-quantum/traditional hybrid schemes",
            "Policy positions of agencies and standards bodies on hybrid versus pure post-quantum deployment",
            "Security goals for hybrids as a whole, across key establishment and signatures",
        ],
        does_not_apply_when=[
            "The paper is specifically about hybrid key establishment (Hybrid key exchange) or hybrid signing (Hybrid signatures)",
            "Hybrid means KEM-DEM public-key encryption or hybrid quantum-classical computing",
        ],
        user_signals=[
            "hybrid cryptography",
            "PQ/T hybrid",
            "hybrid vs pure post-quantum",
            "combine classical and post-quantum",
            "should we use hybrid",
            "dual algorithm",
        ],
        similar=["Hybrid key exchange", "Hybrid signatures"],
        related=[
            "Key derivation and combination mechanisms",
            "Migration from RSA and ECC",
            "Regulatory compliance and standards",
        ],
        threat=(
            "moderate",
            "Hybrids hedge two risks at once: a future quantum computer, and an unexpected break of a young post-quantum scheme",
        ),
        event=(
            "moderate",
            "European agencies such as BSI and ANSSI recommended hybrids for the transition, while CNSA 2.0 does not require them",
        ),
        artifacts=("moderate", "Hybrid modes in mainstream libraries and protocols"),
        controls=(
            "heavy",
            "Hybridisation is itself the control; its cost is extra bytes, computation and complexity",
        ),
        standards=(
            "heavy",
            "RFC 9794 fixes hybrid terminology; ETSI TS 103 744 and NIST SP 800-56C address hybrid key establishment",
        ),
        research=(
            "moderate",
            "Formal hybrid security notions, when to retire the classical component",
        ),
    ),
    topic(
        "Hybrid key exchange",
        nature="protocol",
        confidence="high",
        one_line="Combining a classical key exchange such as X25519 with a post-quantum KEM so the session key survives the failure of either component.",
        applies_when=[
            "Hybrid KEM and key-exchange constructions such as X25519 with ML-KEM, and X-Wing",
            "Security analysis of hybrid key establishment",
            "Deployment of hybrid groups across protocols",
        ],
        does_not_apply_when=[
            "The paper is about the combiner function in the abstract (Key derivation and combination mechanisms)",
            "The paper is about post-quantum key exchange without a classical component (Post-quantum key exchange)",
        ],
        user_signals=[
            "hybrid key exchange",
            "X25519MLKEM768",
            "X25519Kyber768",
            "hybrid KEM",
            "X-Wing",
            "ECDH plus ML-KEM",
        ],
        similar=[
            "Classical and post-quantum cryptographic combinations",
            "Post-quantum key exchange",
            "Key derivation and combination mechanisms",
        ],
        related=[
            "TLS 1.3 and post-quantum TLS",
            "ML-KEM (FIPS 203)",
            "VPN and IPsec",
            "SSH and secure authentication",
        ],
        threat=(
            "heavy",
            "Addresses harvest-now-decrypt-later while keeping classical security if the post-quantum KEM fails",
        ),
        event=(
            "heavy",
            "X25519 with ML-KEM-768 became the de facto default on the web; RFC 10024 standardized it for TLS 1.3 in 2026",
        ),
        artifacts=("heavy", "Hybrid groups in OpenSSL, BoringSSL, OpenSSH and others"),
        controls=(
            "heavy",
            "Enable a standardized hybrid group; bind both shares and ciphertexts into the key derivation",
        ),
        standards=(
            "heavy",
            "RFC 10024 and RFC 9954 for TLS 1.3; RFC 9370 for IKEv2; ETSI TS 103 744",
        ),
        research=(
            "moderate",
            "Binding properties of hybrid KEMs, generic versus tailored combiners",
        ),
    ),
    topic(
        "Hybrid signatures",
        nature="protocol",
        confidence="high",
        one_line="Pairing a classical signature with a post-quantum one - as a composite, in parallel, or nested - so forgery requires breaking both.",
        applies_when=[
            "Composite, concatenated and nested hybrid signature constructions",
            "Security properties specific to hybrid signatures, such as non-separability",
            "Hybrid certificates and their handling by relying parties",
        ],
        does_not_apply_when=[
            "The paper surveys post-quantum signatures without a classical component (Post-quantum digital signatures)",
            "The paper is about hybrid key establishment (Hybrid key exchange)",
        ],
        user_signals=[
            "hybrid signatures",
            "composite signatures",
            "composite ML-DSA",
            "dual signatures",
            "non-separability",
            "hybrid certificate",
        ],
        similar=[
            "Classical and post-quantum cryptographic combinations",
            "Post-quantum digital signatures",
        ],
        related=[
            "Public-key infrastructure (PKI)",
            "ML-DSA (FIPS 204)",
            "Downgrade attack prevention",
        ],
        threat=(
            "moderate",
            "Stripping one component to leave a weaker signature is the characteristic attack",
        ),
        event=(
            "moderate",
            "Composite ML-DSA for X.509 was published as RFC 10073",
        ),
        artifacts=("moderate", "Composite-signature support in CA software and test PKIs"),
        controls=(
            "moderate",
            "Non-separable composite constructions; verification policy that requires all components",
        ),
        standards=(
            "heavy",
            "RFC 10073 (composite ML-DSA); ITU-T X.509 alternative-signature extensions for parallel hybrids",
        ),
        research=(
            "moderate",
            "Separability notions, hybrid signature combiners, relying-party behaviour",
        ),
    ),
    topic(
        "Classical-PQC interoperability",
        nature="protocol",
        confidence="medium",
        one_line="Keeping systems talking to each other while some speak post-quantum and some do not: negotiation, backward compatibility and deployment breakage.",
        applies_when=[
            "Interoperability testing between implementations and across classical and post-quantum peers",
            "Breakage caused by larger messages: middlebox intolerance, fragmentation, protocol ossification",
            "Backward-compatibility strategies for mixed fleets during transition",
        ],
        does_not_apply_when=[
            "The paper is about attackers forcing a weaker algorithm (Downgrade attack prevention)",
            "The paper is about wiring PQC into a software library (Cryptographic library integration)",
        ],
        user_signals=[
            "interoperability",
            "backward compatibility",
            "legacy clients",
            "middlebox breaks ClientHello",
            "protocol ossification",
            "mixed classical and post-quantum fleet",
        ],
        similar=["Downgrade attack prevention"],
        related=[
            "Cryptographic library integration",
            "TLS 1.3 and post-quantum TLS",
            "Migration from RSA and ECC",
            "Cryptographic agility",
        ],
        threat=(
            "light",
            "Mainly an availability risk; fallbacks added for compatibility can open downgrade paths",
        ),
        event=(
            "moderate",
            "The first browser rollouts of post-quantum key exchange exposed servers and middleboxes that mishandled large ClientHello messages",
        ),
        artifacts=("moderate", "Interoperability test suites and public test endpoints"),
        controls=(
            "moderate",
            "Staged rollouts with telemetry, standards-compliant negotiation, vendor fixes",
        ),
        standards=(
            "moderate",
            "IETF interoperability events and shared test vectors; ACVP for algorithm conformance",
        ),
        research=(
            "moderate",
            "Internet-scale measurement of post-quantum readiness and breakage",
        ),
    ),
    topic(
        "Key derivation and combination mechanisms",
        nature="protocol",
        confidence="high",
        one_line="The combiner at the heart of every hybrid: how two or more shared secrets are merged into one key without losing the security of either.",
        applies_when=[
            "KEM combiners and their security proofs",
            "Key-derivation function choices for combining secrets, including dual-PRF arguments",
            "Which inputs - ciphertexts, public keys, labels - must be bound into the derived key",
        ],
        does_not_apply_when=[
            "The paper is about deploying a specific hybrid key exchange in a protocol (Hybrid key exchange)",
            "The paper is about key derivation with no hybrid or post-quantum aspect",
        ],
        user_signals=[
            "KEM combiner",
            "robust combiner",
            "dual-PRF",
            "concatenate shared secrets",
            "HKDF hybrid",
            "combine two shared secrets",
        ],
        similar=["Hybrid key exchange"],
        related=[
            "Security proofs and reductions",
            "Classical and post-quantum cryptographic combinations",
            "Hash functions and algebraic structures",
        ],
        threat=(
            "moderate",
            "A careless combiner can be weaker than its components, for example by failing to bind ciphertexts",
        ),
        event=(
            "moderate",
            "KEM combiners were formalised in 2018; X-Wing (2024) showed a tailored combiner can be simpler than a generic one",
        ),
        artifacts=("moderate", "Reference combiner implementations inside hybrid KEM code"),
        controls=(
            "heavy",
            "Use an analysed combiner; hash in ciphertexts and public keys unless the KEM already binds them",
        ),
        standards=(
            "heavy",
            "NIST SP 800-56C permits hybrid shared-secret concatenation; RFC 9954 and RFC 10024 specify the TLS combination",
        ),
        research=(
            "moderate",
            "Combiner robustness under weak components, binding, standard-model combiners",
        ),
    ),
    topic(
        "Downgrade attack prevention",
        nature="protocol",
        confidence="medium",
        one_line="Stopping an active attacker from steering two parties onto a quantum-vulnerable algorithm when both support a quantum-resistant one.",
        applies_when=[
            "Downgrade resilience of algorithm negotiation during the post-quantum transition",
            "Attacks that strip the post-quantum component from a hybrid or force a classical fallback",
            "Protocol and policy mechanisms that make negotiation tamper-evident",
        ],
        does_not_apply_when=[
            "Peers fail to connect for non-adversarial reasons (Classical-PQC interoperability)",
            "The downgrade concerns protocol versions with no algorithm or post-quantum angle",
        ],
        user_signals=[
            "downgrade attack",
            "downgrade resilience",
            "forced fallback to classical",
            "strip the post-quantum component",
            "algorithm negotiation attack",
            "fallback to RSA",
        ],
        similar=["Classical-PQC interoperability"],
        related=[
            "Hybrid signatures",
            "Cryptographic agility",
            "TLS 1.3 and post-quantum TLS",
            "Migration from RSA and ECC",
        ],
        threat=(
            "moderate",
            "As long as classical algorithms stay enabled, a quantum-capable attacker has reason to force their use",
        ),
        event=(
            "light",
            "Downgrade resilience was formalised for key exchange in 2016; the long coexistence period of the PQC transition renews its relevance",
        ),
        artifacts=("light", "Protocol analysers and test tools for negotiation behaviour"),
        controls=(
            "heavy",
            "Authenticate the full negotiation transcript; disable classical-only options once peers are ready",
        ),
        standards=(
            "moderate",
            "TLS 1.3 authenticates its negotiation; NIST IR 8547 sets dates after which classical algorithms are disallowed",
        ),
        research=(
            "moderate",
            "Downgrade analysis of hybrid and composite schemes, policy signalling mechanisms",
        ),
    ),
    topic(
        "Migration from RSA and ECC",
        nature="protocol",
        confidence="medium",
        one_line="The technical work of replacing RSA, Diffie-Hellman and elliptic-curve algorithms with post-quantum ones inside protocols, formats and products.",
        applies_when=[
            "Algorithm substitution in protocols and data formats, and the redesign it forces where there is no drop-in replacement",
            "Transition paths that use hybrids as a bridge away from RSA and ECC",
            "Case studies of replacing RSA or ECC in a concrete system",
        ],
        does_not_apply_when=[
            "The focus is organisational planning, sequencing and governance (Migration strategies for enterprise systems)",
            "The focus is the quantum attack on RSA and ECC rather than their replacement",
        ],
        user_signals=[
            "replace RSA",
            "replace ECDSA",
            "transition from ECC to post-quantum",
            "drop-in replacement",
            "PQC migration",
            "deprecate RSA",
        ],
        similar=["Migration strategies for enterprise systems"],
        related=[
            "Shor's algorithm and its impact on RSA and ECC",
            "Classical and post-quantum cryptographic combinations",
            "Cryptographic agility",
            "Classical-PQC interoperability",
        ],
        threat=(
            "heavy",
            "Every use of RSA, DH and ECC is a future break; key establishment is exposed already through recorded traffic",
        ),
        event=(
            "heavy",
            "NIST IR 8547, finalised in October 2026, deprecates quantum-vulnerable public-key algorithms after 2030 and disallows them after 2035",
        ),
        artifacts=("moderate", "Migration guides, protocol profiles and reference integrations"),
        controls=(
            "heavy",
            "Key establishment first, then signatures; hybrids where assurance in new schemes is still building",
        ),
        standards=(
            "heavy",
            "NIST IR 8547 and CNSA 2.0 set the retirement schedule; protocol RFCs define the replacements",
        ),
        research=(
            "moderate",
            "Protocol redesign for KEMs in place of Diffie-Hellman, migration case studies",
        ),
    ),
]
