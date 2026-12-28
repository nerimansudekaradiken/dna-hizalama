import random

import pytest
from Bio.Align import PairwiseAligner

from src.core.alignment import needleman_wunsch


def column_score(aligned1, aligned2, match, mismatch, gap):
    """Hizalamanın skorunu matristen bağımsız olarak, sütun sütun hesaplar."""
    total = 0
    for a, b in zip(aligned1, aligned2, strict=True):
        if "-" in (a, b):
            total += gap
        else:
            total += match if a == b else mismatch
    return total


def test_hand_calculated_example():
    result = needleman_wunsch("ACGT", "AGT", match=1, mismatch=-1, gap=-2)

    assert result.matrix == [
        [0, -2, -4, -6],
        [-2, 1, -1, -3],
        [-4, -1, 0, -2],
        [-6, -3, 0, -1],
        [-8, -5, -2, 1],
    ]
    assert result.score == 1
    assert result.aligned1 == "ACGT"
    assert result.aligned2 == "A-GT"
    assert result.identity_percent == 75.0
    assert result.path == [(0, 0), (1, 1), (2, 1), (3, 2), (4, 3)]


def test_identical_sequences():
    result = needleman_wunsch("GATTACA", "GATTACA")

    assert result.score == 7
    assert result.aligned1 == result.aligned2 == "GATTACA"
    assert result.identity_percent == 100.0
    assert result.path == [(i, i) for i in range(8)]


def test_completely_different_sequences():
    result = needleman_wunsch("AAAA", "TTTT")

    assert result.score == -4
    assert result.identity_percent == 0.0


def test_tie_prefers_diagonal():
    # Eşleşmeme (-2) ile iki boşluk (-1 + -1) aynı skoru verir.
    result = needleman_wunsch("A", "T", match=1, mismatch=-2, gap=-1)

    assert result.score == -2
    assert (result.aligned1, result.aligned2) == ("A", "T")


@pytest.mark.parametrize(
    ("seq1", "seq2", "aligned1", "aligned2", "score"),
    [
        ("", "", "", "", 0),
        ("ACG", "", "ACG", "---", -3),
        ("", "ACG", "---", "ACG", -3),
    ],
)
def test_empty_sequences(seq1, seq2, aligned1, aligned2, score):
    result = needleman_wunsch(seq1, seq2)

    assert (result.aligned1, result.aligned2) == (aligned1, aligned2)
    assert result.score == score
    assert result.identity_percent == 0.0


@pytest.mark.parametrize(
    ("match", "mismatch", "gap"),
    [(1, -1, -1), (1, -1, -2), (2, -1, -2), (5, -4, -10), (1, -3, -1)],
)
def test_random_sequences_match_biopython(match, mismatch, gap):
    aligner = PairwiseAligner(
        mode="global", match_score=match, mismatch_score=mismatch, gap_score=gap
    )
    rng = random.Random(42)

    for _ in range(40):
        seq1 = "".join(rng.choices("ACGT", k=rng.randint(1, 60)))
        seq2 = "".join(rng.choices("ACGT", k=rng.randint(1, 60)))

        result = needleman_wunsch(seq1, seq2, match, mismatch, gap)

        # En iyi hizalama tek olmayabilir; bu yüzden metin değil skor karşılaştırılır.
        assert result.score == aligner.score(seq1, seq2)
        assert result.score == column_score(
            result.aligned1, result.aligned2, match, mismatch, gap
        )
        assert result.aligned1.replace("-", "") == seq1
        assert result.aligned2.replace("-", "") == seq2
        assert result.path[0] == (0, 0)
        assert result.path[-1] == (len(seq1), len(seq2))
        assert len(result.path) == len(result.aligned1) + 1


def test_maximum_length_sequences():
    rng = random.Random(7)
    seq1 = "".join(rng.choices("ACGT", k=1000))
    seq2 = "".join(rng.choices("ACGT", k=1000))
    aligner = PairwiseAligner(mode="global", match_score=1, mismatch_score=-1, gap_score=-1)

    result = needleman_wunsch(seq1, seq2)

    assert len(result.matrix) == len(result.matrix[0]) == 1001
    assert result.score == aligner.score(seq1, seq2)
