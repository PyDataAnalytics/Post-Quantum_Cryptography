"""Category 9 - PQC Migration and Crypto-Agility."""

from ._schema import topic

ENTRIES = [
    topic(
        "Cryptographic inventory and dependency mapping",
        nature="governance",
        confidence="high",
        one_line="Finding out where and how an organisation uses cryptography - in code, binaries, protocols, certificates and suppliers - as the first step of migration.",
        applies_when=[
            "Methods and tools for discovering cryptographic assets and algorithms in use",
            "Cryptographic bills of materials and other formats for recording the inventory",
            "Mapping dependencies on vendors, libraries and protocols that constrain migration",
        ],
        does_not_apply_when=[
            "The paper scores or prioritises the risk once assets are known (Quantum risk assessment)",
            "The paper is about asset inventory with no cryptographic focus",
        ],
        user_signals=[
            "cryptographic inventory",
            "CBOM",
            "cryptographic bill of materials",
            "crypto discovery",
            "where do we use RSA",
            "cryptography dependency map",
        ],
        similar=["Quantum risk assessment"],
        related=[
            "Migration strategies for enterprise systems",
            "Cryptographic agility",
            "Cryptographic library integration",
            "Key management and certificate lifecycle",
        ],
        threat=(
            "moderate",
            "Unknown cryptography cannot be migrated; hard-coded and embedded uses are the usual blind spots",
        ),
        event=(
            "moderate",
            "US federal agencies were directed to inventory quantum-vulnerable cryptography from 2022; CycloneDX added a cryptographic bill of materials in 2024",
        ),
        artifacts=(
            "moderate",
            "Scanners for source, binaries and network traffic; CBOM tooling",
        ),
        controls=(
            "heavy",
            "A maintained inventory is the precondition for every other migration control",
        ),
        standards=(
            "moderate",
            "OMB M-23-02 inventory requirements; NIST SP 1800-38 on discovery; the CycloneDX CBOM format",
        ),
        research=(
            "moderate",
            "Automated detection of cryptography in binaries and at scale across code bases",
        ),
    ),
    topic(
        "Quantum risk assessment",
        nature="governance",
        confidence="medium",
        one_line="Judging how exposed a particular organisation, system or dataset is to quantum attack, and which parts to fix first.",
        applies_when=[
            "Frameworks and methodologies for assessing quantum risk to systems and data",
            "Prioritisation of assets by data lifetime, exposure and migration effort",
            "Sector-specific quantum risk analyses for finance, healthcare, government and infrastructure",
        ],
        does_not_apply_when=[
            "The paper forecasts when quantum computers arrive in general (Quantum computing threat models and timelines)",
            "The paper estimates the cryptographic strength of parameter sets (Quantum security levels and security estimations)",
        ],
        user_signals=[
            "quantum risk assessment",
            "quantum readiness",
            "how exposed are we",
            "Mosca inequality",
            "prioritise systems for migration",
            "quantum risk framework",
        ],
        similar=[
            "Quantum computing threat models and timelines",
            "Cryptographic inventory and dependency mapping",
            "Harvest-now-decrypt-later threats",
        ],
        related=[
            "Migration strategies for enterprise systems",
            "Long-term data confidentiality",
            "Regulatory compliance and standards",
            "Blockchain and distributed ledger security",
        ],
        threat=(
            "heavy",
            "Risk depends on how long data must stay secret and how long migration takes, not only on when the machine arrives",
        ),
        event=(
            "moderate",
            "Financial-sector bodies and national cyber agencies issued quantum risk guidance from 2023 onward",
        ),
        artifacts=("light", "Assessment templates, maturity models and readiness questionnaires"),
        controls=(
            "heavy",
            "Risk-ranked migration backlog; early protection of long-lived confidential data",
        ),
        standards=(
            "moderate",
            "Guidance from NIST, CISA and NSA, ENISA, and sector regulators rather than a single standard",
        ),
        research=(
            "moderate",
            "Quantitative risk models, economic analysis of migration timing",
        ),
    ),
    topic(
        "Harvest-now-decrypt-later threats",
        nature="governance",
        confidence="high",
        one_line="Adversaries recording encrypted traffic today in order to decrypt it once a quantum computer exists, which makes the quantum threat to confidentiality a present one.",
        applies_when=[
            "Analyses of the harvest-now-decrypt-later (store-now-decrypt-later) threat model and its plausibility",
            "Which data and protocols are exposed, and for how long",
            "Arguments about urgency and ordering of migration that follow from recorded traffic",
        ],
        does_not_apply_when=[
            "The paper is about protecting archives over decades by any means (Long-term data confidentiality)",
            "The paper is a general organisational risk methodology (Quantum risk assessment)",
        ],
        user_signals=[
            "harvest now decrypt later",
            "store now decrypt later",
            "HNDL",
            "SNDL",
            "record now decrypt later",
            "retrospective decryption",
        ],
        similar=["Quantum risk assessment", "Long-term data confidentiality"],
        related=[
            "Post-quantum key exchange",
            "Quantum computing threat models and timelines",
            "Secure messaging",
            "TLS 1.3 and post-quantum TLS",
        ],
        threat=(
            "heavy",
            "Any key exchange recorded today falls retroactively; forward secrecy does not help against a quantum attacker",
        ),
        event=(
            "moderate",
            "Cited as the reason for early post-quantum key exchange in TLS, Signal and iMessage",
        ),
        artifacts=("empty", "A threat model rather than a tool"),
        controls=(
            "heavy",
            "Deploy post-quantum or hybrid key establishment now, prioritising long-lived secrets",
        ),
        standards=(
            "moderate",
            "Named as a driver in NIST IR 8547 and in national migration guidance",
        ),
        research=(
            "moderate",
            "Economic modelling of the threat, measurement of exposed traffic",
        ),
    ),
    topic(
        "Cryptographic agility",
        nature="governance",
        confidence="high",
        one_line="Designing systems so cryptographic algorithms can be replaced quickly and safely, without rebuilding the system around them.",
        applies_when=[
            "Definitions, frameworks and maturity models for cryptographic agility",
            "Architectural patterns: abstraction layers, algorithm identifiers, negotiation, configuration-driven cryptography",
            "Costs and risks of agility, including complexity and downgrade exposure",
        ],
        does_not_apply_when=[
            "The paper is a plan for one specific migration (Migration strategies for enterprise systems)",
            "The paper is about protocol-level negotiation attacks (Downgrade attack prevention)",
        ],
        user_signals=[
            "crypto-agility",
            "cryptographic agility",
            "algorithm agility",
            "swap algorithms without redesign",
            "agile cryptography",
            "crypto abstraction layer",
        ],
        similar=["Migration strategies for enterprise systems"],
        related=[
            "Downgrade attack prevention",
            "Cryptographic inventory and dependency mapping",
            "Cryptographic library integration",
            "Classical-PQC interoperability",
            "Migration from RSA and ECC",
        ],
        threat=(
            "moderate",
            "Without agility, the next algorithm break means another decade-long migration",
        ),
        event=(
            "moderate",
            "The breaks of SIKE and Rainbow during standardization showed that new algorithms may need replacing quickly",
        ),
        artifacts=(
            "moderate",
            "Agility frameworks, policy-driven crypto libraries and provider architectures",
        ),
        controls=(
            "heavy",
            "Agility is the control: centralised cryptographic policy and replaceable algorithm modules",
        ),
        standards=(
            "moderate",
            "RFC 7696 (BCP 201) on algorithm agility; NIST CSWP 39 on achieving crypto agility",
        ),
        research=(
            "moderate",
            "Measuring agility, agility in constrained and long-lived systems",
        ),
    ),
    topic(
        "Migration strategies for enterprise systems",
        nature="governance",
        confidence="medium",
        one_line="How an organisation plans and runs its transition to post-quantum cryptography: roadmaps, sequencing, governance, vendors and cost.",
        applies_when=[
            "Enterprise and government migration roadmaps, phases and governance models",
            "Case studies and lessons from organisations that have begun migrating",
            "Cost, staffing and vendor-management aspects of the transition",
        ],
        does_not_apply_when=[
            "The paper is about swapping algorithms inside a protocol or product (Migration from RSA and ECC)",
            "The paper is about the general capability to change algorithms (Cryptographic agility)",
        ],
        user_signals=[
            "PQC migration roadmap",
            "migration strategy",
            "enterprise post-quantum transition",
            "where do we start with PQC",
            "migration plan",
            "post-quantum readiness programme",
        ],
        similar=["Migration from RSA and ECC", "Cryptographic agility"],
        related=[
            "Cryptographic inventory and dependency mapping",
            "Quantum risk assessment",
            "Regulatory compliance and standards",
            "Key management and certificate lifecycle",
        ],
        threat=(
            "moderate",
            "Past cryptographic transitions took 10 to 20 years, so late starters will miss the deadlines",
        ),
        event=(
            "heavy",
            "National roadmaps set milestones around 2030 and 2035 in the US, EU and UK",
        ),
        artifacts=(
            "moderate",
            "Migration playbooks from NIST's NCCoE, national agencies and industry consortia",
        ),
        controls=(
            "heavy",
            "Inventory, prioritise, pilot, then roll out, with executive ownership and supplier commitments",
        ),
        standards=(
            "heavy",
            "NIST IR 8547 and SP 1800-38; ETSI TR 103 619; EU and UK national transition roadmaps",
        ),
        research=(
            "moderate",
            "Empirical studies of organisational readiness, migration cost models",
        ),
    ),
    topic(
        "Key management and certificate lifecycle",
        nature="governance",
        confidence="medium",
        one_line="Operating keys and certificates through the transition: generation, storage in HSMs, rotation, state handling and retirement for post-quantum algorithms.",
        applies_when=[
            "Key-management systems and HSM support for post-quantum keys",
            "Certificate issuance, renewal and revocation operations during migration",
            "State management for stateful hash-based signature keys",
        ],
        does_not_apply_when=[
            "The paper is about certificate formats and trust architecture (Public-key infrastructure (PKI))",
            "The key-management work has no post-quantum element",
        ],
        user_signals=[
            "post-quantum key management",
            "HSM support for ML-DSA",
            "certificate rotation",
            "certificate lifecycle",
            "stateful signature state management",
            "KMS post-quantum",
        ],
        similar=["Public-key infrastructure (PKI)"],
        related=[
            "Hash-based cryptography",
            "Cryptographic inventory and dependency mapping",
            "Migration strategies for enterprise systems",
            "Cryptographic agility",
        ],
        threat=(
            "moderate",
            "Long-lived keys and reused one-time-signature state are the specific hazards",
        ),
        event=(
            "light",
            "HSM vendors added the new FIPS algorithms after 2024; validation queues set the practical pace",
        ),
        artifacts=(
            "moderate",
            "HSM firmware, key-management services and certificate-automation tooling",
        ),
        controls=(
            "heavy",
            "Automated certificate management, hardware-enforced state for stateful schemes, shorter lifetimes",
        ),
        standards=(
            "moderate",
            "NIST SP 800-57 on key management and SP 800-208 on stateful signatures; FIPS 140-3 for modules",
        ),
        research=(
            "light",
            "Operational studies are scarce; state-management and key-backup problems are the main threads",
        ),
    ),
    topic(
        "Regulatory compliance and standards",
        nature="governance",
        confidence="medium",
        one_line="What governments, regulators and standards bodies require or recommend for the post-quantum transition, and by when.",
        applies_when=[
            "Analyses of mandates and timelines such as NIST IR 8547 and CNSA 2.0",
            "Comparisons of national and regional positions on algorithms, hybrids and deadlines",
            "The work of standards bodies (IETF, ETSI, ISO/IEC) as it constrains what organisations must do",
        ],
        does_not_apply_when=[
            "The paper is about how NIST ran its algorithm competition (NIST PQC standardization process)",
            "The compliance topic has no quantum-safe cryptography element",
        ],
        user_signals=[
            "CNSA 2.0",
            "NIST IR 8547",
            "PQC compliance deadline",
            "post-quantum regulation",
            "ETSI quantum-safe",
            "2030 deprecation",
        ],
        similar=["NIST PQC standardization process"],
        related=[
            "Migration strategies for enterprise systems",
            "Quantum computing threat models and timelines",
            "Classical and post-quantum cryptographic combinations",
            "Quantum risk assessment",
        ],
        threat=(
            "light",
            "Regulation answers the threat; divergent national requirements create their own compliance risk",
        ),
        event=(
            "heavy",
            "CNSA 2.0 (2022), FIPS 203 to 205 (2024) and the final NIST IR 8547 (October 2026) set the US schedule; the EU published a coordinated roadmap in 2025",
        ),
        artifacts=("light", "Compliance checklists and mappings between frameworks"),
        controls=(
            "heavy",
            "Align procurement and architecture with the applicable deadlines and approved algorithm lists",
        ),
        standards=(
            "heavy",
            "NIST IR 8547, CNSA 2.0, BSI TR-02102, ANSSI and NCSC guidance, ETSI quantum-safe specifications",
        ),
        research=(
            "moderate",
            "Comparative policy analysis, the economics and enforceability of mandates",
        ),
    ),
    topic(
        "Long-term data confidentiality",
        nature="governance",
        confidence="medium",
        one_line="Keeping information secret for decades - health, legal, state and archival data - across algorithm breaks and the arrival of quantum computers.",
        applies_when=[
            "Protection of data whose confidentiality must outlast any one algorithm's expected lifetime",
            "Long-term secure storage and archiving designs, including re-encryption and secret sharing",
            "Requirements analysis by data lifetime",
        ],
        does_not_apply_when=[
            "The paper is about the interception-and-store attack on communications (Harvest-now-decrypt-later threats)",
            "The archiving work has no cryptographic or quantum-threat element",
        ],
        user_signals=[
            "long-term confidentiality",
            "data that must stay secret for decades",
            "long-term secure storage",
            "archive encryption quantum",
            "data shelf life",
            "everlasting security",
        ],
        similar=["Harvest-now-decrypt-later threats"],
        related=[
            "Quantum risk assessment",
            "Symmetric cryptography",
            "Key management and certificate lifecycle",
            "Post-quantum key exchange",
        ],
        threat=(
            "heavy",
            "Data encrypted under quantum-vulnerable key exchange and already copied cannot be re-protected",
        ),
        event=(
            "light",
            "Decades-long secrecy requirements for health and government records drive the earliest migration deadlines",
        ),
        artifacts=(
            "light",
            "Research prototypes of long-term archives using secret sharing and renewable protection",
        ),
        controls=(
            "moderate",
            "Post-quantum or hybrid key establishment, strong symmetric encryption at rest, periodic re-protection",
        ),
        standards=(
            "light",
            "Evidence-record standards such as RFC 4998 cover long-term integrity; confidentiality has no equivalent",
        ),
        research=(
            "moderate",
            "Information-theoretic and proactive approaches, cost of periodic re-encryption",
        ),
    ),
]
