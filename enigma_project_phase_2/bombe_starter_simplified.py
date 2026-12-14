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
    Rotor, Reflector, Plugboard, make_machine,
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


def _core_tables(order: tuple[str, str, str], positions: str,
                 last_index: int) -> list[tuple[int, ...]]:
    """Compute rotor-only involution R_i for every absolute message index."""
    rotor_order = _order(order)
    windows = _positions(positions)
    if isinstance(last_index, bool) or not isinstance(last_index, int) or last_index < 0:
        raise ValueError('last_index must be a non-negative integer')

    rotors = []
    for name, window in zip(rotor_order, windows):
        wiring, notch = ROTOR_SPECS[name]
        rotors.append(Rotor(name, wiring, notch, position=window))
    reflector = Reflector(REFLECTOR_B)

    tables = []
    for _ in range(last_index + 1):
        # Enigma steps before the electrical path. Read both notches first.
        middle_at_notch = rotors[1].at_notch
        right_at_notch = rotors[2].at_notch
        if middle_at_notch:
            rotors[0].advance()
        if right_at_notch or middle_at_notch:
            rotors[1].advance()
        rotors[2].advance()

        table = []
        for contact in range(26):
            signal = contact
            for rotor in reversed(rotors):
                signal = rotor.forward(signal)
            signal = reflector.reflect(signal)
            for rotor in rotors:
                signal = rotor.backward(signal)
            table.append(signal)
        tables.append(tuple(table))
    return tables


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

    def propagate(self, menu: CribMenu, order: tuple[str, str, str],
                  positions: str, test_letter: str, guessed_partner: str,
                  max_pairs: int = 10) -> dict:
        """Propagate one guessed reciprocal plugboard connection through a menu.

        Returns the partial mapping, nontrivial pairs, fixed letters, and counts
        of checked and unresolved menu edges. A stop is only a partial
        hypothesis; it is not a complete key.
        """
        if not isinstance(menu, CribMenu):
            raise ValueError('menu must be a CribMenu')
        rotor_order = _order(order)
        windows = _positions(positions)
        test_letter = _letter(test_letter, 'test letter')
        guessed_partner = _letter(guessed_partner, 'guessed partner')
        if (isinstance(max_pairs, bool) or not isinstance(max_pairs, int)
                or max_pairs < 0):
            raise ValueError('max_pairs must be a non-negative integer')

        last_index = max(index for index, _, _ in menu.edges)
        tables = _core_tables(rotor_order, windows, last_index)
        mapping: dict[str, str] = {}
        _assign(mapping, test_letter, guessed_partner)
        if _pair_count(mapping) > max_pairs:
            raise ValueError('Too many plugboard pairs')

        changed = True
        while changed:
            changed = False
            for index, plain, cipher in menu.edges:
                core = tables[index]
                if plain in mapping:
                    plain_after_board = ord(mapping[plain]) - ord('A')
                    inferred_cipher = ALPHABET[core[plain_after_board]]
                    changed |= _assign(mapping, cipher, inferred_cipher)
                if cipher in mapping:
                    cipher_after_board = ord(mapping[cipher]) - ord('A')
                    inferred_plain = ALPHABET[core[cipher_after_board]]
                    changed |= _assign(mapping, plain, inferred_plain)
                if _pair_count(mapping) > max_pairs:
                    raise ValueError('Too many plugboard pairs')

        checked = sum(
            1 for _, plain, cipher in menu.edges
            if plain in mapping or cipher in mapping
        )
        unresolved = len(menu.edges) - checked
        pairs = tuple(sorted(
            a + b for a, b in mapping.items() if a < b
        ))
        fixed = tuple(sorted(
            letter for letter, partner in mapping.items() if letter == partner
        ))
        return {
            'order': rotor_order,
            'positions': windows,
            'test_letter': test_letter,
            'guessed_partner': guessed_partner,
            'mapping': dict(sorted(mapping.items())),
            'pairs': pairs,
            'fixed_letters': fixed,
            'fixed': fixed,
            'checked_edges': checked,
            'unresolved_edges': unresolved,
            'total_edges': len(menu.edges),
        }

    def run_menu(self, menu: CribMenu, order: tuple[str, str, str],
                 positions_to_try, test_letter: str | None = None,
                 partners: str = ALPHABET, max_pairs: int = 10) -> list[dict]:
        """Collect surviving partial hypotheses for guided rotor candidates."""
        if not isinstance(menu, CribMenu):
            raise ValueError('menu must be a CribMenu')
        if (isinstance(max_pairs, bool) or not isinstance(max_pairs, int)
                or max_pairs < 0):
            raise ValueError('max_pairs must be a non-negative integer')
        rotor_order = _order(order)
        letter = (menu.suggested_test_letter() if test_letter is None
                  else _letter(test_letter, 'test letter'))

        if isinstance(positions_to_try, str):
            position_values = [positions_to_try]
        else:
            try:
                position_values = list(positions_to_try)
            except TypeError as exc:
                raise ValueError('positions_to_try must be iterable') from exc
        windows_list = list(dict.fromkeys(_positions(value) for value in position_values))

        if isinstance(partners, str):
            partner_values = list(partners)
        else:
            try:
                partner_values = list(partners)
            except TypeError as exc:
                raise ValueError('partners must be letters or an iterable of letters') from exc
        partner_list = list(dict.fromkeys(_letter(value, 'partner') for value in partner_values))

        stops = []
        for windows in windows_list:
            for partner in partner_list:
                try:
                    stop = self.propagate(
                        menu, rotor_order, windows, letter, partner, max_pairs
                    )
                except ValueError:
                    continue
                stops.append(stop)
        return stops


class CandidateChecker:
    """Verify FULL candidate configurations using the completed Phase 1 Enigma.

    A Bombe stop usually has only PARTIAL plugboard wiring; this checker
    requires a full hypothesized set of pairs before a conclusive crib test.
    """
    def __init__(self, ciphertext: str, crib: str, offset: int):
        self.menu = CribMenu(ciphertext, crib, offset)
        self._ciphertext = normalize(ciphertext)

    def check(self, order: tuple[str, str, str], positions: str, pairs=()) -> dict:
        """Decrypt the full intercept and report whether the crib matches."""
        rotor_order = _order(order)
        windows = _positions(positions)
        machine = make_machine(
            positions=windows, order=rotor_order, pairs=pairs
        )
        plaintext = machine.process_text(self._ciphertext)
        start = self.menu.offset
        end = start + len(self.menu.crib)
        matches = plaintext[start:end] == self.menu.crib
        return {
            'order': rotor_order,
            'positions': windows,
            'offset': start,
            'pairs': Plugboard(pairs).pairs,
            'plaintext': plaintext,
            'matches_crib': matches,
        }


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
