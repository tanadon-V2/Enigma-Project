"""Independent student unit tests for the Phase 1 Enigma simulator."""

import unittest

from enigma import (
    ALPHABET,
    REFLECTOR_B,
    ROTOR_SPECS,
    EnigmaMachine,
    Plugboard,
    Reflector,
    Rotor,
    make_machine,
)


class TestEnigmaStudent(unittest.TestCase):
    """Independent tests covering edge cases, validation, and encryption rules."""

    def test_01_plugboard_normalizes_sorts_and_allows_ten_pairs(self):
        board = Plugboard(("dc", "ba"))
        self.assertIsInstance(board.pairs, tuple)
        self.assertEqual(board.pairs, ("AB", "CD"))
        ten_pairs = ("AB", "CD", "EF", "GH", "IJ", "KL", "MN", "OP", "QR", "ST")
        full_board = Plugboard(ten_pairs)
        self.assertEqual(len(full_board.pairs), 10)
        self.assertEqual(full_board.swap(0), 1)
        self.assertEqual(full_board.swap(25), 25)

    def test_02_plugboard_rejects_invalid_pairs(self):
        invalid_configs = [
            ("AB", "BC"),
            ("AA",),
            ("A",),
            ("ABC",),
            ("A1",),
            "AB",
            ("AB", "CD", "EF", "GH", "IJ", "KL", "MN", "OP", "QR", "ST", "UV"),
        ]
        for bad_pairs in invalid_configs:
            with self.subTest(pairs=bad_pairs):
                with self.assertRaises(ValueError):
                    Plugboard(bad_pairs)

    def test_03_rotor_position_validation_wraparound_and_notches(self):
        rotor = Rotor("III", *ROTOR_SPECS["III"], position="v")
        self.assertEqual(rotor.position, "V")
        self.assertTrue(rotor.at_notch)
        rotor.position = "z"
        self.assertEqual(rotor.position, "Z")
        self.assertFalse(rotor.at_notch)
        rotor.advance()
        self.assertEqual(rotor.position, "A")

        for bad_pos in ("?", "", "AB", 123, None):
            with self.subTest(bad_pos=bad_pos):
                with self.assertRaises(ValueError):
                    rotor.position = bad_pos

    def test_04_rotor_forward_and_backward_are_exact_inverses(self):
        for name, (wiring, notch) in ROTOR_SPECS.items():
            rotor = Rotor(name, wiring, notch)
            for pos in ("A", "M", "Z"):
                rotor.position = pos
                for signal in range(26):
                    with self.subTest(rotor=name, position=pos, signal=signal):
                        self.assertEqual(rotor.backward(rotor.forward(signal)), signal)
                        self.assertEqual(rotor.forward(rotor.backward(signal)), signal)

    def test_05_reflector_validation_and_involution(self):
        # Fixed point at A
        with self.assertRaises(ValueError):
            Reflector(ALPHABET)
        # Non-reciprocal 3-cycle (A->B->C->A) followed by pairwise swaps
        non_reciprocal = "BCA" + "EDFGHILKJMONQPSRUTWVYXZ"
        with self.assertRaises(ValueError):
            Reflector(non_reciprocal)

        reflector = Reflector(REFLECTOR_B)
        for signal in range(26):
            mapped = reflector.reflect(signal)
            self.assertNotEqual(mapped, signal)
            self.assertEqual(reflector.reflect(mapped), signal)

    def test_06_machine_duplicate_rotors_and_atomic_set_positions(self):
        r1 = Rotor("I", *ROTOR_SPECS["I"])
        r1_dup = Rotor("I", *ROTOR_SPECS["I"])
        r2 = Rotor("II", *ROTOR_SPECS["II"])
        with self.assertRaises(ValueError):
            EnigmaMachine(r1, r1_dup, r2, Reflector(REFLECTOR_B), Plugboard())

        machine = make_machine(positions="MCK")
        machine.set_positions("adu")
        self.assertEqual(machine.positions, "ADU")
        for bad in ("A?A", "AB", "ABCD", 123):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    machine.set_positions(bad)
                self.assertEqual(machine.positions, "ADU")

    def test_07_double_stepping_and_left_rotor_wraparound(self):
        machine = make_machine(positions="ZDU")
        expected_sequence = ("ZDV", "ZEW", "AFX", "AFY")
        for expected in expected_sequence:
            machine.encipher_letter("A")
            self.assertEqual(machine.positions, expected)

    def test_08_nonletters_ignored_and_state_preserved_across_calls(self):
        machine = make_machine(positions="AAA")
        self.assertEqual(machine.process_text("123 !@#?"), "")
        self.assertEqual(machine.positions, "AAA")

        part1 = machine.process_text("Hello, ")
        self.assertEqual(machine.positions, "AAF")
        part2 = machine.process_text("World! 2026")
        self.assertEqual(part1 + part2, "ILBDAAMTAZ")
        self.assertEqual(machine.positions, "AAK")

    def test_09_fresh_machine_round_trip_vs_reused_machine(self):
        settings = dict(positions="MCK", pairs=("AB", "CD", "EF"), order=("III", "I", "II"))
        plaintext = "ATTACK AT DAWN! 0600"
        sender = make_machine(**settings)
        ciphertext = sender.process_text(plaintext)
        self.assertEqual(ciphertext, make_machine(**settings).process_text("ATTACKATDAWN"))

        receiver = make_machine(**settings)
        self.assertEqual(receiver.process_text(ciphertext), "ATTACKATDAWN")
        # Reusing the advanced sender machine should not decrypt back to plaintext.
        self.assertNotEqual(sender.process_text(ciphertext), "ATTACKATDAWN")

    def test_10_no_letter_encrypts_to_itself(self):
        machine = make_machine(positions="QEV", pairs=("AZ", "BY", "CX"))
        plaintext = "ABCDEFGHIJKLMNOPQRSTUVWXYZ" * 4
        ciphertext = machine.process_text(plaintext)
        self.assertEqual(len(ciphertext), len(plaintext))
        for plain_ch, cipher_ch in zip(plaintext, ciphertext):
            self.assertNotEqual(plain_ch, cipher_ch)

    def test_11_non_ascii_case_expansions_are_not_treated_as_letters(self):
        machine = make_machine(positions="AAA")
        ciphertext_with_non_ascii = machine.process_text("aßb")
        plain_ascii_machine = make_machine(positions="AAA")
        self.assertEqual(ciphertext_with_non_ascii, plain_ascii_machine.process_text("ab"))
        self.assertEqual(machine.positions, "AAC")
        with self.assertRaises(ValueError):
            make_machine(positions="aßa")
        with self.assertRaises(ValueError):
            Plugboard(("aß",))


if __name__ == "__main__":
    unittest.main()
