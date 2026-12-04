"""
Generates a comprehensive, standalone A-to-Z PDF study, code, algorithm,
research-paper, and execution handbook:
    docs/Quantum_Period_Finding_Elephant_Complete_Guide.pdf

Designed for readers starting from zero background ("ABCD" level) all the way
through full pseudocode, Bonnetain & Jaques (2020/1418) research analysis,
codebase walkthrough, Qiskit Aer & real IBM QPU results, and step-by-step
VS Code / Google Colab / IBM Quantum Platform execution instructions.
"""

import os
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    Image,
    Preformatted,
    PageBreak,
    HRFlowable,
)
from reportlab.pdfgen import canvas


class NumberedCanvas(canvas.Canvas):
    """Adds running headers and footers with dynamic page counts."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_header_footer(num_pages)
            super().showPage()
        super().save()

    def draw_header_footer(self, page_count):
        self.saveState()
        self.setFont("Helvetica", 8)
        self.setFillColor(colors.HexColor("#555555"))

        if self._pageNumber > 1:
            self.drawString(50, 758, "Quantum Period Finding against Symmetric Primitives in Practice (Elephant AEAD)")
            self.setStrokeColor(colors.HexColor("#CCCCCC"))
            self.setLineWidth(0.5)
            self.line(50, 753, 562, 753)

        self.drawRightString(562, 32, f"Page {self._pageNumber} of {page_count}")
        self.drawString(50, 32, "Complete A-to-Z Research, Pseudocode, Code & Execution Handbook | ePrint 2020/1418")
        self.setStrokeColor(colors.HexColor("#CCCCCC"))
        self.setLineWidth(0.5)
        self.line(50, 42, 562, 42)
        self.restoreState()


def build_pdf(filename: str):
    doc = SimpleDocTemplate(
        filename,
        pagesize=letter,
        leftMargin=50,
        rightMargin=50,
        topMargin=52,
        bottomMargin=50,
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "DocTitle",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=19,
        leading=23,
        textColor=colors.HexColor("#1A2B4C"),
        spaceAfter=6,
    )

    subtitle_style = ParagraphStyle(
        "DocSubtitle",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=10.5,
        leading=14.5,
        textColor=colors.HexColor("#334466"),
        spaceAfter=10,
    )

    h1_style = ParagraphStyle(
        "H1_Custom",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=13,
        leading=17,
        textColor=colors.HexColor("#1A2B4C"),
        spaceBefore=14,
        spaceAfter=6,
    )

    h2_style = ParagraphStyle(
        "H2_Custom",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=10.5,
        leading=14,
        textColor=colors.HexColor("#2B5B84"),
        spaceBefore=9,
        spaceAfter=4,
    )

    body_style = ParagraphStyle(
        "Body_Custom",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=9.2,
        leading=13,
        textColor=colors.HexColor("#222222"),
        spaceAfter=5,
    )

    bullet_style = ParagraphStyle(
        "Bullet_Custom",
        parent=body_style,
        leftIndent=14,
        bulletIndent=4,
        spaceAfter=3.5,
    )

    pseudo_style = ParagraphStyle(
        "Pseudo_Custom",
        parent=styles["Normal"],
        fontName="Courier",
        fontSize=7.8,
        leading=10.2,
        textColor=colors.HexColor("#111827"),
        backColor=colors.HexColor("#F4F6F8"),
        borderColor=colors.HexColor("#CBD5E1"),
        borderWidth=0.6,
        borderPadding=6,
        spaceBefore=4,
        spaceAfter=7,
    )

    callout_style = ParagraphStyle(
        "Callout_Custom",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=8.8,
        leading=12.5,
        textColor=colors.HexColor("#0C5460"),
        backColor=colors.HexColor("#E6F4F8"),
        borderColor=colors.HexColor("#B6DFE8"),
        borderWidth=0.6,
        borderPadding=7,
        spaceBefore=5,
        spaceAfter=8,
    )

    warn_style = ParagraphStyle(
        "Warn_Custom",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=8.8,
        leading=12.5,
        textColor=colors.HexColor("#7A4F01"),
        backColor=colors.HexColor("#FFF8E1"),
        borderColor=colors.HexColor("#FFE082"),
        borderWidth=0.6,
        borderPadding=7,
        spaceBefore=5,
        spaceAfter=8,
    )

    cell_style = ParagraphStyle(
        "Cell_Custom",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=7.6,
        leading=10.2,
        textColor=colors.HexColor("#1E293B"),
    )

    cell_header_style = ParagraphStyle(
        "Cell_Header",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=7.8,
        leading=10.2,
        textColor=colors.white,
        alignment=1,
    )

    cell_bold_style = ParagraphStyle(
        "Cell_Bold",
        parent=cell_style,
        fontName="Helvetica-Bold",
    )

    def make_table(data, col_widths, header_bg="#1A2B4C", highlight_last=False):
        wrapped = []
        for r_idx, row in enumerate(data):
            new_row = []
            for c_idx, cell in enumerate(row):
                if isinstance(cell, Paragraph):
                    new_row.append(cell)
                else:
                    text = str(cell).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("\n", "<br/>")
                    if r_idx == 0:
                        new_row.append(Paragraph(text, cell_header_style))
                    elif highlight_last and r_idx == len(data) - 1:
                        new_row.append(Paragraph(text, cell_bold_style))
                    else:
                        new_row.append(Paragraph(text, cell_style))
            wrapped.append(new_row)

        t = Table(wrapped, colWidths=col_widths, repeatRows=1)
        style_cmds = [
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor(header_bg)),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F8FAFC")]),
            ("TOPPADDING", (0, 0), (-1, -1), 4),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            ("LEFTPADDING", (0, 0), (-1, -1), 5),
            ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ]
        if highlight_last:
            style_cmds.append(("BACKGROUND", (0, -1), (-1, -1), colors.HexColor("#FFF3CD")))
        t.setStyle(TableStyle(style_cmds))
        return t

    story = []

    # =========================================================================
    # COVER / TITLE HEADER
    # =========================================================================
    story.append(Paragraph("Quantum Period Finding against Symmetric Primitives in Practice", title_style))
    story.append(
        Paragraph(
            "<b>Complete A-to-Z Handbook: Zero-Knowledge Basics, Algorithms, Pseudocode, Research Paper, Codebase &amp; Execution Guide</b><br/>"
            "<b>Target Cryptographic Primitive:</b> Elephant Authenticated Encryption Scheme (Dumbo Variant)<br/>"
            "<b>Research Basis:</b> Xavier Bonnetain &amp; Samuel Jaques, <i>\"Quantum Period Finding against Symmetric Primitives in Practice\"</i> (IACR ePrint 2020/1418 / TCHES 2022)",
            subtitle_style,
        )
    )
    story.append(HRFlowable(width="100%", thickness=1.5, color=colors.HexColor("#1A2B4C"), spaceBefore=2, spaceAfter=8))

    story.append(
        Paragraph(
            "<b>How to Read This Document:</b> This guide starts from complete zero (\"ABCD\")—assuming no prior knowledge of quantum physics, cryptography, or linear algebra—and walks step-by-step through every concept, mathematical reduction, algorithm pseudocode, Python module, simulator experiment, real IBM Quantum processor execution, and presentation demo.",
            callout_style,
        )
    )

    toc_data = [
        ["Part", "Topic Covered", "What You Will Learn"],
        ["Part 1", "Absolute Zero ('ABCD') Foundations", "Bits, XOR, modulo 2, encryption, AEAD, qubits, superposition, interference, quantum gates"],
        ["Part 2", "The Research Paper (Bonnetain & Jaques)", "Online (Q2) vs Offline (Q1) Simon, PRINCE vs Chaskey vs Elephant, why Elephant is safe"],
        ["Part 3", "All 6 Algorithms with Pseudocode", "Spongent-pi[160], LFSR & Inverse, Elephant-Dumbo, Simon, GF(2) Solver, Elephant Attack"],
        ["Part 4", "Architecture, Code & I/O Map", "Exact purpose, inputs, and outputs of every file in the GitHub repository"],
        ["Part 5", "Experimental Results & IBM QPU", "Qiskit Aer 4-bit/8-bit results + live runs on real IBM hardware (ibm_fez & ibm_kingston)"],
        ["Part 6", "Step-by-Step How to Run", "VS Code local setup, Google Colab execution, IBM Quantum Platform two-laptop demo"],
        ["Part 7", "Viva Voce Questions & Answers", "Top 10 exam/presentation questions with clear model answers"],
    ]
    story.append(make_table(toc_data, [52, 165, 295]))
    story.append(Spacer(1, 8))

    # =========================================================================
    # PART 1: ABSOLUTE ZERO ("ABCD") FOUNDATIONS
    # =========================================================================
    story.append(Paragraph("Part 1: Absolute Zero ('ABCD') Foundations", h1_style))

    story.append(Paragraph("1.1 Classical Computer Basics: Bits, Binary, Hex, and XOR", h2_style))
    story.append(Paragraph("• <b>Bit:</b> The smallest unit of computer data. A bit is like a light switch that can only be <b>0 (OFF)</b> or <b>1 (ON)</b>.", bullet_style))
    story.append(Paragraph("• <b>Byte &amp; Hexadecimal:</b> 8 bits form 1 byte. Because long binary strings like <code>10110101</code> are hard to read, programmers group 4 bits into a single hex digit (<code>0-9, A-F</code>). For example, <code>1011</code> = <code>0xB</code>, and a 128-bit key is 16 bytes (32 hex characters).", bullet_style))
    story.append(Paragraph("• <b>XOR (&oplus;) — The Most Important Operator in Cryptography:</b> XOR means \"exclusive OR\". Compare two bits: if they are <b>different</b>, output <b>1</b>; if they are the <b>same</b>, output <b>0</b>. Notice that XOR is just addition modulo 2 (<code>a + b mod 2</code>).", bullet_style))

    xor_table = [
        ["Input A", "Input B", "A XOR B (A + B mod 2)", "Why It Is Magic in Cryptography"],
        ["0", "0", "0", "Same bits cancel to 0"],
        ["0", "1", "1", "Different bits give 1"],
        ["1", "0", "1", "Different bits give 1"],
        ["1", "1", "0", "Self-cancellation rule: (X ^ K) ^ K = X !"],
    ]
    story.append(make_table(xor_table, [60, 60, 130, 262]))
    story.append(Spacer(1, 5))

    story.append(Paragraph("1.2 Cryptography Basics: Encryption, Tag, Nonce, and AEAD", h2_style))
    story.append(Paragraph("Suppose Alice wants to send a secret message (<b>Plaintext</b>, <i>M</i>) to Bob over the internet:", body_style))
    story.append(Paragraph("• <b>Encryption (Confidentiality):</b> Alice locks <i>M</i> using a shared <b>Secret Key (<i>K</i>)</b> and a one-time public number called a <b>Nonce (<i>N</i>)</b>, producing scrambled <b>Ciphertext (<i>C</i>)</b>. Even if Eve intercepts <i>C</i>, she cannot read <i>M</i>.", bullet_style))
    story.append(Paragraph("• <b>Authentication Tag (<i>T</i> — Integrity):</b> What if Eve flips bits inside <i>C</i> in transit? Alice also computes a short cryptographic checksum called a <b>Tag (<i>T</i>)</b> over both <i>C</i> and any unencrypted header (<b>Associated Data, <i>A</i></b>). If even 1 bit changes, Bob's tag verification fails and he rejects the message.", bullet_style))
    story.append(Paragraph("• <b>AEAD (Authenticated Encryption with Associated Data):</b> A single algorithm that performs both Encryption and Authentication together. <b>Elephant</b> is a NIST Lightweight Cryptography finalist AEAD scheme.", bullet_style))
    story.append(Paragraph("• <b>Permutation (<i>P</i>) &amp; Even-Mansour Construction:</b> A permutation <i>P</i> is a public, fixed scrambling machine (anyone knows how <i>P</i> works—it has no secret key inside). To turn a public scrambler <i>P</i> into a secret cipher, Even-Mansour (1991) simply XORs a secret key <i>k</i> before and after <i>P</i>: <b>E<sub>k</sub>(x) = P(x &oplus; k) &oplus; k</b>.", bullet_style))

    story.append(Paragraph("1.3 Quantum Computing Basics (Zero Physics Required)", h2_style))
    story.append(Paragraph("• <b>Qubit vs. Classical Bit:</b> A classical bit is a coin lying flat on a table (either Heads = 0 or Tails = 1). A <b>qubit</b> is like a coin <i>spinning in mid-air</i>: until you slap your hand down to stop it (<b>Measurement</b>), it is in a combination of both 0 and 1 called <b>Superposition</b>: <code>|&psi;&gt; = &alpha;|0&gt; + &beta;|1&gt;</code>, where |&alpha;|&sup2; + |&beta;|&sup2; = 1.", bullet_style))
    story.append(Paragraph("• <b>Quantum Parallelism:</b> <i>n</i> classical bits hold 1 number at a time. <i>n</i> qubits in superposition hold <b>all 2<sup>n</sup> numbers simultaneously</b>. Passing those qubits through a circuit evaluates a function <i>f(x)</i> on all 2<sup>n</sup> inputs in one step.", bullet_style))
    story.append(Paragraph("• <b>Quantum Interference (The Real Secret!):</b> You cannot read all 2<sup>n</sup> answers at once—measurement gives only one outcome. Instead, quantum algorithms work like <b>noise-canceling headphones</b>: wave amplitudes for <i>wrong answers</i> have opposite signs (+ and -) and cancel out to zero (<b>destructive interference</b>), while <i>useful answers</i> add up (<b>constructive interference</b>).", bullet_style))

    gate_table = [
        ["Quantum Gate", "Symbol", "Plain-English Meaning"],
        ["Hadamard Gate", "H", "Puts a bit into 50/50 superposition: |0> -> (|0>+|1>)/sqrt(2), |1> -> (|0>-|1>)/sqrt(2)."],
        ["Pauli-X Gate", "X", "Quantum NOT gate: flips |0> to |1> and |1> to |0>."],
        ["Controlled-NOT", "CNOT (CX)", "2-qubit XOR gate: if control is |1>, flip target. Computes |x>|y> -> |x>|y ^ x>."],
        ["Multi-Controlled X", "MCX", "Flips target qubit ONLY if ALL control qubits are |1>. Used to build classical truth tables."],
    ]
    story.append(make_table(gate_table, [105, 80, 327]))
    story.append(Spacer(1, 6))

    # =========================================================================
    # PART 2: THE RESEARCH PAPER (BONNETAIN & JAQUES, ePrint 2020/1418)
    # =========================================================================
    story.append(Paragraph("Part 2: The Research Paper (Bonnetain &amp; Jaques, ePrint 2020/1418)", h1_style))
    story.append(Paragraph("<b>Paper Title:</b> <i>\"Quantum Period Finding against Symmetric Primitives in Practice\"</i> by Xavier Bonnetain and Samuel Jaques (IACR ePrint 2020/1418, published in TCHES 2022).", body_style))

    story.append(Paragraph("2.1 What Problem Does the Paper Investigate?", h2_style))
    story.append(Paragraph("• <b>Old Belief (Grover's Limit):</b> People used to assume symmetric ciphers (like AES or Elephant) only lose half their bit security against quantum computers via Grover's search (e.g., 128-bit key -> 2<sup>64</sup> quantum steps).", bullet_style))
    story.append(Paragraph("• <b>Simon's Shock (Q2 Model):</b> Later, researchers (Kuwakado &amp; Morii, 2012) showed that if an attacker could query a victim's cipher in <i>quantum superposition</i> (the unrealistic <b>Online Q2 model</b>), Simon's algorithm breaks Even-Mansour ciphers in polynomial time <i>O(n)</i> instead of exponential time!", bullet_style))
    story.append(Paragraph("• <b>Offline Simon's Algorithm (Realistic Q1 Model):</b> Bonnetain et al. (ASIACRYPT 2019) removed the unrealistic Q2 requirement. In the <b>Offline Q1 model</b>, the attacker only collects ordinary <i>classical</i> plaintext/ciphertext pairs, then runs Grover-meets-Simon <i>offline</i> on their own quantum computer using reversible circuits of the public permutation <i>P</i>.", bullet_style))
    story.append(Paragraph("• <b>Bonnetain &amp; Jaques' Contribution (2020/1418):</b> Previous papers only used big-O math. Bonnetain &amp; Jaques built the <b>actual gate-level reversible quantum circuits</b> (for PRINCE, Chaskey, Spongent, Keccak, and GF(2) linear algebra) and counted exact logical qubits, T-gates, and circuit depths to find out if these attacks beat brute-force key search in reality.", bullet_style))

    story.append(Paragraph("2.2 Why Elephant Defeats the Quantum Period-Finding Attack", h2_style))
    paper_table = [
        ["Target Primitive", "State Width (n)", "Key Size (k)", "Classical Brute Force", "Grover Key Search", "Offline Simon Classical Queries", "Offline Simon Quantum Cost", "Paper Conclusion"],
        ["PRINCE (Cipher)", "64 bits", "128 bits", "2^128", "~ 2^74.9 gates", "2^21.3", "~ 2^64.8 ops (840 qubits)", "Highly Vulnerable (Beats Grover)"],
        ["Chaskey (MAC)", "128 bits", "128 bits", "2^128", "~ 2^74.9 gates", "2^42.7", "~ 2^65.2 ops (1,580 qubits)", "Highly Vulnerable (Beats Grover)"],
        ["Elephant-Dumbo", "160 bits", "128 bits", "2^128", "~ 2^74.9 gates", "2^53.3", "> 2^78.5 ops (1,620 qubits)", "RESISTANT (More expensive than Grover!)"],
    ]
    story.append(make_table(paper_table, [72, 50, 48, 56, 62, 66, 80, 78], highlight_last=True))
    story.append(Spacer(1, 5))

    story.append(
        Paragraph(
            "<b>The Core Insight (State-to-Key Asymmetry):</b> Grover's exhaustive search only searches over the <b>128-bit master key</b> (2<sup>64</sup> iterations). In contrast, Simon's period finding must resolve the <b>160-bit internal permutation state</b> (2<sup>160/3</sup> = 2<sup>53.3</sup> classical queries) AND run reversible circuits for 80 rounds of Spongent-&pi;[160]. Because <i>n = 160 &gt; k = 128</i>, the offline Simon attack against Elephant costs <b>more</b> than simple Grover brute-force key search!",
            warn_style,
        )
    )

    # =========================================================================
    # PART 3: ALL 6 ALGORITHMS WITH PSEUDOCODE & WORKED EXAMPLES
    # =========================================================================
    story.append(PageBreak())
    story.append(Paragraph("Part 3: All 6 Core Algorithms with Pseudocode &amp; Plain-English Explanations", h1_style))

    story.append(Paragraph("Algorithm 1: Spongent-pi[160] Permutation (elephant/spongent.py)", h2_style))
    story.append(Paragraph("<b>Purpose:</b> The 160-bit (20-byte) public scrambling core <i>P(X)</i> of Elephant-Dumbo. Runs 80 rounds mixing round constants, a 4-bit S-box, and a bit-shuffling pLayer.", body_style))
    story.append(Preformatted(
"""ALGORITHM Spongent_Pi_160(state[0..19]):
    lfsr <- 0x75                         // 7-bit LFSR round counter initial value
    FOR round = 1 TO 80 DO:
        // Step 1: Inject round constant at both ends to break symmetry
        state[0]  <- state[0]  XOR lfsr
        state[19] <- state[19] XOR BitReverse7(lfsr)

        // Step 2: Non-linear substitution (40 parallel 4-bit S-boxes)
        FOR i = 0 TO 19 DO:
            hi <- (state[i] >> 4) & 0x0F
            lo <- state[i] & 0x0F
            state[i] <- (SBOX[hi] << 4) | SBOX[lo]

        // Step 3: Linear bit-permutation across 160 bits
        new_state <- all zeros (20 bytes)
        FOR j = 0 TO 159 DO:
            dest <- 159 IF j == 159 ELSE (j * 40) mod 159
            Copy bit j of state -> bit dest of new_state
        state <- new_state

        // Step 4: Advance 7-bit LFSR with polynomial x^7 + x^6 + 1
        new_bit <- ((lfsr >> 6) XOR (lfsr >> 5)) & 1
        lfsr <- ((lfsr << 1) | new_bit) & 0x7F
    RETURN state""", pseudo_style))

    story.append(Paragraph("Algorithm 2: Elephant LFSR Mask Step (phi) &amp; Exact Inverse (phi^-1) (elephant/lfsr.py)", h2_style))
    story.append(Paragraph("<b>Purpose:</b> Generates a unique 160-bit mask for each block from root mask <i>M<sub>0</sub></i>. Because &phi; is linear and reversible, recovering <i>any</i> block mask <i>mask<sub>i</sub></i> lets an attacker walk backwards to recover <i>M<sub>0</sub></i>.", body_style))
    story.append(Preformatted(
"""ALGORITHM Derive_Root_Mask(Key_16_bytes):
    K_pad <- Key_16_bytes || 0x00000000      // Pad 128-bit key to 160 bits (20 bytes)
    M_0   <- Spongent_Pi_160(K_pad) XOR K_pad
    RETURN M_0

ALGORITHM LFSR_Forward_Step(in[0..19]):       // phi(mask)
    feedback <- ROTL3(in[0]) XOR (in[3] << 7) XOR (in[13] >> 7)  (mod 256)
    FOR i = 0 TO 18 DO: out[i] <- in[i + 1]
    out[19] <- feedback
    RETURN out

ALGORITHM LFSR_Inverse_Step(out[0..19]):       // phi^-1(mask) - Used in Key Recovery!
    FOR i = 0 TO 18 DO: in[i + 1] <- out[i]
    // Undo shift & XORs, then rotate right by 3 bits (rotr3)
    temp  <- out[19] XOR (in[3] << 7) XOR (in[13] >> 7)  (mod 256)
    in[0] <- ROTR3(temp)
    RETURN in""", pseudo_style))

    story.append(Paragraph("Algorithm 3: Elephant-Dumbo AEAD Encryption &amp; Verification (elephant/dumbo.py)", h2_style))
    story.append(Paragraph("<b>Purpose:</b> Encrypts plaintext <i>M</i> with counter-mode Even-Mansour blocks and computes a 64-bit MAC tag over nonce, associated data <i>A</i>, and ciphertext <i>C</i>.", body_style))
    story.append(Preformatted(
"""ALGORITHM Elephant_Dumbo_Encrypt(Key, Nonce, Plaintext M, AssocData A):
    M_0 <- Derive_Root_Mask(Key)
    N_pad <- Nonce || 0x00^8                 // Pad 12-byte nonce to 20 bytes
    tag_acc <- Spongent_Pi_160(N_pad XOR M_0) XOR M_0
    mask <- M_0 ; Ciphertext <- empty

    FOR each 20-byte block M_i of Plaintext M DO:
        mask <- LFSR_Forward_Step(mask)      // mask_i = phi^i(M_0)
        keystream Z_i <- Spongent_Pi_160(N_pad XOR mask) XOR mask XOR N_pad
        C_i <- M_i XOR Z_i[0 : len(M_i)]
        Append C_i to Ciphertext
        tag_acc <- tag_acc XOR (Spongent_Pi_160(Pad(C_i) XOR mask) XOR mask)

    FOR each 20-byte block A_j of AssocData A DO:
        ad_mask <- LFSR_Forward_Step(LFSR_Forward_Step(ad_mask)) // domain separation
        tag_acc <- tag_acc XOR (Spongent_Pi_160(Pad(A_j) XOR ad_mask) XOR ad_mask)

    Tag <- tag_acc[0..7]                     // Truncate to 64 bits (8 bytes)
    RETURN Ciphertext || Tag""", pseudo_style))

    story.append(Paragraph("Algorithm 4: Simon's Quantum Period-Finding Algorithm (quantum/simon.py)", h2_style))
    story.append(Paragraph("<b>Purpose:</b> Given any 2-to-1 periodic function <i>f(x) = f(x &oplus; s)</i>, finds hidden period <i>s</i> in <i>O(n)</i> quantum queries instead of <i>O(2<sup>n/2</sup>)</i> classical guesses.", body_style))
    story.append(Preformatted(
"""ALGORITHM Simons_Quantum_Algorithm(Oracle U_f, n_bits):
    solver <- GF2Solver(n_bits)
    REPEAT UNTIL solver.rank >= n_bits - 1:
        1. Initialize two n-qubit registers: |x> = |0>^n, |y> = |0>^n
        2. Apply Hadamard H^n to |x>   --> (1/sqrt(2^n)) SUM_x |x>|0>
        3. Apply Oracle U_f(|x>|y>)     --> (1/sqrt(2^n)) SUM_x |x>|f(x)>
        4. Apply Hadamard H^n to |x>   --> Quantum interference cancels all y with y.s = 1
        5. Measure |x> --> yields classical bitstring y satisfying (y . s) mod 2 == 0
        6. Reverse bitstring (Qiskit is little-endian) and add y to solver
    RETURN solver.solve()""", pseudo_style))

    story.append(Paragraph("Algorithm 5: Gaussian Elimination over GF(2) (quantum/gf2_solver.py)", h2_style))
    story.append(Paragraph("<b>Purpose:</b> Converts the measured orthogonal vectors <i>y</i> into the hidden secret period <i>s</i> by solving <i>M &middot; s = 0 (mod 2)</i>. <b>Worked 4-bit example:</b> Suppose secret period is <code>s = 1100</code>. Valid quantum measurements satisfy <code>y[0] ^ y[1] = 0</code> (e.g., <code>1100</code>, <code>0010</code>, <code>0001</code>). Row-reducing gives <code>s[0] = s[1]</code> and <code>s[2] = s[3] = 0</code>, uniquely outputting <code>s = 1100</code>!", body_style))
    story.append(Preformatted(
"""ALGORITHM GF2_Add_And_Solve(equations_basis, new_vector y):
    IF y is all zeros: RETURN False
    FOR each pivot_row in equations_basis DO:
        p <- index of first '1' in pivot_row
        IF y[p] == 1: y <- y XOR pivot_row
    IF y is not all zeros:
        Insert y into equations_basis (keeps basis in Row Echelon Form)

    WHEN rank >= n - 1:
        Back-substitute upwards to form Reduced Row Echelon Form (RREF)
        Find free_cols (columns without a leading pivot)
        Build nullspace vector(s) by setting each free variable = 1
        IF verifier_fn is given: test each nullspace vector and return the match!""", pseudo_style))

    story.append(Paragraph("Algorithm 6: Elephant Even-Mansour Attack &amp; Subspace Disambiguation (attack/)", h2_style))
    story.append(Paragraph("<b>Purpose:</b> Connects Elephant's encryption equation directly to Simon's algorithm, recovers the active block mask <i>s = mask<sub>i</sub></i>, and inverts the LFSR to recover the experimental root mask <i>M<sub>0</sub></i>.", body_style))
    story.append(Preformatted(
"""ALGORITHM Elephant_Quantum_Attack(ReducedElephantModel, step_index i):
    // 1. Construct periodic function from Even-Mansour core: E_k(x) = P(x ^ k) ^ k
    DEFINE f(x) = E_k(x) XOR P(x) = P(x ^ k) XOR k XOR P(x)
    // Proof of periodicity: f(x ^ k) = P(x) XOR k XOR P(x ^ k) = f(x)  => Period s = mask_i!

    // 2. Compile reversible oracle U_f and run Simon's Algorithm
    U_f <- CustomFunctionOracle(n_bits, f)
    counts <- Run_Quantum_Circuit(H^n -> U_f -> H^n -> Measure)

    // 3. Solve GF(2) system & disambiguate any chance collisions
    // In 8-bit S-box models, accidental differentials can reduce rank to n - 2.
    // The true key k uniquely satisfies the Even-Mansour identity at x=0: P(k) ^ k == E_k(0)
    recovered_mask <- GF2_Solve(counts, verifier: (P(cand) XOR cand == E_k(0)))

    // 4. Invert LFSR i times to recover Root Mask M_0
    recovered_root <- recovered_mask
    FOR step = 1 TO i DO:
        recovered_root <- LFSR_Inverse_Step(recovered_root)
    ASSERT recovered_mask == active_mask AND recovered_root == M_0""", pseudo_style))

    # =========================================================================
    # PART 4: ARCHITECTURE, CODEBASE WALKTHROUGH & INPUT/OUTPUT MAP
    # =========================================================================
    story.append(Spacer(1, 8))
    story.append(Paragraph("Part 4: System Architecture, Codebase Walkthrough &amp; I/O Map", h1_style))

    arch_path = "results/plots/architecture_diagram.png"
    if os.path.exists(arch_path):
        story.append(Image(arch_path, width=6.8 * inch, height=3.8 * inch))
        story.append(Paragraph("<b>Figure 1:</b> End-to-End 3-Tier System Architecture connecting Elephant-Dumbo, Simon's Quantum Circuit, GF(2) Linear Solver, LFSR Inversion, and Bonnetain-Jaques Resource Analysis.", body_style))

    story.append(Paragraph("4.1 Complete File-by-File Code Walkthrough", h2_style))
    code_map = [
        ["File Path", "Key Classes / Functions", "What It Does"],
        ["elephant/spongent.py", "spongent_pi_160(), sbox_layer(), player()", "Full 80-round 160-bit Spongent-pi[160] permutation used by Dumbo."],
        ["elephant/lfsr.py", "lfsr_step(), lfsr_inv_step(), derive_root_mask()", "20-byte Dumbo LFSR progression phi and exact closed-form inverse phi^-1."],
        ["elephant/dumbo.py", "ElephantDumbo, crypto_aead_encrypt/decrypt()", "Full NIST-compliant Elephant-Dumbo AEAD encryption, tag, constant-time verify."],
        ["elephant/test_vectors.py", "OFFICIAL_TEST_VECTORS, run_self_test()", "Deterministic KAT suite + 1-bit ciphertext/AD tamper verification tests."],
        ["quantum/gf2_solver.py", "GF2Solver", "Row echelon GF(2) Gaussian elimination, nullspace basis extraction & verifier."],
        ["quantum/oracle.py", "CanonicalSimonOracle, CustomFunctionOracle", "CNOT-minimal canonical oracle + truth-table MCX compiler for arbitrary f(x)."],
        ["quantum/simon.py", "SimonsAlgorithm, run_simon_for_period()", "Builds H^n - U_f - H^n - Measure circuit, runs AerSimulator, drives GF2Solver."],
        ["attack/reduced_elephant.py", "ReducedElephant4Bit, ReducedElephant8Bit", "Exact scaled Even-Mansour + Spongent S-box + LFSR models for simulator runs."],
        ["attack/attack_oracle.py", "build_elephant_attack_oracle()", "Verifies f(x^k)==f(x) for all 2^n inputs and synthesizes reversible U_f."],
        ["attack/recovery_pipeline.py", "ElephantAttackPipeline.execute_attack()", "Orchestrates oracle -> Simon -> GF(2) -> P(k)^k=E(0) check -> phi^-i -> M_0."],
        ["experiments/cost_analysis.py", "compute_grover_cost(), generate_comparative_table()", "Formalizes Bonnetain & Jaques (2020/1418) resource metrics vs. PRINCE/Chaskey."],
        ["experiments/run_experiment.py", "main(), run_tier_1/2/3_*()", "Single-command demo running all 3 tiers and saving plots, circuits, and CSVs."],
        ["tests/*.py", "30 automated pytest unit & integration tests", "Validates S-box, pLayer, LFSR, AEAD, KAT, GF(2), Simon, and 4/8-bit attacks."],
    ]
    story.append(make_table(code_map, [130, 155, 227]))
    story.append(Spacer(1, 6))

    story.append(Paragraph("4.2 Where Inputs Are Given &amp; Where Outputs Are Generated", h2_style))
    io_table = [
        ["Module", "Inputs & Where to Configure", "Outputs & Where Saved"],
        ["Tier 1: Elephant AEAD", "16-byte Key, 12-byte Nonce, Plaintext, AD.\nSet in experiments/run_experiment.py (lines 43-46).", "Ciphertext, 64-bit Tag, Decrypted text & KAT status.\nPrinted to terminal."],
        ["Tier 2: Quantum Attack", "4-bit/8-bit secret mask, LFSR step i, shots.\nSet in experiments/run_experiment.py (lines 79-80, 127-128).", "Active & root mask recovery, circuit depth, samples.\nresults/attack_benchmark_summary.csv & histograms/"],
        ["Tier 3: Complexity Model", "State n, Key k, reversible gate counts.\nSet in experiments/cost_analysis.py.", "Classical vs Grover vs Offline Simon table & chart.\nresults/complexity_comparison.csv & results/plots/"],
    ]
    story.append(make_table(io_table, [105, 200, 207]))
    story.append(Spacer(1, 6))

    # =========================================================================
    # PART 5: EXPERIMENTAL RESULTS (SIMULATOR + REAL IBM QUANTUM HARDWARE)
    # =========================================================================
    story.append(PageBreak())
    story.append(Paragraph("Part 5: Experimental Results (Qiskit Aer + Real IBM Quantum QPU)", h1_style))

    story.append(Paragraph("5.1 Why Two Types of Quantum Runs Are Used (Simulator vs. Real IBM QPU)", h2_style))
    story.append(Paragraph("• <b>Qiskit Aer Simulator (4-bit &amp; 8-bit Reduced Elephant):</b> Executes the exact non-linear truth-table oracle (<code>CustomFunctionOracle</code>) for <i>f(x) = E<sub>k</sub>(x) &oplus; P(x)</i>. Our 4-bit model recovers <code>mask_2 = 0b1100</code> and root mask <code>0b1011</code> in <b>5 samples</b> (8 qubits, depth 70). Our 8-bit model recovers <code>mask_1 = 0b1011001</code> and root mask <code>0b10101100</code> in <b>64 samples</b> (16 qubits, depth 1,658).", bullet_style))
    story.append(Paragraph("• <b>Real IBM QPU Hardware (ibm_fez &amp; ibm_kingston):</b> When transpiled to native IBM gates (<code>cz, sx, rz, x</code>), the 4-bit MCX truth-table oracle expands to <b>depth 3,144 with 757 two-qubit CZ gates</b>—far too noisy for current NISQ hardware. Therefore, on real IBM QPUs we execute the gate-optimal 4-bit <code>CanonicalSimonOracle</code> (<b>transpiled depth 14, only 4 CZ gates</b>), achieving <b>96.7%–97.7% fidelity</b> and cleanly recovering <code>1100</code> on physical superconducting qubits! This hardware depth explosion directly demonstrates Bonnetain &amp; Jaques' thesis.", bullet_style))

    circuit_img = "results/circuits/simon_canonical_circuit.png"
    if os.path.exists(circuit_img):
        story.append(Image(circuit_img, width=6.4 * inch, height=2.6 * inch))
        story.append(Paragraph("<b>Figure 2:</b> The 8-qubit Simon Quantum Circuit (period s = 1100) executed on real IBM QPU hardware.", body_style))

    ibm_hist = "results/histograms/ibm_qpu_measurement.png"
    cost_plot = "results/plots/cost_comparison.png"
    if os.path.exists(ibm_hist) and os.path.exists(cost_plot):
        img_row = [
            [Image(ibm_hist, width=3.35 * inch, height=1.65 * inch), Image(cost_plot, width=3.35 * inch, height=1.85 * inch)],
            [Paragraph("<b>Figure 3:</b> Real IBM QPU (<code>ibm_kingston</code>) measurement distribution. Blue bars satisfy <code>y·s=0</code> (96.7%); red bars are 3.3% hardware noise.", body_style),
             Paragraph("<b>Figure 4:</b> Bonnetain &amp; Jaques complexity comparison: Elephant's Simon cost (&gt;2^78.5) exceeds Grover brute force.", body_style)],
        ]
        t_imgs = Table(img_row, colWidths=[3.45 * inch, 3.45 * inch])
        t_imgs.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP")]))
        story.append(t_imgs)

    story.append(Paragraph("5.2 Observed Real IBM Quantum Platform Jobs", h2_style))
    ibm_jobs = [
        ["IBM Job ID", "Real QPU Backend", "Transpiled Depth / CZ", "Shots", "Valid Orthogonal Signal", "Recovered Period"],
        ["dc99opi47qes73bj83p0", "ibm_fez", "Depth 14 (4 CZ gates)", "1,024", "1,000 / 1,024 (97.66%)", "1100 (Match: True)"],
        ["dc99rbcaia7s73eph1l0", "ibm_kingston", "Depth 14 (4 CZ gates)", "1,024", "990 / 1,024 (96.68%)", "1100 (Match: True)"],
    ]
    story.append(make_table(ibm_jobs, [105, 82, 95, 45, 100, 85]))
    story.append(Spacer(1, 6))

    # =========================================================================
    # PART 6: STEP-BY-STEP HOW TO RUN (VS CODE, GOOGLE COLAB & IBM QUANTUM)
    # =========================================================================
    story.append(PageBreak())
    story.append(Paragraph("Part 6: Complete How-to-Run Guide (VS Code, Google Colab &amp; IBM Quantum)", h1_style))

    story.append(Paragraph("6.1 Running Locally in VS Code", h2_style))
    story.append(Paragraph("1. Open <b>Visual Studio Code</b> &rarr; <i>File &rarr; Open Folder...</i> &rarr; select the project folder (<code>Quantum_Period_Finding</code> / <code>QC Project</code>).", bullet_style))
    story.append(Paragraph("2. Press <code>Ctrl + `</code> (or <code>Cmd + `</code> on Mac) to open the integrated terminal.", bullet_style))
    story.append(Paragraph("3. Activate the virtual environment and run the full demo + all 30 tests:", bullet_style))
    story.append(Preformatted(
"""source venv/bin/activate                                # Windows: venv\\Scripts\\activate
PYTHONPATH=. ./venv/bin/python experiments/run_experiment.py
PYTHONPATH=. ./venv/bin/pytest tests/ -v""", pseudo_style))

    story.append(Paragraph("6.2 Running in Google Colab + Connecting to IBM Quantum Platform", h2_style))
    story.append(Paragraph("<b>Before starting:</b> Log into <b>https://quantum.cloud.ibm.com/</b> (IBM Quantum Platform, free Open Plan = 10 mins/month QPU time) and copy your <b>API Key</b>. Then open <b>https://colab.research.google.com/</b> and run these 4 cells:", body_style))

    story.append(Preformatted(
"""# === CELL 0: Clone Repository & Install Dependencies (Fixes Colab dateutil conflict) ===
%cd /content
!rm -rf Quantum-Period-Finding-against-Symmetric-Primitives-in-Practice-Elephant-AEAD
!REPO=Quantum-Period-Finding-against-Symmetric-Primitives-in-Practice-Elephant-AEAD && \\
 git clone https://github.com/AbhishekNagar1/$REPO.git
%cd /content/Quantum-Period-Finding-against-Symmetric-Primitives-in-Practice-Elephant-AEAD
!pip install -q "python-dateutil>=2.9.0.post0,<3" qiskit qiskit-aer qiskit-ibm-runtime

# === CELL 1: Run Full 3-Tier Demo & All 30 Pytest Checks ===
!PYTHONPATH=. python experiments/run_experiment.py
!PYTHONPATH=. pytest tests/ -v

# === CELL 2: Display Result Plots Inline ===
from IPython.display import Image, display
display(Image("results/histograms/measurement_distribution.png"))
display(Image("results/plots/cost_comparison.png"))

# === CELL 3: Run Live on Real IBM Quantum Hardware (SamplerV2) ===
import time, getpass
from qiskit.transpiler.preset_passmanagers import generate_preset_pass_manager
from qiskit_ibm_runtime import QiskitRuntimeService, SamplerV2
from quantum.oracle import CanonicalSimonOracle
from quantum.simon import SimonsAlgorithm
from quantum.gf2_solver import GF2Solver

IBM_TOKEN = getpass.getpass("Paste your IBM Quantum API Key: ")
service = QiskitRuntimeService(channel="ibm_quantum_platform", token=IBM_TOKEN)
backend = service.least_busy(operational=True, simulator=False)
print("Selected QPU:", backend.name)

qc = SimonsAlgorithm(CanonicalSimonOracle("1100").to_circuit(), n_bits=4).build_circuit()
isa_qc = generate_preset_pass_manager(backend=backend, optimization_level=2).run(qc)
job = SamplerV2(mode=backend).run([isa_qc], shots=1024)
print("Submitted Job ID:", job.job_id())

result = job.result()
counts = result[0].data.meas.get_counts()
solver = GF2Solver(4)
for b, _ in sorted(counts.items(), key=lambda x: x[1], reverse=True):
    solver.add_equation(b[::-1])
    if solver.is_solvable(): break
print("Recovered Period on Real IBM QPU:", solver.solve_as_bitstring())""", pseudo_style))

    story.append(
        Paragraph(
            "<b>Two-Laptop Demo Tip for Professor Presentation:</b> Open Google Colab on Laptop 1 and <b>https://quantum.cloud.ibm.com/workloads</b> on Laptop 2. Run Cell 3 on Laptop 1, then refresh Workloads on Laptop 2 to show the live Job ID transitioning <code>QUEUED &rarr; RUNNING &rarr; DONE</code> on physical IBM hardware!",
            callout_style,
        )
    )

    # =========================================================================
    # PART 7: TOP VIVA VOCE QUESTIONS & ANSWERS
    # =========================================================================
    story.append(Paragraph("Part 7: Top 10 Viva Voce Questions &amp; Answers", h1_style))
    viva_rows = [
        ["Question", "Model Answer"],
        ["1. What is the goal of this project?", "To implement Elephant-Dumbo, build Simon's quantum period-finding attack, and evaluate Bonnetain & Jaques (2020/1418)'s finding that quantum period finding against Elephant is more expensive than Grover exhaustive key search."],
        ["2. What are Elephant-Dumbo's parameters?", "Permutation: Spongent-pi[160] (160-bit state, 80 rounds), Master Key: 128 bits, Nonce: 96 bits, Authentication Tag: 64 bits, Encrypt-then-MAC mode with LFSR masks."],
        ["3. How does Elephant reduce to Even-Mansour?", "Rearranging C_i = M_i ^ P(N' ^ mask_i) ^ mask_i ^ N' yields keystream Z(N') = P(N' ^ mask_i) ^ mask_i, which is E_k(x) = P(x ^ k) ^ k with secret key k = mask_i."],
        ["4. What is the periodic function f(x)?", "f(x) = E_k(x) ^ P(x) = P(x ^ k) ^ k ^ P(x). Because XOR commutes, f(x ^ k) = f(x), giving exact XOR-period s = mask_i."],
        ["5. Online (Q2) vs Offline (Q1) Simon?", "Online Q2 requires querying the victim device in quantum superposition (unrealistic). Offline Q1 collects classical input/output data, then runs Grover-meets-Simon offline using local reversible circuits of P."],
        ["6. Why is Elephant resistant to Simon?", "State size (160 bits) > Key size (128 bits). Grover searches 128-bit keys in ~2^64 iterations (~2^74.9 gates), whereas offline Simon must resolve the 160-bit state (> 2^78.5 quantum ops & 1,620 logical qubits)."],
        ["7. Does Simon recover master key K directly?", "No. Simon recovers block mask mask_i. Inverting the linear LFSR phi^-i recovers root mask M_0 (completely breaking encryption and tags). Recovering K requires a Grover pre-image check on M_0 = P(K||0^32) ^ (K||0^32)."],
        ["8. How does GF(2) post-processing work?", "Each quantum measurement returns bitstring y orthogonal to s (y . s = 0 mod 2). Collecting n-1 independent vectors and performing Gaussian elimination over GF(2) yields s."],
        ["9. How are 8-bit chance collisions resolved?", "Non-linear S-boxes can cause accidental differentials reducing rank to n-2. Testing nullspace candidates against the Even-Mansour identity P(k) ^ k == E_k(0) uniquely identifies the true mask."],
        ["10. Why run CanonicalSimon on real IBM QPU?", "4-bit Reduced Elephant's MCX truth-table transpiles to depth 3,144 (757 CZ gates), exceeding NISQ coherence limits. Running CanonicalSimon (depth 14, 4 CZ gates) validates Simon's hardware execution with ~97% fidelity while proving why reversible S-boxes are costly."],
    ]
    story.append(make_table(viva_rows, [145, 367]))

    doc.build(story, canvasmaker=NumberedCanvas)
    print(f"Successfully generated comprehensive PDF: {filename}")


if __name__ == "__main__":
    build_pdf("docs/Quantum_Period_Finding_Elephant_Complete_Guide.pdf")
