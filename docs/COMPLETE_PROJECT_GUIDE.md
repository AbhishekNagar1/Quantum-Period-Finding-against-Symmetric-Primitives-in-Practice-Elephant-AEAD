# Quantum Period Finding against Symmetric Primitives in Practice: The Complete A-to-Z Guide
### Target Primitive: Elephant Authenticated Encryption Scheme (Dumbo Variant)
**Academic Reference:** Xavier Bonnetain and Samuel Jaques, *"Quantum Period Finding against Symmetric Primitives in Practice"*, IACR Cryptology ePrint Archive Report 2020/1418 (TCHES 2022).

---

## Part 1: Absolute Zero ("ABCD") Foundations

### 1.1 Classical Bits, Binary, Hex, and XOR
* **Bit:** A switch that is either `0` (OFF) or `1` (ON).
* **Byte & Hex:** 8 bits = 1 byte. Groups of 4 bits are written in hexadecimal (`0–9, A–F`), e.g. `1011` = `0xB`.
* **XOR ($\oplus$):** Exclusive OR compares two bits: outputs `1` if different, `0` if equal (addition modulo 2).
  * Key self-cancellation property: $(X \oplus K) \oplus K = X$.

### 1.2 Symmetric Cryptography & AEAD
* **Encryption (Confidentiality):** Locks Plaintext $M$ using Key $K$ and Nonce $N$ to produce Ciphertext $C$.
* **Authentication Tag ($T$, Integrity):** Checksum over $C$ and unencrypted Associated Data $A$. Any 1-bit tamper causes verification to fail.
* **AEAD:** Performs encryption and authentication together (e.g., **Elephant**).
* **Even-Mansour Construction:** Uses a public scrambler $P$ and secret key $k$:
  $$E_k(x) = P(x \oplus k) \oplus k$$

### 1.3 Quantum Computing Basics
* **Qubit & Superposition:** Unlike a flat coin (`0` or `1`), a qubit is a spinning coin in a superposition $|\psi\rangle = \alpha|0\rangle + \beta|1\rangle$ until **measured**.
* **Quantum Parallelism:** $n$ qubits represent all $2^n$ states simultaneously: $\frac{1}{\sqrt{2^n}}\sum_{x \in \{0,1\}^n} |x\rangle$.
* **Quantum Interference:** Wrong outcomes cancel destructively ($+1$ and $-1$), while valid outcomes amplify constructively.
* **Core Gates:** Hadamard ($H$, creates superposition), Pauli-X ($X$, NOT), $CNOT$ ($|x\rangle|y\rangle \to |x\rangle|y \oplus x\rangle$), and $MCX$ (multi-controlled NOT).

---

## Part 2: The Research Paper (Bonnetain & Jaques, ePrint 2020/1418)

* **Online (Q2) vs. Offline (Q1) Simon:** Q2 assumes unrealistic quantum superposition queries to a live victim device. **Offline Simon (Q1)** gathers classical input/output pairs and runs Grover-meets-Simon offline using reversible circuits of $P$.
* **Key Finding:**
  * **PRINCE** (64-bit state, 128-bit key): Offline Simon $\approx 2^{64.8}$ ops (840 qubits) — **Vulnerable (beats Grover)**.
  * **Chaskey** (128-bit state, 128-bit key): Offline Simon $\approx 2^{65.2}$ ops (1,580 qubits) — **Vulnerable (beats Grover)**.
  * **Elephant-Dumbo** (160-bit state, 128-bit key): Offline Simon $> 2^{78.5}$ ops (1,620 qubits, $2^{53.3}$ classical queries) — **RESISTANT (more expensive than Grover brute force over 128-bit keys)**.

---

## Part 3: All 6 Core Algorithms with Pseudocode

### Algorithm 1: `Spongent-π[160]` Permutation (`elephant/spongent.py`)
```text
ALGORITHM Spongent_Pi_160(state[0..19]):
    lfsr <- 0x75
    FOR round = 1 TO 80 DO:
        state[0]  <- state[0]  XOR lfsr
        state[19] <- state[19] XOR BitReverse7(lfsr)
        FOR i = 0 TO 19 DO:
            state[i] <- (SBOX[(state[i] >> 4) & 0xF] << 4) | SBOX[state[i] & 0xF]
        FOR j = 0 TO 159 DO:
            dest <- 159 IF j == 159 ELSE (j * 40) mod 159
            Copy bit j -> bit dest in new_state
        state <- new_state
        new_bit <- ((lfsr >> 6) XOR (lfsr >> 5)) & 1
        lfsr <- ((lfsr << 1) | new_bit) & 0x7F
    RETURN state
```

### Algorithm 2: Elephant LFSR Mask Step ($\varphi$) & Inverse ($\varphi^{-1}$) (`elephant/lfsr.py`)
```text
ALGORITHM Derive_Root_Mask(Key_16_bytes):
    K_pad <- Key_16_bytes || 0x00000000
    RETURN Spongent_Pi_160(K_pad) XOR K_pad

ALGORITHM LFSR_Forward_Step(in[0..19]):
    feedback <- ROTL3(in[0]) XOR (in[3] << 7) XOR (in[13] >> 7) (mod 256)
    FOR i = 0 TO 18 DO: out[i] <- in[i + 1]
    out[19] <- feedback
    RETURN out

ALGORITHM LFSR_Inverse_Step(out[0..19]):
    FOR i = 0 TO 18 DO: in[i + 1] <- out[i]
    temp  <- out[19] XOR (in[3] << 7) XOR (in[13] >> 7) (mod 256)
    in[0] <- ROTR3(temp)
    RETURN in
```

### Algorithm 3: Elephant-Dumbo AEAD Encryption (`elephant/dumbo.py`)
```text
ALGORITHM Elephant_Dumbo_Encrypt(Key, Nonce, M, A):
    M_0 <- Derive_Root_Mask(Key)
    N_pad <- Nonce || 0x00^8
    tag_acc <- Spongent_Pi_160(N_pad XOR M_0) XOR M_0
    mask <- M_0 ; Ciphertext <- empty
    FOR each 20-byte block M_i of M DO:
        mask <- LFSR_Forward_Step(mask)
        Z_i <- Spongent_Pi_160(N_pad XOR mask) XOR mask XOR N_pad
        C_i <- M_i XOR Z_i[0 : len(M_i)]
        Append C_i to Ciphertext
        tag_acc <- tag_acc XOR (Spongent_Pi_160(Pad(C_i) XOR mask) XOR mask)
    FOR each 20-byte block A_j of A DO:
        ad_mask <- LFSR_Forward_Step(LFSR_Forward_Step(ad_mask))
        tag_acc <- tag_acc XOR (Spongent_Pi_160(Pad(A_j) XOR ad_mask) XOR ad_mask)
    RETURN Ciphertext || tag_acc[0..7]
```

### Algorithm 4: Simon's Quantum Algorithm (`quantum/simon.py`)
```text
ALGORITHM Simons_Quantum_Algorithm(Oracle U_f, n_bits):
    solver <- GF2Solver(n_bits)
    REPEAT UNTIL solver.rank >= n_bits - 1:
        Prepare |0>^n |0>^n -> H^n on |x> -> Oracle U_f -> H^n on |x> -> Measure |x>
        Reverse measured bitstring y (Qiskit little-endian -> big-endian)
        Add y (satisfying y . s == 0 mod 2) to solver
    RETURN solver.solve()
```

### Algorithm 5: GF(2) Gaussian Elimination (`quantum/gf2_solver.py`)
```text
ALGORITHM GF2_Add_And_Solve(equations_basis, y):
    FOR each pivot_row in equations_basis DO:
        p <- leading '1' index of pivot_row
        IF y[p] == 1: y <- y XOR pivot_row
    IF y != 0: insert y into equations_basis
    WHEN rank >= n - 1:
        Back-substitute to Reduced Row Echelon Form (RREF)
        Extract nullspace vector(s) from free columns
        IF verifier_fn given: return candidate passing verifier_fn
```

### Algorithm 6: Elephant Even-Mansour Attack & Subspace Disambiguation (`attack/`)
```text
ALGORITHM Elephant_Quantum_Attack(ReducedModel, step_index i):
    DEFINE f(x) = E_k(x) XOR P(x) = P(x XOR k) XOR k XOR P(x)
    U_f <- CustomFunctionOracle(n_bits, f)
    counts <- Run_Quantum_Circuit(H^n -> U_f -> H^n -> Measure)
    // Disambiguate chance S-box collisions using P(k) XOR k == E_k(0)
    recovered_mask <- GF2_Solve(counts, verifier=(P(cand) XOR cand == E_k(0)))
    recovered_root <- recovered_mask
    FOR step = 1 TO i DO:
        recovered_root <- LFSR_Inverse_Step(recovered_root)
    RETURN recovered_mask, recovered_root
```

---

## Part 4: Architecture, Code & Observed Results

* **Full Tests:** `30 passed` across `tests/test_elephant.py`, `tests/test_gf2.py`, `tests/test_simon.py`, `tests/test_attack.py`.
* **AerSimulator Reduced Elephant:**
  * 4-bit: 8 qubits, depth `70`, `5` samples $\to$ recovered active mask `0b1100` & root mask `0b1011`.
  * 8-bit: 16 qubits, depth `1,658`, `64` samples $\to$ recovered active mask `0b1011001` & root mask `0b10101100`.
* **Real IBM Quantum Platform Hardware (`SamplerV2`):**
  * `ibm_fez` Job `dc99opi47qes73bj83p0`: Depth `14` (4 `cz`), `1,000 / 1,024` (97.66%) valid signal $\to$ recovered `1100`.
  * `ibm_kingston` Job `dc99rbcaia7s73eph1l0`: Depth `14` (4 `cz`), `990 / 1,024` (96.68%) valid signal $\to$ recovered `1100`.

---

## Part 5: How to Run (VS Code, Google Colab, IBM Quantum)

### VS Code / Local Terminal
```bash
source venv/bin/activate
PYTHONPATH=. ./venv/bin/python experiments/run_experiment.py
PYTHONPATH=. ./venv/bin/pytest tests/ -v
```

### Google Colab + IBM Quantum Platform (`quantum.cloud.ibm.com`)
Run the 4 Colab cells in order (Cell 0 clones & installs with `"python-dateutil>=2.9.0.post0,<3"`, Cell 1 runs `run_experiment.py` + `pytest`, Cell 2 renders PNGs, Cell 3 connects `QiskitRuntimeService(channel="ibm_quantum_platform", token=...)` + `SamplerV2` on real IBM hardware).

---

## Part 6: Resources & Diagrams

* **Complete A-to-Z PDF Handbook:** [Quantum_Period_Finding_Elephant_Complete_Guide.pdf](file:///Users/abhishek/Downloads/M.Tech/QC%20Project/docs/Quantum_Period_Finding_Elephant_Complete_Guide.pdf)
* **Architecture Diagram:** [architecture_diagram.png](file:///Users/abhishek/Downloads/M.Tech/QC%20Project/results/plots/architecture_diagram.png)
* **4-Bit Simon Circuit:** [simon_canonical_circuit.png](file:///Users/abhishek/Downloads/M.Tech/QC%20Project/results/circuits/simon_canonical_circuit.png)
* **IBM QPU Measurement Plot:** [ibm_qpu_measurement.png](file:///Users/abhishek/Downloads/M.Tech/QC%20Project/results/histograms/ibm_qpu_measurement.png)
* **Complexity Comparison Plot:** [cost_comparison.png](file:///Users/abhishek/Downloads/M.Tech/QC%20Project/results/plots/cost_comparison.png)
