"""Category 8 - Implementation and Performance."""

from ._schema import topic

ENTRIES = [
    topic(
        "Software implementation of PQC algorithms",
        nature="engineering",
        confidence="high",
        one_line="Writing fast, correct post-quantum code for general-purpose processors: reference and optimised implementations using vector instructions and assembly.",
        applies_when=[
            "Optimised software implementations for x86 (AVX2, AVX-512), Arm (NEON, Cortex-M) and RISC-V",
            "Implementation techniques: vectorised NTTs, batched hashing, lazy reduction, code generation",
            "Correctness and maintainability of implementations, including test vectors and conformance",
        ],
        does_not_apply_when=[
            "The implementation is a hardware design (Hardware acceleration and FPGA implementations)",
            "The paper is about plugging existing implementations into a library or product (Cryptographic library integration)",
        ],
        user_signals=[
            "optimized implementation",
            "AVX2 Kyber",
            "NEON",
            "Cortex-M4 implementation",
            "assembly NTT",
            "reference implementation",
        ],
        similar=[
            "Hardware acceleration and FPGA implementations",
            "Cryptographic library integration",
            "Constant-time implementations",
        ],
        related=[
            "Number theory and modular arithmetic",
            "Finite fields and polynomial rings",
            "Latency and throughput benchmarks",
            "IoT and embedded-device cryptography",
        ],
        threat=(
            "moderate",
            "Implementation bugs and leaks, not mathematical breaks, are the most likely failure in the field",
        ),
        event=(
            "moderate",
            "Implementation-level timing leaks (KyberSlash, Clangover) were found in widely copied reference code",
        ),
        artifacts=(
            "heavy",
            "PQClean, pqm4, mlkem-native, libcrux and the vendor-optimised code in TLS libraries",
        ),
        controls=(
            "heavy",
            "Known-answer tests, ACVP validation, constant-time checks, memory-safe languages or verified code",
        ),
        standards=(
            "moderate",
            "FIPS 140-3 module validation and ACVP testing apply to implementations of FIPS 203, 204 and 205",
        ),
        research=(
            "heavy",
            "Vectorisation for new instruction sets, hash acceleration, verified optimised code",
        ),
    ),
    topic(
        "Hardware acceleration and FPGA implementations",
        nature="engineering",
        confidence="high",
        one_line="Post-quantum cryptography in hardware: FPGA and ASIC designs, instruction-set extensions and co-processors, and their area, speed and energy trade-offs.",
        applies_when=[
            "FPGA and ASIC implementations of post-quantum schemes or their kernels such as the NTT and Keccak",
            "Hardware/software co-design and instruction-set extensions for post-quantum workloads",
            "Area, throughput, power and energy results for hardware designs",
        ],
        does_not_apply_when=[
            "The implementation runs purely in software (Software implementation of PQC algorithms)",
            "The hardware in question is a quantum computer",
        ],
        user_signals=[
            "FPGA implementation",
            "ASIC",
            "hardware accelerator",
            "NTT hardware",
            "RISC-V accelerator",
            "post-quantum coprocessor",
        ],
        similar=["Software implementation of PQC algorithms"],
        related=[
            "IoT and embedded-device cryptography",
            "Side-channel attacks",
            "Memory and computational requirements",
            "Latency and throughput benchmarks",
        ],
        threat=(
            "moderate",
            "Hardware is the usual target of power, electromagnetic and fault attacks, so protection is part of the design",
        ),
        event=(
            "light",
            "Hardware roots of trust and secure elements began shipping ML-KEM and ML-DSA support after the 2024 standards",
        ),
        artifacts=(
            "moderate",
            "Open hardware cores and published designs; vendor IP blocks",
        ),
        controls=(
            "moderate",
            "Masked hardware designs, fault detection, configurable cores for agility",
        ),
        standards=(
            "light",
            "FIPS 140-3 and Common Criteria evaluation; no PQC-specific hardware standard",
        ),
        research=(
            "heavy",
            "Unified accelerators for several schemes, low-area designs, masked hardware",
        ),
    ),
    topic(
        "Memory and computational requirements",
        nature="engineering",
        confidence="medium",
        one_line="What post-quantum schemes demand of a platform - RAM, stack, code size and cycles - and techniques for fitting them into tight budgets.",
        applies_when=[
            "Measurements and reductions of RAM, stack and flash footprint for post-quantum schemes",
            "Time-memory trade-offs such as streaming keys or signatures and on-the-fly matrix generation",
            "Feasibility assessments of schemes against a platform's resource limits",
        ],
        does_not_apply_when=[
            "The paper is about end-to-end speed in a protocol or network setting (Latency and throughput benchmarks)",
            "The paper is about the size of keys and signatures on the wire (Key and signature sizes)",
        ],
        user_signals=[
            "memory footprint",
            "stack usage",
            "RAM requirement",
            "low-memory Dilithium",
            "code size",
            "fits on a microcontroller",
        ],
        similar=["IoT and embedded-device cryptography", "Latency and throughput benchmarks"],
        related=[
            "Key and signature sizes",
            "Software implementation of PQC algorithms",
            "Hardware acceleration and FPGA implementations",
        ],
        threat=(
            "light",
            "Resource pressure tempts implementers to drop countermeasures or pick weaker parameters",
        ),
        event=(
            "light",
            "Streaming and low-stack implementations showed that even large-key schemes can run on small microcontrollers",
        ),
        artifacts=("heavy", "pqm4 reports stack and code size alongside cycle counts"),
        controls=(
            "moderate",
            "Memory-optimised variants, external or streamed key storage, parameter choice",
        ),
        standards=(
            "light",
            "Standards fix sizes that bound the minimum footprint but say nothing about working memory",
        ),
        research=(
            "moderate",
            "Sub-kilobyte-stack implementations, time-memory trade-offs, energy measurements",
        ),
    ),
    topic(
        "Key and signature sizes",
        nature="engineering",
        confidence="high",
        one_line="The larger public keys, ciphertexts and signatures of post-quantum schemes, and what those bytes do to certificates, handshakes and storage.",
        applies_when=[
            "Comparisons of key, ciphertext and signature sizes across schemes and parameter sets",
            "Impact of larger objects on protocols: packet fragmentation, initial congestion windows, certificate chains",
            "Techniques for reducing or avoiding size overhead",
        ],
        does_not_apply_when=[
            "The paper measures time rather than bytes (Latency and throughput benchmarks)",
            "The paper is about working memory during computation (Memory and computational requirements)",
        ],
        user_signals=[
            "signature size",
            "public key size",
            "ciphertext size",
            "certificate chain too big",
            "how big are Kyber keys",
            "compact signatures",
        ],
        similar=["Latency and throughput benchmarks"],
        related=[
            "Memory and computational requirements",
            "Public-key infrastructure (PKI)",
            "SLH-DSA (FIPS 205)",
            "Classic McEliece",
            "Quantum security levels and security estimations",
        ],
        threat=(
            "light",
            "Size-driven workarounds such as dropping chain validation or caching aggressively can weaken security",
        ),
        event=(
            "moderate",
            "Large post-quantum ClientHello messages broke some middleboxes during the first browser rollouts",
        ),
        artifacts=("moderate", "Size tables in specifications and public comparison sites"),
        controls=(
            "moderate",
            "Choose schemes by size profile; certificate compression, intermediate suppression, Merkle Tree Certificates",
        ),
        standards=(
            "heavy",
            "FIPS 203 to 205 fix sizes exactly, for example 1184-byte keys and 1088-byte ciphertexts for ML-KEM-768 and 3309-byte ML-DSA-65 signatures",
        ),
        research=(
            "heavy",
            "Smaller signatures were the stated goal of NIST's additional-signatures call; protocol-level mitigations",
        ),
    ),
    topic(
        "Latency and throughput benchmarks",
        nature="engineering",
        confidence="medium",
        one_line="Measured speed of post-quantum cryptography, from single operations to full handshakes and servers under load, and the methodology behind fair comparison.",
        applies_when=[
            "Benchmarks of key generation, encapsulation, signing and verification across schemes and platforms",
            "End-to-end measurements: handshake latency, connection rates and tail latency with post-quantum algorithms",
            "Benchmarking methodology and reproducibility",
        ],
        does_not_apply_when=[
            "The paper is about bytes on the wire rather than time (Key and signature sizes)",
            "The paper is about RAM and footprint rather than speed (Memory and computational requirements)",
        ],
        user_signals=[
            "performance benchmark",
            "handshake latency",
            "throughput",
            "how fast is ML-KEM",
            "cycles per operation",
            "performance comparison",
        ],
        similar=["Memory and computational requirements", "Key and signature sizes"],
        related=[
            "TLS 1.3 and post-quantum TLS",
            "Software implementation of PQC algorithms",
            "Hardware acceleration and FPGA implementations",
        ],
        threat=(
            "light",
            "Performance fears delay adoption; denial-of-service cost asymmetries deserve measurement",
        ),
        event=(
            "moderate",
            "Large-scale browser and CDN experiments from 2019 onward showed lattice KEMs add little handshake latency",
        ),
        artifacts=(
            "heavy",
            "SUPERCOP, pqm4, Open Quantum Safe profiling and published measurement datasets",
        ),
        controls=(
            "light",
            "Capacity planning and algorithm selection informed by representative benchmarks",
        ),
        standards=(
            "light",
            "No normative benchmarks; NIST's process weighed performance as a criterion",
        ),
        research=(
            "heavy",
            "Realistic network conditions, signature-heavy handshakes, energy per operation",
        ),
    ),
    topic(
        "Constant-time implementations",
        nature="engineering",
        confidence="high",
        one_line="Writing and verifying code whose timing and memory access pattern do not depend on secrets, for schemes full of sampling, rejection and decoding.",
        applies_when=[
            "Constant-time techniques for sampling, comparison, decoding and arithmetic in post-quantum schemes",
            "Tools and methods that detect or prove the absence of secret-dependent timing",
            "Compiler and microarchitecture behaviour that undermines constant-time source code",
        ],
        does_not_apply_when=[
            "The paper mounts a timing attack rather than preventing one (Timing and power analysis)",
            "The paper is about general software optimisation (Software implementation of PQC algorithms)",
        ],
        user_signals=[
            "constant-time",
            "secret-dependent branch",
            "dudect",
            "ct-verif",
            "timing leak detection",
            "constant-time sampling",
        ],
        similar=["Timing and power analysis", "Software implementation of PQC algorithms"],
        related=[
            "Formal verification of PQC implementations",
            "Side-channel attacks",
            "FN-DSA (FALCON)",
            "Secure random number generation",
        ],
        threat=(
            "heavy",
            "Timing leaks are remotely exploitable and have appeared repeatedly in post-quantum code",
        ),
        event=(
            "moderate",
            "Clangover (2024) showed a compiler turning constant-time source into leaking machine code",
        ),
        artifacts=(
            "moderate",
            "dudect, valgrind-based taint checks, ct-verif, and constant-time CI in major projects",
        ),
        controls=(
            "heavy",
            "Branch-free coding idioms, binary-level verification, constant-time continuous integration",
        ),
        standards=(
            "light",
            "The FIPS specifications are written to allow constant-time implementation but do not mandate it",
        ),
        research=(
            "heavy",
            "Compiler support for constant-time guarantees, verification at the binary level",
        ),
    ),
    topic(
        "Secure random number generation",
        nature="engineering",
        confidence="medium",
        one_line="The randomness post-quantum schemes consume: seeds, hedged signing nonces and sampled noise, and the damage when that randomness is weak, reused or leaked.",
        applies_when=[
            "Randomness requirements of post-quantum schemes and the consequences of bad or repeated randomness",
            "Implementation of seed expansion and noise samplers, including Gaussian samplers",
            "Deterministic, hedged and randomised signing compared from an implementation standpoint",
        ],
        does_not_apply_when=[
            "The paper analyses distributions mathematically rather than their generation (Probability theory and statistics)",
            "The paper is about quantum random number generator hardware with no link to post-quantum algorithms",
        ],
        user_signals=[
            "random number generation",
            "DRBG",
            "hedged signing",
            "Gaussian sampler implementation",
            "seed expansion",
            "bad randomness",
        ],
        similar=["Probability theory and statistics"],
        related=[
            "Constant-time implementations",
            "Fault injection attacks",
            "ML-DSA (FIPS 204)",
            "FN-DSA (FALCON)",
        ],
        threat=(
            "moderate",
            "Predictable or reused randomness exposes keys; samplers are side-channel targets",
        ),
        event=(
            "light",
            "The move from deterministic to hedged signing in the final standards responded to fault and randomness-failure concerns",
        ),
        artifacts=("moderate", "DRBG implementations and sampler code in every library"),
        controls=(
            "heavy",
            "Approved DRBGs with good entropy sources, hedged signing, constant-time samplers",
        ),
        standards=(
            "heavy",
            "NIST SP 800-90A, B and C for random bit generation; FIPS 203 and 204 specify how seeds are expanded",
        ),
        research=(
            "moderate",
            "Sampler precision and leakage, randomness-misuse resistance",
        ),
    ),
    topic(
        "Cryptographic library integration",
        nature="engineering",
        confidence="medium",
        one_line="Getting post-quantum algorithms into the libraries, providers and APIs that applications actually call, and keeping them maintainable there.",
        applies_when=[
            "Integration of post-quantum algorithms into OpenSSL, BoringSSL, wolfSSL, Bouncy Castle and language ecosystems",
            "API and abstraction design for KEMs and new signature types",
            "The Open Quantum Safe project and similar integration efforts",
        ],
        does_not_apply_when=[
            "The paper is about implementing the algorithm itself (Software implementation of PQC algorithms)",
            "The paper is about peers failing to interoperate on the wire (Classical-PQC interoperability)",
        ],
        user_signals=[
            "liboqs",
            "Open Quantum Safe",
            "OpenSSL provider",
            "oqs-provider",
            "does OpenSSL support ML-KEM",
            "library support for PQC",
        ],
        similar=["Software implementation of PQC algorithms"],
        related=[
            "Classical-PQC interoperability",
            "Cryptographic agility",
            "TLS 1.3 and post-quantum TLS",
            "Cryptographic inventory and dependency mapping",
        ],
        threat=(
            "light",
            "Integration errors such as wrong encodings, missing checks and unsafe defaults are a practical risk",
        ),
        event=(
            "heavy",
            "OpenSSL 3.5 (2025) added native ML-KEM, ML-DSA and SLH-DSA; the Post-Quantum Cryptography Alliance formed in 2024 to steward open implementations",
        ),
        artifacts=(
            "heavy",
            "liboqs and oqs-provider, native support in OpenSSL, BoringSSL, AWS-LC, wolfSSL and Bouncy Castle",
        ),
        controls=(
            "moderate",
            "Prefer maintained, validated libraries over bespoke code; track upstream security fixes",
        ),
        standards=(
            "moderate",
            "FIPS 140-3 validation of modules that include the new algorithms; IETF encodings for keys and signatures",
        ),
        research=(
            "moderate",
            "API design for KEMs, integration case studies, supply-chain assurance",
        ),
    ),
]
