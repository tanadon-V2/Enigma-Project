# Enigma Project Phase 1 — Written Exercises & Reflections (Draft)

> **Student note:** Review Part C against your own viewing of the film before submitting. These written answers are provided as an appendix; the original handout remains unchanged.

---

## Part A — From Caesar to Vigenère

*(Python implementations for A1–A3 are in `classical_ciphers.py`.)*

### A1. Caesar cipher
- **A1.1 (`HELLO`, shift `3`):**
  - `H (7) -> (7 + 3) mod 26 = 10 -> K`
  - `E (4) -> (4 + 3) mod 26 = 7 -> H`
  - `L (11) -> (11 + 3) mod 26 = 14 -> O`
  - `L (11) -> (11 + 3) mod 26 = 14 -> O`
  - `O (14) -> (14 + 3) mod 26 = 17 -> R`
  - **Ciphertext:** `KHOOR`
- **A1.2:** Verified via `caesar_encrypt("Hello, World!", 26)` in `classical_ciphers.py`, which outputs `'HELLO, WORLD!'`.
- **A1.3:** There are only 25 non-trivial shifts (`1` through `25`), so an attacker can test all possible keys by brute force almost instantly.

### A2. Monoalphabetic substitution
- **A2.1 (`HELLO` with `QWERTYUIOPASDFGHJKLZXCVBNM`):**
  - `H -> I`, `E -> T`, `L -> S`, `L -> S`, `O -> G` -> **`ITSSG`**
- **A2.2:** Implemented as `substitute()` and `substitute_decrypt()` in `classical_ciphers.py`.
- **A2.3:** Repeated letters (such as `LL -> SS`), word boundaries/lengths (if spaces are kept), single-letter frequencies (`E`, `T`, `A`), and common digrams/trigrams (`TH`, `HE`, `THE`) survive because every plaintext letter always maps to the same ciphertext letter.

### A3. Vigenère cipher
- **A3.1 (`HELLO`, key `KEY`, shifts `10, 4, 24, 10, 4`):**
  - `H (7) + 10 = 17 (R)`
  - `E (4) + 4 = 8 (I)`
  - `L (11) + 24 = 35 mod 26 = 9 (J)`
  - `L (11) + 10 = 21 (V)`
  - `O (14) + 4 = 18 (S)`
  - **Ciphertext:** `RIJVS` (decrypting with shifts `-10, -4, -24, -10, -4` recovers `HELLO`).
- **A3.2:** Implemented as `vigenere_encrypt()` and `vigenere_decrypt()` in `classical_ciphers.py`.
- **A3.3:** A short repeating keyword creates a fixed period `L` where letters `L` apart share the same Caesar shift, allowing frequency analysis on each column. A truly random, non-repeating key at least as long as the message (used only once, like a one-time pad) removes periodicity and prevents frequency leakage.

### A4. Compare the three ciphers
- **A4.1:** Lengthening a Vigenère keyword delays when the shifts repeat across positions, but at any single character position the cipher still selects from the same 26 possible Caesar shifts (`0..25`), not a general permutation of the alphabet.

---

## Part B — Enigma Mechanics

### B1. Plugboard and reflector
- **B1.1 (`AB`, `CD`):** `A -> B`, `B -> A`, `C -> D`, `D -> C`, `E -> E`.
- **B1.2 (Reflector B: `YRUHQSLDPXNGOKMIEBFZCWVJAT`):** `A` maps to `Y`; because the reflector is reciprocal, `Y` must map back to `A`.

### B2. Rotor wiring and inverse traversal
- **B2.1 (Rotor I at window `A`, offset `0`):** `forward(A) = E`, `forward(B) = K`, `backward(E) = A`.
- **B2.2 (Rotor I at window `B`, offset `1`):**
  `forward(A) = (wiring[(0 + 1) % 26] - 1) % 26 = (wiring[1] - 1) % 26 = (10 - 1) % 26 = 9 -> J`.

### B3. Rotation, notches, and double-stepping (`I–II–III` starting `ADU`)
| Event | Windows (L-M-R) | Which rotors moved |
|---|---|---|
| Initially | `ADU` | No keypress yet |
| After keypress 1 | `ADV` | Right rotor only (`U -> V`); neither right (`U != V`) nor middle (`D != E`) was at its notch |
| After keypress 2 | `AEW` | Middle (`D -> E`) and right (`V -> W`), because right was at its notch (`V`) |
| After keypress 3 | `BFX` | Left (`A -> B`), middle (`E -> F`), and right (`W -> X`), because middle was at its notch (`E`) |

- **B3.1:** The middle rotor advances on two consecutive keypresses: first when pushed by the right rotor's notch (`ADV -> AEW`), and again on the next keypress when its own notch causes both it and the left rotor to advance (`AEW -> BFX`).
- **B3.2:** An odometer advances the next wheel only when a wheel rolls from `Z` to `A`, never double-steps the middle wheel on consecutive steps, and has no arbitrary letter notches (`Q`, `E`, `V`).

### B4. Encryption versus decryption
- **B4.1:** The plugboard and forward/backward rotor passes form a bijection $f$, and the reflector $R$ maps no contact to itself ($R(y) \neq y$). Output is $f^{-1}(R(f(x)))$. If $f^{-1}(R(f(x))) = x$, applying $f$ gives $R(f(x)) = f(x)$, contradicting $R(y) \neq y$.
- **B4.2:** The cipher permutation changes on every keypress as the rotors step. To apply the exact same sequence of reciprocal permutations during decryption, both sender and receiver must start at identical rotor positions (and rotor order/plugboard).

---

## Part C — Film and History (*The Imitation Game*, 2014)

- **C1 (The problem & Enigma vs. Bombe):** Codebreakers needed to recover daily Enigma key settings (rotor selection/order, starting positions, and plugboard pairs) from intercepted German ciphertext so messages could be decrypted in time to be actionable. An **Enigma** is the electromechanical rotor cipher machine used to encrypt/decrypt messages, whereas a **Bombe** is an electromechanical cryptanalytic device used to test candidate rotor settings rapidly against probable plaintext ("cribs") and rule out impossible configurations.
- **C2 (Cribs & no-self-encryption):** A crib provides known or guessed plaintext aligned against ciphertext. Because Enigma can never encrypt any letter to itself, any crib alignment where a plaintext letter matches the ciphertext letter at the same index is immediately impossible and can be discarded before testing rotor keys.
- **C3 (Alan Turing vs. Polish mathematicians):** The film gives Turing and Bletchley Park a central role, but the work built on the earlier Polish Cipher Bureau breakthrough. Marian Rejewski, Jerzy Różycki, and Henryk Zygalski broke the military Enigma system in 1932. Rejewski and colleagues developed the *bomba kryptologiczna*; Zygalski separately designed perforated sheets that helped determine rotor order. In July 1939, Polish intelligence shared its Enigma results and methods with British and French representatives. (Polish Foreign Intelligence Agency, “Enigma decryption”.)
- **C4 (Broader Allied effort):** Gordon Welchman designed the diagonal board, which used Enigma plugboard reciprocity to reduce false Bombe stops. Joan Clarke was a cryptanalyst in Hut 8. The Bombe was designed by Turing and Welchman and engineered for manufacture with Harold “Doc” Keen and the British Tabulating Machine Company; thousands of WRNS and RAF personnel operated and maintained the machines, alongside analysts and radio intercept staff. The film gives much less attention to this larger team. (The National Museum of Computing, “The Turing-Welchman Bombe” and “Historical Background”.)
- **C5 (Decryption vs. acting on intelligence):** Breaking a message still left translation, traffic analysis, strategic prioritization, and operational security—Allied commanders had to avoid revealing to Germany that Enigma was compromised (routing intelligence through the Ultra system and plausible cover stories).
- **C6 (Two scenes/plot choices fact-checked):**
  1. *Naming the machine "Christopher" and building it mostly alone:* In the film, Turing names his machine "Christopher" and works against hostile colleagues and Commander Denniston. Historically, the machine was called the **Bombe** (building on the Polish *bomba*), was built with engineering teams led by Harold Keen at the British Tabulating Machine Company, and incorporated Gordon Welchman's crucial diagonal board in collaboration with colleagues.
  2. *The spy/blackmail and convoy brother dilemma:* The film depicts Turing discovering Soviet spy John Cairncross in his unit and being blackmailed, and shows the Hut 8 team personally deciding to let a convoy carrying a team member's brother be sunk. Historically, Turing and Cairncross worked in different sections and did not have that interaction, and operational decisions about Ultra intelligence were handled by senior intelligence officers, not by Hut 8 cryptanalysts deciding individual family fates.
- **C7 (Debugging vs. cryptanalysis):** Both rely on formulating explicit hypotheses, tracing invariants/contradictions (such as self-encryption collisions or contradictory plugboard pairs), writing targeted tests to rule out impossible states, and narrowing a huge search space systematically rather than guessing blindly.

### Sources (from handout references)
- Crypto Museum — *Enigma wiring*: https://www.cryptomuseum.com/crypto/enigma/wiring.htm
- D. H. Hamer — *Enigma double-stepping*: https://www.cryptomuseum.com/people/hamer/files/double_stepping.pdf
- NSA National Cryptologic Museum — *Polish Enigma breakthrough*: https://www.nsa.gov/Press-Room/Press-Releases-Statements/Press-Release-View/Article/1632427/nsacss-national-cryptologic-museum-unveils-new-polish-enigma-exhibit/
- The National Museum of Computing — *The Turing-Welchman Bombe*: https://www.tnmoc.org/bombe
- The National Museum of Computing — *Historical Background*: https://www.tnmoc.org/bh-1-bombe-historical-background
- NSA National Cryptologic Museum — *The Imitation Game event*: https://www.nsa.gov/Press-Room/News-Highlights/Article/Article/1626964/the-imitation-game-comes-to-the-national-cryptologic-museum/
- Cornell CS3110 — *Simplified Enigma teaching assignment*: https://www.cs.cornell.edu/courses/cs3110/2015fa/a1/a1.html

---

## Part D — Python OOP Design

- **D1.1:** Returning a mutable `list` from `pairs` lets external code mutate internal state (e.g., `board.pairs.append("ZZ")`) without updating `_mapping` or enforcing the 10-pair/no-overlap invariants. Returning an immutable `tuple` (of sorted two-letter strings) prevents caller mutation.
- **D1.2:** `@property position` validates window updates (`"a"` -> `0`, rejecting invalid characters), while `advance()` encapsulates single-step rotation with wraparound (`% 26`). Exposing raw attributes publicly would allow invalid states such as out-of-range integers or corrupted mappings.
- **D2.1:** `EnigmaMachine` should decide the stepping order because coordinating three rotors requires reading both the right and middle `at_notch` flags simultaneously before moving any rotor; a single `Rotor` should stay decoupled from its neighbors.
- **D2.2:** After processing one letter, only each `Rotor`'s `_position` can change; rotor wirings (`_forward`, `_reverse`), `_notch`, `_name`, `Reflector._mapping`, and `Plugboard._mapping`/`_pairs` remain fixed.
- **D2.3 (Invariants):**
  - `Plugboard`: `_pairs` contains at most 10 disjoint uppercase two-letter pairs and `_mapping` is an involution matching `_pairs` — preserved by `__init__` validation and read-only `pairs`.
  - `Rotor`: `0 <= _position < 26` and `_forward`/`_reverse` are exact 26-element inverse permutations — preserved by `position` setter and `advance()`.
  - `Reflector`: `_mapping` is a 26-element involution with no fixed points (`_mapping[i] != i`) — preserved by `__init__` validation.
  - `EnigmaMachine`: `_left`, `_middle`, `_right` have three distinct rotor names — preserved by `__init__` validation and atomic `set_positions()`.

---

## Part E — Testing Reasoning

- **E2.1:** Encrypting advances the machine's rotors. Calling `process_text()` again on the same machine starts from the advanced ending positions rather than the original starting positions, so decryption would fail.
- **E2.2:** Any bug that preserves overall symmetry/reciprocity at each step—such as wrong rotor wiring or order, forgetting rotor stepping altogether, wrong offset sign (`- offset` vs `+ offset`), skipping the plugboard, or using an arbitrary reciprocal reflector other than Reflector B—can still pass a round-trip test while failing the historical vector `AAAAA -> BDZGO`.
