"""Dizi analizi testleri. Örnekler elle hesaplanmış, rastgele diziler Biopython ile sınanmıştır."""

import random

import pytest
from Bio.Seq import Seq

from src.core.sequence import (
    CODON_TABLE,
    InvalidSequenceError,
    analyze_sequence,
    gc_percent,
    reverse_complement,
    translate,
    validate_sequence,
)


def test_validate_removes_whitespace_and_uppercases():
    assert validate_sequence(" at g\nc ") == "ATGC"


@pytest.mark.parametrize("raw", ["", "  \n "])
def test_validate_rejects_empty_sequence(raw):
    with pytest.raises(InvalidSequenceError, match="boş"):
        validate_sequence(raw)


@pytest.mark.parametrize(("raw", "invalid"), [("ATXG", "X"), ("AUG", "U"), ("AT-G", "-")])
def test_validate_names_the_invalid_character(raw, invalid):
    with pytest.raises(InvalidSequenceError, match=f"Geçersiz karakter: {invalid}"):
        validate_sequence(raw)


def test_validate_length_limit():
    assert len(validate_sequence("A" * 1000)) == 1000
    with pytest.raises(InvalidSequenceError, match="1000"):
        validate_sequence("A" * 1001)


@pytest.mark.parametrize(
    ("sequence", "expected"), [("AATT", 0), ("ATGC", 50), ("GGCC", 100), ("ATG", 33.33)]
)
def test_gc_percent(sequence, expected):
    assert gc_percent(sequence) == expected


def test_reverse_complement():
    assert reverse_complement("AACG") == "CGTT"


def test_reverse_complement_twice_returns_original():
    assert reverse_complement(reverse_complement("GATTACA")) == "GATTACA"


def test_codon_table_covers_all_64_codons():
    assert len(CODON_TABLE) == 64
    stops = {codon for codon, amino_acid in CODON_TABLE.items() if amino_acid == "*"}
    assert stops == {"TAA", "TAG", "TGA"}


@pytest.mark.parametrize(
    ("sequence", "expected"),
    [
        ("ATGGCC", "MA"),
        ("ATGGCCTA", "MA"),  # sonda kalan iki baz atlanır
        ("ATGTAAGCC", "M*"),  # dur kodonundan sonrası çevrilmez
        ("AT", ""),
    ],
)
def test_translate(sequence, expected):
    assert translate(sequence) == expected


def test_analyze_returns_fields_of_api_contract():
    assert analyze_sequence("atggcctaa") == {
        "length": 9,
        "gc_percent": 44.44,
        "reverse_complement": "TTAGGCCAT",
        "protein": "MA*",
    }


def test_analyze_rejects_invalid_sequence():
    with pytest.raises(InvalidSequenceError):
        analyze_sequence("ATXG")


def test_random_sequences_match_biopython():
    rng = random.Random(42)

    for _ in range(200):
        sequence = "".join(rng.choices("ACGT", k=rng.randint(1, 300)))
        full_codons = sequence[: len(sequence) // 3 * 3]
        # Biopython dur kodonundan sonra da çevirir; ilk '*' işaretine kadar olan kısım alınır.
        before_stop, stop, _ = str(Seq(full_codons).translate()).partition("*")

        assert translate(sequence) == before_stop + stop
        assert reverse_complement(sequence) == str(Seq(sequence).reverse_complement())
