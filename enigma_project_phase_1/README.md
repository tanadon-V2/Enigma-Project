# Enigma Simulator — Phase 1

A text-based Python 3.10+ object-oriented simulator of a simplified three-rotor **Enigma I** machine, together with Part A classical cipher implementations and automated tests.

## Files

- `enigma.py` — Completed Enigma I simulator (`Plugboard`, `Rotor`, `Reflector`, `EnigmaMachine`, `make_machine`, and interactive `main()`).
- `Enigma_Project_Student_Handout_Simplified_Answered.docx` — copied handout with requested Parts A–D answers appended.
- `enigma_starter_simplified.py` — Completed starter module kept in sync so the public test suite and Phase 2 work directly.
- `test_enigma_public_simplified.py` — Provided public test suite (9 tests).
- `test_enigma_student.py` — Independent student unit tests (11 tests covering validation, inversion, double-stepping, nonletters, Unicode handling, and round-trip encryption/decryption).
- `classical_ciphers.py` — Part A implementations (`caesar_encrypt`, `caesar_decrypt`, `substitute`, `substitute_decrypt`, `vigenere_encrypt`, `vigenere_decrypt`).
- `written_answers.md` — Written answers and reflections for Parts A–D, with additional testing notes; review the film reflection and personalize it.

## How to Run

Requires Python 3.10+ (standard library only, no external packages).

Run the interactive simulator:

```bash
python enigma.py
```

Run doctests:

```bash
python -m doctest -v enigma.py
python -m doctest -v enigma_starter_simplified.py
python classical_ciphers.py
```

Run automated test suites:

```bash
python -m unittest -v test_enigma_public_simplified.py
python -m unittest -v test_enigma_student.py
```

## Project Limitations and Scope

- **Fixed ring settings**: All rotor ring settings are permanently fixed at `A`; no ring-setting attribute, argument, or CLI prompt is included.
- **Fixed component inventory**: Uses historical Enigma I rotors `I`, `II`, and `III` and `Reflector B` (`UKW-B`) only, with up to 10 disjoint reciprocal plugboard pairs.
- **Text normalization convention**: `process_text()` converts `A-Z` to uppercase and discards spaces, digits, punctuation, and non-ASCII characters without stepping any rotor.
- **Educational scope**: Text-only CLI without a GUI, network layer, or full wartime message-key procedure; intended for learning OOP and historical cryptography, not modern security.
