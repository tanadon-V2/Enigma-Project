"""Completed simplified three-rotor Enigma I simulator for Phase 1.

All rotor ring settings are fixed at A; this implementation intentionally
has no ring-setting controls. Only Python 3.10+ and the standard library are needed.

How to use the examples in these docstrings
--------------------------------------------
A line beginning with ``>>>`` is a *doctest*: an example of what the completed
code should do. It is a specification and a small executable test, not a hint
that reveals the implementation. For example, ``swap(0) == 1`` means that an
input A (index 0) is connected to B (index 1).

After completing TODOs, run the examples with:

    python -m doctest -v enigma_starter_simplified.py

Run the more thorough public tests with:

    python -m unittest -v test_enigma_public_simplified.py

The implementation is complete. The doctests and unit tests should pass.
"""

ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
ROTOR_SPECS = {
    "I": ("EKMFLGDQVZNTOWYHXUSPAIBRCJ", "Q"),
    "II": ("AJDKSIRUXBLHWTMCQGZNPYFVOE", "E"),
    "III": ("BDFHJLCPRTXVZNYEIWGAKMUSQO", "V"),
}
REFLECTOR_B = "YRUHQSLDPXNGOKMIEBFZCWVJAT"


def _index(letter):
    """Return the zero-based index of one uppercase letter A-Z.

    Args:
        letter: Exactly one uppercase ASCII letter, such as ``"C"``.

    Returns:
        An integer from 0 (A) through 25 (Z).

    Raises:
        ValueError: If the argument is not exactly one uppercase A-Z letter.

    Examples (provided implementation: these should pass immediately):
        >>> _index("A")
        0
        >>> _index("Z")
        25
        >>> _index("a")
        Traceback (most recent call last):
        ...
        ValueError: Expected one uppercase letter A-Z
    """
    if not isinstance(letter, str) or len(letter) != 1 or letter not in ALPHABET:
        raise ValueError("Expected one uppercase letter A-Z")
    return ord(letter) - ord("A")


def _uppercase_ascii_letter(letter):
    """Uppercase one ASCII letter; reject Unicode case expansions."""
    if (not isinstance(letter, str) or len(letter) != 1
            or not ("A" <= letter <= "Z" or "a" <= letter <= "z")):
        raise ValueError("Expected one uppercase letter A-Z")
    return letter.upper()


def _permutation(wiring):
    """Validate a wiring string and convert it to a permutation of 0..25.

    The character at index 0 tells us where input A is connected, and so on.
    A valid rotor wiring contains every letter A-Z *exactly once*.

    Args:
        wiring: A 26-character permutation of uppercase A-Z.

    Returns:
        An immutable tuple of 26 zero-based output indices.

    Raises:
        ValueError: If any letter is missing, repeated, or invalid.

    Examples (provided implementation):
        >>> _permutation(ALPHABET)[:4]
        (0, 1, 2, 3)
        >>> _permutation(ROTOR_SPECS["I"][0])[:3]
        (4, 10, 12)
        >>> _permutation("A" * 26)
        Traceback (most recent call last):
        ...
        ValueError: Wiring must be a permutation of A-Z
    """
    if not isinstance(wiring, str) or len(wiring) != 26 or set(wiring) != set(ALPHABET):
        raise ValueError("Wiring must be a permutation of A-Z")
    return tuple(_index(letter) for letter in wiring)


def _validate_signal(signal):
    """Ensure a contact signal is an integer index in 0..25."""
    if isinstance(signal, bool) or not isinstance(signal, int) or not 0 <= signal < 26:
        raise ValueError("Signal index must be an integer from 0 to 25")
    return signal


class Plugboard:
    """Optional swaps at both ends of the Enigma electrical signal path.

    Each letter can appear in at most one pair. Unpaired letters map to
    themselves. ``swap`` accepts indices 0..25 rather than letters.

    The plugboard is *reciprocal*: if A swaps with B, B swaps with A.
    """

    def __init__(self, pairs=()):
        """Configure up to 10 nonoverlapping, unordered letter pairs.

        Args:
            pairs: Iterable of two-letter strings, e.g. ``("AB", "CD")``.
                   Treat pairs case-insensitively; normalize them to A-Z.

        Raises:
            ValueError: If a pair is malformed, repeats a letter, connects
                        a letter to itself, or exceeds the 10-pair limit.

        Examples:
            >>> board = Plugboard(("ba", "dc"))
            >>> board.pairs
            ('AB', 'CD')
            >>> Plugboard(("AB", "BC"))
            Traceback (most recent call last):
            ...
            ValueError: Plugboard letters must be distinct and unused
        """
        if isinstance(pairs, (str, bytes)):
            raise ValueError("Plugboard pairs must be an iterable of two-letter strings")
        used = set()
        normalized_pairs = []
        mapping = list(range(26))
        for pair in pairs:
            if len(normalized_pairs) >= 10:
                raise ValueError("Plugboard supports at most 10 pairs")
            if not isinstance(pair, str) or len(pair) != 2:
                raise ValueError("Each plugboard pair must be a two-letter string")
            pair_upper = "".join(_uppercase_ascii_letter(ch) for ch in pair)
            a, b = pair_upper[0], pair_upper[1]
            idx_a, idx_b = _index(a), _index(b)
            if a == b or a in used or b in used:
                raise ValueError("Plugboard letters must be distinct and unused")
            used.add(a)
            used.add(b)
            normalized_pairs.append(a + b if a < b else b + a)
            mapping[idx_a] = idx_b
            mapping[idx_b] = idx_a
        self._pairs = tuple(sorted(normalized_pairs))
        self._mapping = tuple(mapping)

    @property
    def pairs(self):
        """Return the configured pairs as a sorted, immutable tuple.

        Each two-letter pair is also in alphabetical order. The caller
        should not be able to change the plugboard by changing this result.

        Examples:
            >>> Plugboard(("DC", "BA")).pairs
            ('AB', 'CD')
            >>> Plugboard().pairs
            ()
        """
        return self._pairs

    def swap(self, signal):
        """Map one contact index (0..25) through the plugboard.

        Args:
            signal: Integer contact index; A=0, B=1, C=2, etc.

        Returns:
            The connected contact index. Unplugged contacts remain unchanged.

        Examples:
            >>> board = Plugboard(("AB",))
            >>> (board.swap(0), board.swap(1), board.swap(2))
            (1, 0, 2)
        """
        return self._mapping[_validate_signal(signal)]


class Rotor:
    """A wired substitution permutation that rotates between keypresses.

    ``position`` is a visible A-Z window letter and is the only rotor offset
    in this simplified model (ring settings are fixed at A). The stored
    forward and reverse wirings are *fixed*; rotation changes contact alignment.

    The ``notch`` is a turnover window letter, NOT a wiring character.
    """

    def __init__(self, name, wiring, notch, position="A"):
        """Create a rotor and compute the inverse permutation once.

        Args:
            name: Rotor identifier, e.g. ``"I"``.
            wiring: 26-letter fixed wiring permutation.
            notch: Window letter that triggers turnover, e.g. ``"Q"``.
            position: Starting visible window letter (default A).

        The position setter is used here to validate the initial position.

        Example:
            >>> rotor = Rotor("I", ROTOR_SPECS["I"][0], "Q", "D")
            >>> (rotor.name, rotor.position)
            ('I', 'D')
        """
        self._name = name
        self._forward = _permutation(wiring)
        inverse = [0] * 26
        for i, output in enumerate(self._forward):
            inverse[output] = i
        self._reverse = tuple(inverse)
        self._notch = _index(notch)
        self._position = 0
        self.position = position  # Calls the validating position setter.

    @property
    def name(self):
        """Read-only identifier of this rotor (e.g. I, II, or III).

        >>> Rotor("I", ROTOR_SPECS["I"][0], "Q").name
        'I'
        """
        return self._name

    @property
    def position(self):
        """Visible A-Z window letter; changing it changes the wiring offset.

        Examples:
            >>> rotor = Rotor("I", ROTOR_SPECS["I"][0], "Q", "b")
            >>> rotor.position
            'B'
            >>> rotor.position = "Z"
            >>> rotor.position
            'Z'
            >>> rotor.position = "?"
            Traceback (most recent call last):
            ...
            ValueError: Expected one uppercase letter A-Z
        """
        return ALPHABET[self._position]

    @position.setter
    def position(self, letter):
        """Set the window letter, accepting upper/lowercase input.

        Convert a valid letter to its integer index and store it in
        ``self._position``. Reject invalid inputs with ValueError.
        """
        self._position = _index(_uppercase_ascii_letter(letter))

    @property
    def at_notch(self):
        """Whether the current window letter equals the turnover letter.

        Example: Rotor I has its notch at Q.
            >>> rotor = Rotor("I", ROTOR_SPECS["I"][0], "Q", "Q")
            >>> rotor.at_notch
            True
            >>> rotor.advance()
            >>> rotor.at_notch
            False
        """
        return self._position == self._notch

    def advance(self):
        """Rotate the window one letter forward (Z wraps around to A).

        This method does NOT inspect neighbors or decide *which* rotor moves;
        the EnigmaMachine controls that separately.

        Example:
            >>> rotor = Rotor("I", ROTOR_SPECS["I"][0], "Q", "Z")
            >>> rotor.advance()
            >>> rotor.position
            'A'
        """
        self._position = (self._position + 1) % 26

    def _traverse(self, wiring_table, signal):
        """Apply a rotor permutation table accounting for current window offset."""
        contact = _validate_signal(signal)
        offset = self._position
        return (wiring_table[(contact + offset) % 26] - offset) % 26

    def forward(self, signal):
        """Traverse rotor wiring on the forward (right-to-left) trip.

        Args:
            signal: Integer contact index from 0 to 25.

        Returns:
            Integer output contact index, accounting for current position.

        Remember: the ring is A, so ``offset = self._position``.
        Do not advance the rotor here; ``EnigmaMachine`` does that first.

        Examples using Rotor I (A=0, E=4, J=9):
            >>> rotor = Rotor("I", ROTOR_SPECS["I"][0], "Q", "A")
            >>> rotor.forward(0)  # A -> E at window A
            4
            >>> rotor.position = "B"
            >>> rotor.forward(0)  # A -> J at window B
            9
        """
        return self._traverse(self._forward, signal)

    def backward(self, signal):
        """Traverse the same wires in reverse (left-to-right) direction.

        Use the inverse permutation, not ``self._forward``. The rotor does
        not move as the signal passes back through it.

        Examples using Rotor I:
            >>> rotor = Rotor("I", ROTOR_SPECS["I"][0], "Q", "A")
            >>> rotor.backward(4)  # E -> A at window A
            0
            >>> rotor.position = "B"
            >>> rotor.backward(rotor.forward(0))
            0
        """
        return self._traverse(self._reverse, signal)


class Reflector:
    """A fixed reflector whose contacts are connected in disjoint pairs.

    The reflector is an *involution*: reflecting twice yields the original
    contact. Unlike a rotor, it never steps and has no position setting.
    """

    def __init__(self, wiring):
        """Validate the reflector's fixed 26-letter reciprocal wiring.

        Every contact must connect to a *different* contact, and
        ``mapping[mapping[i]] == i`` for every i.

        Examples:
            >>> reflector = Reflector(REFLECTOR_B)
            >>> reflector.reflect(0)  # A -> Y (index 24)
            24
            >>> Reflector(ALPHABET)  # Invalid: contacts map to themselves
            Traceback (most recent call last):
            ...
            ValueError: Reflector must pair different contacts reciprocally
        """
        mapping = _permutation(wiring)
        for i, paired in enumerate(mapping):
            if paired == i or mapping[paired] != i:
                raise ValueError("Reflector must pair different contacts reciprocally")
        self._mapping = mapping

    def reflect(self, signal):
        """Return the contact paired with the integer ``signal`` index.

        There is no separate backward operation: the mapping is reciprocal.

        Examples:
            >>> reflector = Reflector(REFLECTOR_B)
            >>> (reflector.reflect(0), reflector.reflect(24))
            (24, 0)
        """
        return self._mapping[_validate_signal(signal)]


class EnigmaMachine:
    """Combine three rotors, a reflector, and a plugboard into one machine.

    This is *composition*: EnigmaMachine delegates individual substitutions
    to its component objects and owns the overall stepping/signal sequence.
    All three rotors have fixed ring setting A.
    """

    def __init__(self, left, middle, right, reflector, plugboard):
        """Store machine parts in left-middle-right order.

        Args:
            left, middle, right: Three Rotor objects of distinct types.
            reflector: A Reflector object.
            plugboard: A Plugboard object.

        Raises:
            ValueError: If the same rotor type is installed twice.

        Example:
            >>> machine = make_machine(positions="ADU")
            >>> machine.positions
            'ADU'
        """
        if len({left.name, middle.name, right.name}) != 3:
            raise ValueError("Rotors must have distinct names")
        self._left = left
        self._middle = middle
        self._right = right
        self._reflector = reflector
        self._plugboard = plugboard

    @property
    def positions(self):
        """Read-only string of the three visible windows: left-middle-right.

        Example:
            >>> make_machine(positions="BFX").positions
            'BFX'
        """
        return f"{self._left.position}{self._middle.position}{self._right.position}"

    def set_positions(self, letters):
        """Reset all rotor windows to the three letters supplied.

        Convert lowercase to uppercase and validate *all* characters before
        changing any rotor, so a bad input cannot leave a partial update.

        Examples:
            >>> machine = make_machine()
            >>> machine.set_positions("adu")
            >>> machine.positions
            'ADU'
            >>> machine.set_positions("A?A")
            Traceback (most recent call last):
            ...
            ValueError: Expected one uppercase letter A-Z
            >>> machine.positions  # Invalid input must not change positions.
            'ADU'
        """
        if not isinstance(letters, str) or len(letters) != 3:
            raise ValueError("Starting windows must be three letters")
        normalized = "".join(_uppercase_ascii_letter(letter) for letter in letters)
        self._left.position = normalized[0]
        self._middle.position = normalized[1]
        self._right.position = normalized[2]

    def _step_rotors(self):
        """Advance rotors before encrypting a letter, including double-step.

        IMPORTANT: Read the right and middle at_notch flags *before* moving
        ANY rotor. Then apply these rules:

        * Right advances on every keypress.
        * Middle advances if right OR middle was at its notch.
        * Left advances if middle was at its notch.

        Double-step trace (rotors I-II-III, starting ADU):
            >>> machine = make_machine(positions="ADU")
            >>> machine._step_rotors(); machine.positions
            'ADV'
            >>> machine._step_rotors(); machine.positions
            'AEW'
            >>> machine._step_rotors(); machine.positions
            'BFX'
        """
        middle_at_notch = self._middle.at_notch
        right_at_notch = self._right.at_notch
        if middle_at_notch:
            self._left.advance()
        if right_at_notch or middle_at_notch:
            self._middle.advance()
        self._right.advance()

    def encipher_letter(self, letter):
        """Encrypt one A-Z letter; uppercase input is not required.

        First advance rotors. Then trace the integer signal through:

            plugboard -> right/middle/left forward -> reflector
                      -> left/middle/right backward -> plugboard

        Finally, turn the resulting integer back into an uppercase letter.
        Do not use ``process_text`` here; that method uses this one.

        Example (I-II-III, reflector B, no plugboard, starting AAA):
            >>> machine = make_machine()
            >>> machine.encipher_letter("a")
            'B'
            >>> machine.positions  # Stepping happened first: AAA -> AAB.
            'AAB'
        """
        if not isinstance(letter, str):
            raise ValueError("Expected one uppercase letter A-Z")
        signal = _index(_uppercase_ascii_letter(letter))
        self._step_rotors()
        signal = self._plugboard.swap(signal)
        for rotor in (self._right, self._middle, self._left):
            signal = rotor.forward(signal)
        signal = self._reflector.reflect(signal)
        for rotor in (self._left, self._middle, self._right):
            signal = rotor.backward(signal)
        signal = self._plugboard.swap(signal)
        return ALPHABET[signal]

    def process_text(self, message):
        """Encrypt a full message and return uppercase letters only.

        Ignore spaces, punctuation, and digits; do not advance a rotor for
        ignored characters. Preserve the rotor state between calls.

        Args:
            message: String containing letters and optional other characters.

        Returns:
            An uppercase A-Z ciphertext string.

        Examples using the standard starting configuration:
            >>> make_machine().process_text("AAAAA")
            'BDZGO'
            >>> make_machine().process_text("HELLO WORLD!")
            'ILBDAAMTAZ'
            >>> machine = make_machine()
            >>> machine.process_text("! 123")
            ''
            >>> machine.positions  # No letters: no stepping.
            'AAA'
        """
        if not isinstance(message, str):
            raise ValueError("Message must be a string")
        ciphertext = []
        for original in message:
            if "A" <= original <= "Z":
                ch = original
            elif "a" <= original <= "z":
                ch = original.upper()
            else:
                continue
            ciphertext.append(self.encipher_letter(ch))
        return "".join(ciphertext)


def make_machine(positions="AAA", pairs=(), order=("I", "II", "III")):
    """Create a configured machine from historical I/II/III rotor wirings.

    Provided for students; the rotor and component classes do the actual work.

    Args:
        positions: Three starting window letters in left-middle-right order.
        pairs: Plugboard letter pairs, e.g. ``("AB", "CD")``.
        order: Three distinct rotor names, from left to right.

    Examples:
        >>> machine = make_machine("ADU", order=("I", "II", "III"))
        >>> machine.positions
        'ADU'
        >>> machine = make_machine(positions="aaa", pairs=("AB",))
        >>> machine.positions
        'AAA'
    """
    if not isinstance(order, (tuple, list)) or len(order) != 3 or len(set(order)) != 3:
        raise ValueError("Order must specify three distinct rotor names")
    if not isinstance(positions, str) or len(positions) != 3:
        raise ValueError("Starting windows must be three letters")
    positions = "".join(_uppercase_ascii_letter(letter) for letter in positions)
    rotors = []
    for name, letter in zip(order, positions):
        if name not in ROTOR_SPECS:
            raise ValueError(f"Unknown rotor: {name}")
        wiring, notch = ROTOR_SPECS[name]
        rotors.append(Rotor(name, wiring, notch, position=letter))
    return EnigmaMachine(*rotors, Reflector(REFLECTOR_B), Plugboard(pairs))


def main():
    """Run the interactive console demonstration.

    This routine uses ``input()``, so it intentionally has no doctest.
    Use ``python enigma_starter_simplified.py`` for the interactive version.
    """
    print("Enigma I text simulator (simplified: all rings fixed at A)")
    positions = input("Starting windows [AAA]: ").strip().upper() or "AAA"
    pairs = input("Plugboard pairs (e.g. AB CD): ").strip().upper().split()
    try:
        machine = make_machine(positions=positions, pairs=pairs)
        message = input("Message: ")
        print("Output:", machine.process_text(message))
        print("Final windows:", machine.positions)
    except ValueError as error:
        print("Invalid configuration:", error)


if __name__ == "__main__":
    main()

