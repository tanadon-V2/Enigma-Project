"""Phase 2 STUDENT STARTER: simplified, Bombe-inspired Enigma cryptanalysis.

Uses the historical Enigma I rotor wirings and Phase 1's *simplified* model:
all rings fixed at A, three rotors I/II/III, Reflector B, correct double-stepping.

Important historical distinction: this is a SOFTWARE TEACHING MODEL, not an
accurate electrical/emulation model of a Turing-Welchman Bombe. In particular
its full-stepping rotor core and partial plugboard propagation are pedagogical
choices. A returned stop is a HYPOTHESIS, not a proven complete Enigma key.

Complete TODOs 1-7. This depends on your COMPLETED Phase 1 starter module.

Run public tests:
    python -m unittest -v test_bombe_public_simplified.py

Examples in docstrings describe expected results and may fail until TODOs
have been completed. Python 3.10+; standard library only.
"""
from __future__ import annotations

from collections import Counter
from itertools import permutations, product

from enigma_starter_simplified import (
    ALPHABET, ROTOR_SPECS, REFLECTOR_B,
    Rotor, Reflector, make_machine,
)


def normalize(text: str) -> str:
    """Keep ASCII A-Z only and uppercase ASCII lowercase letters.

    >>> normalize('Weather report: 06:30!')
    'WEATHERREPORT'
    >>> normalize('Straße')
    'STRAE'
    """
    if not isinstance(text, str):
        raise ValueError('Expected text')
    return ''.join(c.upper() if 'a' <= c <= 'z' else c
                   for c in text if 'A' <= c <= 'Z' or 'a' <= c <= 'z')


def _letter(value: str, label: str = 'letter') -> str:
    """Validate one ASCII A-Z letter, accepting lowercase."""
    if (not isinstance(value, str) or len(value) != 1
            or not ('A' <= value <= 'Z' or 'a' <= value <= 'z')):
        raise ValueError(f'Expected one ASCII A-Z {label}')
    return value.upper()


def _positions(value: str) -> str:
    """Validate three initial rotor windows, accepting lowercase."""
    if not isinstance(value, str) or len(value) != 3:
        raise ValueError('Positions must be three ASCII A-Z letters')
    return ''.join(_letter(c, 'position') for c in value)


def _order(value) -> tuple[str, str, str]:
    """Validate one left-middle-right permutation of rotor I, II and III."""
    if not isinstance(value, (tuple, list)) or len(value) != 3:
        raise ValueError('Order must contain three distinct rotor names')
    result = tuple(value)
    if (any(not isinstance(name, str) or name not in ROTOR_SPECS for name in result)
            or len(set(result)) != 3):
        raise ValueError('Order must contain three distinct rotor names')
    return result


def _orders_arg(orders):
    """Return a stable list of validated rotor orders."""
    if orders is None:
        candidates = list(permutations(ROTOR_SPECS))
    elif isinstance(orders, str):
        raise ValueError('Orders must be an iterable of rotor orders')
    elif (isinstance(orders, (tuple, list)) and len(orders) == 3
          and all(isinstance(item, str) for item in orders)):
        candidates = [orders]
    else:
        try:
            candidates = list(orders)
        except TypeError as exc:
            raise ValueError('Orders must be an iterable of rotor orders') from exc

    result = []
    seen = set()
    for candidate in candidates:
        checked = _order(candidate)
        if checked not in seen:
            result.append(checked)
            seen.add(checked)
    return result


def crib_alignments(ciphertext: str, crib: str) -> list[int]:
    """Return zero-based offsets without an Enigma self-encryption collision.

    >>> crib_alignments('QAXD', 'AB')
    [0, 2]
    >>> crib_alignments('AXYZ', 'A')
    [1, 2, 3]
    >>> crib_alignments('ABC', 'LONGER')
    []
    """
    cipher = normalize(ciphertext)
    plain = normalize(crib)
    if not plain:
        raise ValueError('Crib must contain letters')
    if len(plain) > len(cipher):
        return []
    return [
        offset
        for offset in range(len(cipher) - len(plain) + 1)
        if all(p != c for p, c in zip(plain, cipher[offset:offset + len(plain)]))
    ]


class CribMenu:
    """An aligned crib stored as immutable, position-labeled letter edges.

    >>> m = CribMenu('QAZB', 'HI', 1)
    >>> m.edges
    ((1, 'H', 'A'), (2, 'I', 'Z'))
    """
    def __init__(self, ciphertext: str, crib: str, offset: int):
        self._ciphertext = normalize(ciphertext)
        self._crib = normalize(crib)
        if not self._crib:
            raise ValueError('Crib must contain letters')
        if (isinstance(offset, bool) or not isinstance(offset, int)
                or offset not in crib_alignments(self._ciphertext, self._crib)):
            raise ValueError('Offset out of bounds or self-encryption collision')
        self._offset = offset
        self._edges = tuple(
            (offset + j, p, c)
            for j, (p, c) in enumerate(
                zip(self._crib,
                    self._ciphertext[offset:offset + len(self._crib)])
            )
        )

    @property
    def offset(self) -> int:
        return self._offset

    @property
    def edges(self) -> tuple[tuple[int, str, str], ...]:
        return self._edges

    @property
    def crib(self) -> str:
        return self._crib

    def degrees(self) -> dict[str, int]:
        """Count incident menu edges for each occurring letter."""
        counts = Counter()
        for _, plain, cipher in self._edges:
            counts[plain] += 1
            counts[cipher] += 1
        return {letter: counts[letter] for letter in sorted(counts)}

    def suggested_test_letter(self) -> str:
        """Choose the highest-degree letter, breaking ties alphabetically."""
        counts = self.degrees()
        if not counts:
            raise ValueError('Crib menu has no edges')
        return min(counts, key=lambda letter: (-counts[letter], letter))


def _core_tables(order: tuple[str, str, str], positions: str, last_index: int) -> list[tuple[int, ...]]:
    """Compute electrical core permutation for *every* absolute message index.

    No plugboard. Rotor stepping occurs once BEFORE each table is sampled.
    It reuses Phase 1's public Rotor interface, not private machine fields.
    """
    # TODO 4: Construct three Phase 1 Rotor objects and a Reflector.
    # For i in range(last_index + 1):
    #   * check notch states BEFORE movement
    #   * advance the necessary rotors
    #   * for every contact x=0..25, calculate rotor-only transformation
    #     R_i(x) using forward rotor trip, reflector, backward rotor trip
    # Return a list of length last_index+1, each a tuple of 26 indices.
    raise NotImplementedError('TODO 4: _core_tables')


def _assign(mapping: dict[str, str], a: str, b: str) -> bool:
    """Try to extend an involution with a <-> b; raise on contradiction."""
    if mapping.get(a, b) != b or mapping.get(b, a) != a:
        raise ValueError('Contradictory plugboard assignment')
    changed = (a not in mapping or b not in mapping)
    mapping[a] = b
    mapping[b] = a
    return changed


def _pair_count(mapping: dict[str, str]) -> int:
    return sum(a < b for a, b in mapping.items())


class BombeSimulator:
    """Search rotor settings and propagate crib-derived plugboard constraints.

    Core search is exhaustive only when the plugboard is disabled. The
    Bombe-inspired method tests ONE guessed plugboard partner for a letter in
    the menu and propagates deductions; it does NOT search every still-unknown
    plugboard connection. Therefore 'stops' are *partial* hypotheses.
    """
    def __init__(self, ciphertext: str, crib: str):
        self._ciphertext = normalize(ciphertext)
        self._crib = normalize(crib)
        if not self._crib:
            raise ValueError('Crib must contain at least one letter')

    @property
    def ciphertext(self) -> str:
        return self._ciphertext

    @property
    def crib(self) -> str:
        return self._crib

    def alignments(self) -> list[int]:
        return crib_alignments(self._ciphertext, self._crib)

    def menu(self, offset: int) -> CribMenu:
        return CribMenu(self._ciphertext, self._crib, offset)

    def search_no_plugboard(self, orders=None, offsets=None, positions=None
                            ) -> list[tuple[tuple[str, str, str], str, int]]:
        """Return all exact crib matches in the requested search space.

        Each fresh machine decrypts from message index zero, so rotor stepping
        before the crib offset is included. With no arguments this explores
        all six rotor orders, all 26^3 windows and every valid alignment.
        """
        candidate_orders = _orders_arg(orders)
        valid_offsets = self.alignments()
        if offsets is None:
            candidate_offsets = valid_offsets
        else:
            if isinstance(offsets, (str, bytes)):
                raise ValueError('Offsets must be an iterable of integers')
            try:
                requested = list(offsets)
            except TypeError as exc:
                raise ValueError('Offsets must be an iterable of integers') from exc
            if any(isinstance(item, bool) or not isinstance(item, int)
                   for item in requested):
                raise ValueError('Offsets must be integers')
            candidate_offsets = [item for item in requested if item in valid_offsets]
            candidate_offsets = list(dict.fromkeys(candidate_offsets))

        if positions is None:
            candidate_positions = [
                ''.join(letters) for letters in product(ALPHABET, repeat=3)
            ]
        elif isinstance(positions, str):
            candidate_positions = [_positions(positions)]
        else:
            try:
                candidate_positions = [_positions(item) for item in positions]
            except TypeError as exc:
                raise ValueError('Positions must be an iterable of three-letter windows') from exc
        if isinstance(candidate_positions, list):
            candidate_positions = list(dict.fromkeys(candidate_positions))

        matches = []
        for rotor_order in candidate_orders:
            seen_positions = set()
            for windows in candidate_positions:
                if windows in seen_positions:
                    continue
                seen_positions.add(windows)
                machine = make_machine(
                    positions=windows, order=rotor_order, pairs=()
                )
                decoded = machine.process_text(self._ciphertext)
                for offset in candidate_offsets:
                    end = offset + len(self._crib)
                    if decoded[offset:end] == self._crib:
                        matches.append((rotor_order, windows, offset))
        return matches

    def propagate(self, menu: CribMenu, order: tuple[str, str, str], positions: str,
                  test_letter: str, guessed_partner: str, max_pairs: int = 10) -> dict:
        """Propagate one hypothesis S(test_letter)=guessed_partner across menu edges.

        At index i, S(C_i) = R_i(S(P_i)). A deduced S(x)=y *also* requires
        S(y)=x (reciprocal plugboard). Return partial mapping and checked-edge
        counts; raise ValueError for contradiction or too many pairs.

        An unvisited edge remains UNCHECKED; a success is a *possible* stop,
        not proof that a complete plugboard consistent with the crib exists.
        """
        # TODO 5: Build rotor-only permutation tables with _core_tables.
        # Let S be the unknown reciprocal plugboard, R_i the rotor+reflector
        # core at absolute index i: S(C_i) = R_i(S(P_i)).
        # Begin with S(test_letter)=guessed_partner and its reciprocal.
        # Propagate until nothing new is learned. Contradictions must raise
        # ValueError. Reject > max_pairs nontrivial swaps.
        # Return partial mapping, pair list, fixed letters, and counts of
        # checked / unresolved menu edges (see instructor specification).
        raise NotImplementedError('TODO 5: BombeSimulator.propagate')

    def run_menu(self, menu: CribMenu, order: tuple[str, str, str],
                 positions_to_try, test_letter: str | None = None,
                 partners: str = ALPHABET, max_pairs: int = 10) -> list[dict]:
        """Generate partial Bombe-inspired stops for the supplied rotor candidates.

        Recommended initial exercise: supply 2-5 possible initial windows, NOT
        all 17,576. The optional partner list enables a classroom hypothesis.
        """
        # TODO 6: For each candidate starting window and each hypothesized
        # partner, call propagate(). Discard contradictions and report all
        # surviving partial hypotheses. Never claim they are complete keys.
        raise NotImplementedError('TODO 6: BombeSimulator.run_menu')


class CandidateChecker:
    """Verify FULL candidate configurations using the completed Phase 1 Enigma.

    A Bombe stop usually has only PARTIAL plugboard wiring; this checker
    requires a full hypothesized set of pairs before a conclusive crib test.
    """
    def __init__(self, ciphertext: str, crib: str, offset: int):
        self.menu = CribMenu(ciphertext, crib, offset)
        self._ciphertext = normalize(ciphertext)

    def check(self, order: tuple[str, str, str], positions: str, pairs=()) -> dict:
        # TODO 7: Build a fresh completed Phase 1 machine with ALL proposed
        # plugboard pairs, decrypt the ciphertext, and check its crib slice.
        # Return a dict matching the documented instructor interface.
        raise NotImplementedError('TODO 7: CandidateChecker.check')


def main():
    """Run the classroom exercise after completing the TODO methods."""
    ciphertext = 'CLLRHUOGSYSDBJNMEBPBEVSGHYBSB'
    attack = BombeSimulator(ciphertext, 'WETTERVORHERSAGE')
    print('Phase 2 classroom intercept (synthetic data)')
    print('Ciphertext:', ciphertext)
    print('Plausible alignments:', attack.alignments())
    print('Use search_no_plugboard to recover all matching rotor positions.')


if __name__ == '__main__':
    main()
