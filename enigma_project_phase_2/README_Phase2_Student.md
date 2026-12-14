# Enigma Project Phase 2

Completed Phase 2 implementation and submission materials. The simulator reuses the completed Phase 1 module in this folder; rotor rings remain fixed at A.

## Files

- `bombe_starter_simplified.py` — completed Phase 2 implementation (TODOs 1–7)
- `enigma_starter_simplified.py` — Phase 1 dependency
- `test_bombe_public_simplified.py` — supplied public tests
- `test_bombe_student.py` — three additional tests
- `phase2_intercepts_simplified.txt` — synthetic intercepts and assumptions
- `Enigma_Phase2_Student_Handout_Answered.docx` — handout copy with Parts A–D answers
- `phase2_report.md` — search results, checks, timings, and limitations

## Run the checks

```powershell
python -m doctest -v bombe_starter_simplified.py
python -m unittest -v test_bombe_public_simplified.py test_bombe_student.py
```

The tests use synthetic classroom examples. The guided Bombe stops are partial hypotheses; `CandidateChecker` is used separately to verify a full proposed key.
