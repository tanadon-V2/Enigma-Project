"""Part A classical cipher exercises: Caesar, Monoalphabetic Substitution, and Vigenere.

All functions uppercase ASCII letters A-Z and preserve spaces, punctuation,
and digits without altering the key/shift progression.
"""

ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"


def _uppercase_ascii(text):
    """Uppercase ASCII a-z only, without Unicode case expansions."""
    return "".join(chr(ord(ch) - 32) if "a" <= ch <= "z" else ch for ch in text)


def _validate_cipher_alphabet(cipher_alphabet):
    """Validate and normalize a 26-letter permutation of A-Z."""
    if not isinstance(cipher_alphabet, str):
        raise ValueError("Cipher alphabet must be a 26-letter string")
    normalized = _uppercase_ascii(cipher_alphabet)
    if len(normalized) != 26 or set(normalized) != set(ALPHABET):
        raise ValueError("Cipher alphabet must be a permutation of A-Z")
    return normalized


def _validate_key(key):
    """Validate and normalize a non-empty alphabetic Vigenere key.

    >>> _validate_key("key")
    'KEY'
    >>> _validate_key("ß")
    Traceback (most recent call last):
    ...
    ValueError: Key must contain only letters A-Z
    """
    if not isinstance(key, str) or not key:
        raise ValueError("Key must be a non-empty string of letters A-Z")
    normalized = _uppercase_ascii(key)
    if any(ch not in ALPHABET for ch in normalized):
        raise ValueError("Key must contain only letters A-Z")
    return normalized


def caesar_encrypt(message, shift):
    """Encrypt message with a Caesar shift, uppercasing A-Z and keeping nonletters.

    >>> caesar_encrypt("HELLO", 3)
    'KHOOR'
    >>> caesar_encrypt("Hello, World!", 26)
    'HELLO, WORLD!'
    >>> caesar_encrypt("Straße", 0)
    'STRAßE'
    """
    if not isinstance(message, str):
        raise ValueError("Message must be a string")
    if isinstance(shift, bool) or not isinstance(shift, int):
        raise ValueError("Shift must be an integer")
    result = []
    for ch in _uppercase_ascii(message):
        if ch in ALPHABET:
            idx = (ord(ch) - ord("A") + shift) % 26
            result.append(ALPHABET[idx])
        else:
            result.append(ch)
    return "".join(result)


def caesar_decrypt(message, shift):
    """Decrypt a Caesar-shifted message, uppercasing A-Z and keeping nonletters.

    >>> caesar_decrypt("KHOOR", 3)
    'HELLO'
    """
    return caesar_encrypt(message, -shift)


def _apply_substitution(message, mapping):
    """Apply a character lookup dictionary to uppercase A-Z, keeping nonletters."""
    if not isinstance(message, str):
        raise ValueError("Message must be a string")
    return "".join(mapping.get(ch, ch) for ch in _uppercase_ascii(message))


def substitute(message, cipher_alphabet):
    """Encrypt message using a 26-letter monoalphabetic substitution alphabet.

    >>> substitute("HELLO", "QWERTYUIOPASDFGHJKLZXCVBNM")
    'ITSSG'
    >>> substitute("aß", ALPHABET)
    'Aß'
    """
    normalized = _validate_cipher_alphabet(cipher_alphabet)
    mapping = dict(zip(ALPHABET, normalized))
    return _apply_substitution(message, mapping)


def substitute_decrypt(message, cipher_alphabet):
    """Decrypt message encrypted with a monoalphabetic substitution alphabet.

    >>> substitute_decrypt("ITSSG", "QWERTYUIOPASDFGHJKLZXCVBNM")
    'HELLO'
    """
    normalized = _validate_cipher_alphabet(cipher_alphabet)
    inverse_mapping = dict(zip(normalized, ALPHABET))
    return _apply_substitution(message, inverse_mapping)


def _vigenere_transform(message, key, direction):
    """Shift A-Z letters by repeating key letters (+1 encrypt, -1 decrypt)."""
    if not isinstance(message, str):
        raise ValueError("Message must be a string")
    normalized_key = _validate_key(key)
    shifts = [ord(ch) - ord("A") for ch in normalized_key]
    result = []
    key_pos = 0
    for ch in _uppercase_ascii(message):
        if ch in ALPHABET:
            shift = direction * shifts[key_pos % len(shifts)]
            idx = (ord(ch) - ord("A") + shift) % 26
            result.append(ALPHABET[idx])
            key_pos += 1
        else:
            result.append(ch)
    return "".join(result)


def vigenere_encrypt(message, key):
    """Encrypt message using the Vigenere cipher, advancing key only on A-Z.

    >>> vigenere_encrypt("HELLO", "KEY")
    'RIJVS'
    >>> vigenere_encrypt("HELLO WORLD!", "KEY")
    'RIJVS UYVJN!'
    >>> vigenere_encrypt("AßA", "B")
    'BßB'
    """
    return _vigenere_transform(message, key, 1)


def vigenere_decrypt(message, key):
    """Decrypt a Vigenere ciphertext, advancing key only on A-Z.

    >>> vigenere_decrypt("RIJVS UYVJN!", "KEY")
    'HELLO WORLD!'
    """
    return _vigenere_transform(message, key, -1)


if __name__ == "__main__":
    import doctest

    failures, total = doctest.testmod(verbose=True)
    if failures:
        raise SystemExit(1)
    print(f"All {total} doctests passed.")
