"""Additional student-authored tests for the Phase 2 cryptanalysis tools."""
import unittest

from bombe_starter_simplified import (
    BombeSimulator,
    CandidateChecker,
    crib_alignments,
)
from enigma_starter_simplified import make_machine


ORDER = ('I', 'II', 'III')
PUBLIC_PLAINTEXT = 'CRYPTOGRAPHYANDCODING'
PUBLIC_CIPHERTEXT = 'ICXMSKDITVZQCTWTMBOYI'


class TestBombeStudent(unittest.TestCase):
    def test_invalid_cribs_are_rejected(self):
        with self.assertRaises(ValueError):
            crib_alignments('ABC', '')
        with self.assertRaises(ValueError):
            BombeSimulator('ABC', '!!!')
        with self.assertRaises(ValueError):
            CandidateChecker('ABC', 'A', 0)

    def test_contradictory_plugboard_hypothesis_is_rejected(self):
        attack = BombeSimulator(PUBLIC_CIPHERTEXT, PUBLIC_PLAINTEXT)
        menu = attack.menu(0)
        with self.assertRaises(ValueError):
            attack.propagate(menu, ORDER, 'ABC', 'C', 'A')

    def test_one_letter_crib_can_leave_multiple_keys(self):
        ciphertext = make_machine(positions='ABC').process_text('HELLOWORLD')
        attack = BombeSimulator(ciphertext, 'H')
        matches = attack.search_no_plugboard(
            orders=[ORDER],
            offsets=[0],
            positions=['ABC', 'AAY'],
        )
        self.assertEqual(
            matches,
            [(ORDER, 'ABC', 0), (ORDER, 'AAY', 0)],
        )


if __name__ == '__main__':
    unittest.main()
