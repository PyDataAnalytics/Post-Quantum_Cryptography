"""Category 6 - Cryptographic Protocols and Applications."""

from ._schema import topic

ENTRIES = [
    topic(
        "Post-quantum key exchange",
        nature="protocol",
        confidence="high",
        one_line="Establishing shared keys with quantum-resistant mechanisms: KEM-based key exchange and authenticated key exchange, independent of any one protocol.",
        applies_when=[
            "Generic key-exchange and authenticated-key-exchange constructions from post-quantum KEMs",
            "Comparisons of KEMs for key establishment and the consequences of having no drop-in Diffie-Hellman replacement",
            "Early deployments and experiments with post-quantum key agreement",
        ],
        does_not_apply_when=[
            "The paper is about combining post-quantum and classical key exchange (Hybrid key exchange)",
            "The paper is about one protocol's handshake (TLS 1.3 and post-quantum TLS) or one algorithm (ML-KEM (FIPS 203))",
        ],
        user_signals=[
            "post-quantum key exchange",
            "KEM vs Diffie-Hellman",
            "post-quantum authenticated key exchange",
            "key encapsulation mechanism",
            "non-interactive key exchange",
            "PQ key agreement",
        ],
        similar=["ML-KEM (FIPS 203)", "Hybrid key exchange", "TLS 1.3 and post-quantum TLS"],
        related=["Secure messaging", "VPN and IPsec", "Harvest-now-decrypt-later threats"],
        threat=(
            "heavy",
            "Key exchange is the part of a protocol exposed to harvest-now-decrypt-later, so it is migrated first",
        ),
        event=(
            "moderate",
            "NewHope trials in Chrome (2016) and the CECPQ experiments paved the way for today's default deployments",
        ),
        artifacts=("heavy", "KEM APIs in all major libraries; protocol integrations via liboqs"),
        controls=(
            "heavy",
            "Deploy a post-quantum KEM, usually in hybrid with X25519 or ECDH, as early as possible",
        ),
        standards=(
            "heavy",
            "FIPS 203 and NIST SP 800-227; protocol RFCs such as RFC 10024 build on them",
        ),
        research=(
            "heavy",
            "KEM-based AKE, post-quantum NIKE, deniability and anonymity properties",
        ),
    ),
    topic(
        "Post-quantum digital signatures",
        nature="protocol",
        confidence="high",
        one_line="The landscape of quantum-resistant signatures across all families, compared by size, speed and assumptions, and how applications choose among them.",
        applies_when=[
            "Cross-family surveys and comparisons of post-quantum signature schemes",
            "Candidates in NIST's additional-signatures process and other new designs considered together",
            "Selecting signature schemes for particular applications and constraints",
        ],
        does_not_apply_when=[
            "The paper is about a single standardized scheme (ML-DSA (FIPS 204), SLH-DSA (FIPS 205) or FN-DSA (FALCON))",
            "The paper is about pairing post-quantum with classical signatures (Hybrid signatures)",
        ],
        user_signals=[
            "post-quantum signatures",
            "which PQ signature should I use",
            "signature scheme comparison",
            "additional signature candidates",
            "MPC-in-the-head signature",
            "small post-quantum signature",
        ],
        similar=["ML-DSA (FIPS 204)", "Hybrid signatures"],
        related=[
            "SLH-DSA (FIPS 205)",
            "FN-DSA (FALCON)",
            "Multivariate cryptography",
            "Isogeny-based cryptography",
            "Key and signature sizes",
            "NIST PQC standardization process",
        ],
        threat=(
            "moderate",
            "Signature forgery needs a quantum computer at the time of attack, but long-lived roots and firmware keys make early migration necessary",
        ),
        event=(
            "moderate",
            "NIST opened a call for additional signature schemes in 2022 to diversify beyond lattices",
        ),
        artifacts=(
            "heavy",
            "Implementations of standardized and candidate schemes in liboqs and PQClean",
        ),
        controls=(
            "moderate",
            "Match scheme to use: ML-DSA for general use, hash-based for firmware and roots",
        ),
        standards=(
            "heavy",
            "FIPS 204 and FIPS 205 are final; FIPS 206 and the additional-signatures process are in progress",
        ),
        research=(
            "heavy",
            "MPC-in-the-head and VOLE-in-the-head schemes, compact multivariate and isogeny signatures",
        ),
    ),
    topic(
        "Public-key infrastructure (PKI)",
        nature="protocol",
        confidence="high",
        one_line="Moving certificates, certificate authorities and the trust chains built on them to quantum-resistant signatures and keys.",
        applies_when=[
            "Post-quantum and hybrid X.509 certificates, chains, revocation and transparency",
            "Effects of large keys and signatures on certificate-based protocols, and redesigns such as Merkle Tree Certificates",
            "CA and trust-store migration planning",
        ],
        does_not_apply_when=[
            "The focus is operating keys and certificates inside one organisation (Key management and certificate lifecycle)",
            "The PKI work has no post-quantum element",
        ],
        user_signals=[
            "post-quantum certificates",
            "PQ X.509",
            "quantum-safe PKI",
            "composite certificates",
            "Merkle Tree Certificates",
            "post-quantum root CA",
        ],
        similar=["Key management and certificate lifecycle"],
        related=[
            "Hybrid signatures",
            "TLS 1.3 and post-quantum TLS",
            "ML-DSA (FIPS 204)",
            "Key and signature sizes",
            "Quantum-safe identity and authentication systems",
        ],
        threat=(
            "moderate",
            "A quantum attacker could forge certificates; root keys live long enough that they must change well before that",
        ),
        event=(
            "moderate",
            "RFC 9881 (ML-DSA) and RFC 9935 (ML-KEM) defined post-quantum algorithm identifiers for X.509",
        ),
        artifacts=(
            "moderate",
            "Test PKIs, interoperability repositories from IETF hackathons, CA software with PQC support",
        ),
        controls=(
            "moderate",
            "Composite or parallel hybrid chains during transition; shorter chains to limit size",
        ),
        standards=(
            "heavy",
            "RFC 9881, RFC 9935 and RFC 10073 (composite ML-DSA); further LAMPS documents in progress",
        ),
        research=(
            "heavy",
            "Certificate-size reduction, Merkle Tree Certificates, KEM-based authentication",
        ),
    ),
    topic(
        "TLS 1.3 and post-quantum TLS",
        nature="protocol",
        confidence="high",
        one_line="Bringing post-quantum key exchange and authentication into TLS 1.3: handshake design, deployment measurements and proposed alternatives such as KEMTLS.",
        applies_when=[
            "Post-quantum or hybrid key exchange and authentication in the TLS handshake",
            "Measurements of deployment, performance and breakage of post-quantum TLS on the Internet",
            "Alternative handshake designs such as KEMTLS",
        ],
        does_not_apply_when=[
            "The paper studies hybrid key-exchange constructions independent of TLS (Hybrid key exchange)",
            "The TLS study has no post-quantum element",
        ],
        user_signals=[
            "post-quantum TLS",
            "X25519MLKEM768",
            "KEMTLS",
            "PQ handshake",
            "TLS 1.3 Kyber",
            "post-quantum HTTPS",
        ],
        similar=["Post-quantum key exchange"],
        related=[
            "Hybrid key exchange",
            "Public-key infrastructure (PKI)",
            "Latency and throughput benchmarks",
            "Classical-PQC interoperability",
            "VPN and IPsec",
        ],
        threat=(
            "heavy",
            "TLS traffic is the main harvest-now-decrypt-later target; authentication is a later but larger migration",
        ),
        event=(
            "heavy",
            "Browsers and CDNs enabled hybrid post-quantum key exchange by default from 2023-2024; RFC 10024 standardized the groups in 2026",
        ),
        artifacts=(
            "heavy",
            "Support in OpenSSL, BoringSSL, rustls and other stacks; public deployment dashboards",
        ),
        controls=(
            "heavy",
            "Enable hybrid groups now; plan separately for post-quantum certificates",
        ),
        standards=(
            "heavy",
            "RFC 10024 (X25519MLKEM768 and NIST-curve hybrids) and RFC 9954 (hybrid design for TLS 1.3)",
        ),
        research=(
            "heavy",
            "Handshake size and latency, KEM-based authentication, middlebox ossification",
        ),
    ),
    topic(
        "Secure messaging",
        nature="protocol",
        confidence="high",
        one_line="Quantum-resistant end-to-end encryption for messaging: post-quantum initial key agreement, ratcheting and group messaging.",
        applies_when=[
            "Post-quantum upgrades of messaging protocols: PQXDH, PQ3, post-quantum ratchets",
            "Formal and computational analyses of those protocols",
            "Post-quantum group messaging, including work on Messaging Layer Security",
        ],
        does_not_apply_when=[
            "The messaging-security work has no post-quantum component",
            "The paper is about transport security between client and server (TLS 1.3 and post-quantum TLS)",
        ],
        user_signals=[
            "PQXDH",
            "post-quantum Signal",
            "iMessage PQ3",
            "post-quantum ratchet",
            "post-quantum MLS",
            "quantum-safe end-to-end encryption",
        ],
        related=[
            "Post-quantum key exchange",
            "Harvest-now-decrypt-later threats",
            "Hybrid key exchange",
            "Formal verification of PQC implementations",
        ],
        threat=(
            "heavy",
            "Stored ciphertexts of private conversations are a prime harvest-now-decrypt-later target",
        ),
        event=(
            "heavy",
            "Signal deployed PQXDH in 2023 and announced its post-quantum ratchet (SPQR) in October 2025; Apple deployed PQ3 in iMessage in 2024",
        ),
        artifacts=("moderate", "Open protocol specifications and libraries such as libsignal"),
        controls=(
            "heavy",
            "Hybrid initial key agreement plus ongoing post-quantum rekeying",
        ),
        standards=(
            "moderate",
            "RFC 9420 defines MLS; post-quantum ciphersuites for it are under development",
        ),
        research=(
            "heavy",
            "Bandwidth-efficient post-quantum ratchets, deniability, formal analysis of deployed designs",
        ),
    ),
    topic(
        "VPN and IPsec",
        nature="protocol",
        confidence="high",
        one_line="Quantum-resistant network tunnels: post-quantum and hybrid key exchange in IKEv2 and IPsec, WireGuard and other VPN protocols.",
        applies_when=[
            "Post-quantum key exchange in IKEv2, including multiple key exchanges and pre-shared-key mixing",
            "Post-quantum designs for WireGuard and similar VPN protocols",
            "Performance and fragmentation issues of large key shares in tunnel setup",
        ],
        does_not_apply_when=[
            "The VPN or IPsec work has no post-quantum component",
            "The paper is about remote login or user authentication (SSH and secure authentication)",
        ],
        user_signals=[
            "post-quantum VPN",
            "post-quantum IPsec",
            "IKEv2 post-quantum",
            "post-quantum WireGuard",
            "quantum-safe tunnel",
            "Rosenpass",
        ],
        similar=["SSH and secure authentication"],
        related=[
            "Post-quantum key exchange",
            "Hybrid key exchange",
            "TLS 1.3 and post-quantum TLS",
            "Classic McEliece",
        ],
        threat=(
            "heavy",
            "Site-to-site tunnels carry long-lived sensitive traffic that can be recorded today",
        ),
        event=(
            "moderate",
            "RFC 8784 (2020) and RFC 9370 (2023) gave IKEv2 a post-quantum path; commercial VPNs began shipping post-quantum tunnels soon after",
        ),
        artifacts=("moderate", "strongSwan and other IKE stacks with PQC; Rosenpass for WireGuard"),
        controls=(
            "heavy",
            "Pre-shared-key mixing as a stopgap; hybrid key exchange as the durable fix",
        ),
        standards=(
            "heavy",
            "RFC 8784, RFC 9242 and RFC 9370 for IKEv2; ML-KEM for IKEv2 is specified in follow-on documents",
        ),
        research=(
            "moderate",
            "Post-quantum WireGuard handshakes, fragmentation behaviour, formal analysis",
        ),
    ),
    topic(
        "SSH and secure authentication",
        nature="protocol",
        confidence="medium",
        one_line="Post-quantum key exchange and authentication in SSH and in deployed login and authentication protocols such as FIDO2 and password-authenticated key exchange.",
        applies_when=[
            "Post-quantum key exchange and host or user authentication in SSH",
            "Post-quantum versions of authentication protocols: FIDO2 and WebAuthn, PAKE, Kerberos-style systems",
            "Deployment experience with post-quantum authentication in existing protocols",
        ],
        does_not_apply_when=[
            "The paper designs new identity or credential systems (Quantum-safe identity and authentication systems)",
            "The paper is about network tunnels (VPN and IPsec)",
        ],
        user_signals=[
            "post-quantum SSH",
            "sntrup761",
            "mlkem768x25519",
            "post-quantum FIDO2",
            "post-quantum PAKE",
            "quantum-safe login",
        ],
        similar=["VPN and IPsec", "Quantum-safe identity and authentication systems"],
        related=[
            "Post-quantum key exchange",
            "Post-quantum digital signatures",
            "Hybrid key exchange",
        ],
        threat=(
            "moderate",
            "Recorded SSH sessions are exposed to later decryption; authentication keys are a future forgery target",
        ),
        event=(
            "heavy",
            "OpenSSH made a hybrid Streamlined NTRU Prime key exchange the default in 2022 and moved to an ML-KEM hybrid default in 2025",
        ),
        artifacts=("heavy", "OpenSSH, and experimental post-quantum FIDO2 security keys"),
        controls=(
            "heavy",
            "Keep the hybrid key exchange defaults; plan post-quantum host and user keys",
        ),
        standards=(
            "moderate",
            "IETF documents specify the SSH hybrid key-exchange methods; FIDO and PAKE work is at an earlier stage",
        ),
        research=(
            "moderate",
            "Post-quantum PAKE, KEM-based authentication, hybrid security-key signatures",
        ),
    ),
    topic(
        "Blockchain and distributed ledger security",
        nature="protocol",
        confidence="medium",
        one_line="The quantum exposure of existing blockchains - elliptic-curve signatures, exposed public keys, proof-of-work - and plans to migrate them.",
        applies_when=[
            "Analyses of quantum attacks on Bitcoin, Ethereum and other deployed ledgers",
            "Estimates of funds at risk and of the attack window for exposed public keys",
            "Migration proposals for existing chains, including governance and backward-compatibility questions",
        ],
        does_not_apply_when=[
            "The paper designs a new ledger or consensus protocol that is quantum-resistant from the start (Quantum-resistant blockchain protocols)",
            "The blockchain work has no quantum or post-quantum element",
        ],
        user_signals=[
            "quantum attack on Bitcoin",
            "is blockchain quantum safe",
            "ECDSA quantum vulnerability",
            "exposed public keys",
            "post-quantum migration for Ethereum",
            "quantum threat to cryptocurrency",
        ],
        similar=["Quantum-resistant blockchain protocols"],
        related=[
            "Shor's algorithm and its impact on RSA and ECC",
            "Post-quantum digital signatures",
            "Key and signature sizes",
            "Quantum risk assessment",
        ],
        threat=(
            "heavy",
            "Shor's algorithm forges elliptic-curve signatures; coins with revealed public keys are directly stealable",
        ),
        event=(
            "moderate",
            "Proposals for quantum-resistant address types and migration paths have been debated in major chain communities since 2024",
        ),
        artifacts=(
            "moderate",
            "On-chain exposure analyses and prototype post-quantum transaction formats",
        ),
        controls=(
            "moderate",
            "Avoid address reuse; introduce post-quantum signature options and a migration deadline",
        ),
        standards=(
            "light",
            "Governed by chain-specific improvement proposals rather than formal standards",
        ),
        research=(
            "heavy",
            "At-risk fund estimates, signature aggregation to offset size, migration game theory",
        ),
    ),
    topic(
        "IoT and embedded-device cryptography",
        nature="protocol",
        confidence="medium",
        one_line="Making post-quantum cryptography work on microcontrollers, smart cards and other constrained devices, and in the protocols those devices speak.",
        applies_when=[
            "Post-quantum schemes on constrained platforms: feasibility, protocol fit and energy cost",
            "Post-quantum secure boot, firmware update and device identity for embedded systems",
            "Constrained-network protocols such as DTLS, CoAP and LoRaWAN with post-quantum cryptography",
        ],
        does_not_apply_when=[
            "The paper is mainly about measuring RAM, stack or cycle requirements (Memory and computational requirements)",
            "The IoT security work has no post-quantum component",
        ],
        user_signals=[
            "post-quantum IoT",
            "PQC on microcontrollers",
            "Cortex-M4",
            "post-quantum smart card",
            "post-quantum secure boot",
            "constrained devices",
        ],
        similar=["Memory and computational requirements"],
        related=[
            "Software implementation of PQC algorithms",
            "Hardware acceleration and FPGA implementations",
            "Side-channel attacks",
            "Fault injection attacks",
            "Hash-based cryptography",
        ],
        threat=(
            "moderate",
            "Devices fielded for 10 to 20 years must outlive the quantum transition and are physically accessible to attackers",
        ),
        event=(
            "moderate",
            "Stateful hash-based signatures were approved early for firmware signing; CNSA 2.0 put software and firmware signing first in its schedule",
        ),
        artifacts=(
            "heavy",
            "pqm4 and similar benchmarking frameworks; vendor secure-element support",
        ),
        controls=(
            "moderate",
            "Post-quantum firmware signing now; crypto-agile update mechanisms for the rest",
        ),
        standards=(
            "moderate",
            "NIST SP 800-208 for firmware signing; sector guidance for automotive and industrial devices is emerging",
        ),
        research=(
            "heavy",
            "Low-memory implementations, protocol adaptations for small MTUs, protected embedded implementations",
        ),
    ),
]
