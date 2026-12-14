# Phase 2 results and checks

All intercepts below are synthetic classroom data. Results use the completed Phase 2 implementation and its Phase 1 dependency. Rotor rings are fixed at A; offsets count normalized A–Z letters from zero.

## Case A: disabled plugboard

- The no-self-encryption filter leaves offsets 0, 2, 3, 4, 7, 8, 11, and 13.
- With rotor order I–II–III, searching all 26³ = 17,576 initial windows at offset 0 finds MCK.
- Searching the same window space at all valid offsets returns the same sole match: I–II–III, MCK, offset 0.
- The full intercept decrypts to `WETTERVORHERSAGEFOLGTAMMORGEN`; the crib matches at offset 0.

## Case B: guided plugboard search

- The crib menu has 16 position-labeled edges. E has the highest degree (5), so it is the suggested test letter.
- The guided run checks 3 candidate windows × 26 partner guesses = 78 hypotheses.
- The surviving partial stop uses windows PRA and guess S(E)=N. It infers pairs AT, EN, RS and fixed letters B, C, F, H, L, O, U.
- It checks 13 edges and leaves 3 unresolved, so it is a partial hypothesis rather than proof of a full key.
- CandidateChecker verifies AT, EN, RS as the proposed complete board and decrypts the full intercept to `WETTERVORHERSAGEFOLGTAMMORGEN`.

## Timing and reflection

One run with Python 3.11 on this machine measured 2.62 seconds for offset 0, 2.78 seconds for all valid offsets, and 0.09 seconds for Case B's 78 guided hypotheses. Timings vary with hardware, Python version, and system load.

Verification: Phase 1 public and student unit tests, 20 passed; Phase 1 doctests, 143 passed (65 + 65 + 13). Phase 2 public and student unit tests, 11 passed; Phase 2 doctests, 7 passed. No test failures remained.

The crib filter removes impossible alignments but cannot prove a surviving guess is real. Case A is exhaustive only for the known rotor order, fixed rings, and disabled plugboard. Case B searches only the supplied windows and propagates constraints incompletely; the separate full-key checker validates the proposed complete board for this synthetic intercept.
