"""Needleman-Wunsch ile iki dizinin global hizalanması."""

from dataclasses import dataclass

GAP_CHAR = "-"


@dataclass(frozen=True)
class AlignmentResult:
    """Hizalama sonucu; alan adları `POST /api/align` yanıtıyla aynıdır."""

    score: int
    aligned1: str
    aligned2: str
    identity_percent: float
    matrix: list[list[int]]
    path: list[tuple[int, int]]


def needleman_wunsch(
    seq1: str,
    seq2: str,
    match: int = 1,
    mismatch: int = -1,
    gap: int = -1,
) -> AlignmentResult:
    """İki diziyi baştan sona hizalar ve en yüksek skorlu hizalamalardan birini döner.

    `gap` skora doğrudan eklenir; ceza vermek için negatif olmalıdır.
    `matrix[i][j]`, seq1'in ilk i harfi ile seq2'nin ilk j harfinin en iyi skorudur.
    `path`, (0, 0) hücresinden (len(seq1), len(seq2)) hücresine giden yoldur.

    Dizilerin geçerliliği (A, C, G, T ve uzunluk sınırı) çağıran tarafta denetlenir.
    """
    matrix = _fill_matrix(seq1, seq2, match, mismatch, gap)
    aligned1, aligned2, path = _trace_back(matrix, seq1, seq2, match, mismatch, gap)

    return AlignmentResult(
        score=matrix[-1][-1],
        aligned1=aligned1,
        aligned2=aligned2,
        identity_percent=_identity_percent(aligned1, aligned2),
        matrix=matrix,
        path=path,
    )


def _fill_matrix(
    seq1: str, seq2: str, match: int, mismatch: int, gap: int
) -> list[list[int]]:
    # İlk satır ve sütun: bir dizinin yalnızca boşluklarla eşleştiği durum.
    matrix = [[j * gap for j in range(len(seq2) + 1)]]

    for i, base1 in enumerate(seq1, start=1):
        previous = matrix[-1]
        row = [i * gap]
        for j, base2 in enumerate(seq2, start=1):
            diagonal = previous[j - 1] + (match if base1 == base2 else mismatch)
            up = previous[j] + gap
            left = row[j - 1] + gap
            row.append(max(diagonal, up, left))
        matrix.append(row)

    return matrix


def _trace_back(
    matrix: list[list[int]], seq1: str, seq2: str, match: int, mismatch: int, gap: int
) -> tuple[str, str, list[tuple[int, int]]]:
    """Sağ alt köşeden başa döner. Eşitlikte öncelik: çapraz, yukarı, sol."""
    i, j = len(seq1), len(seq2)
    aligned1: list[str] = []
    aligned2: list[str] = []
    path = [(i, j)]

    while i > 0 or j > 0:
        if i > 0 and j > 0:
            pair_score = match if seq1[i - 1] == seq2[j - 1] else mismatch
            from_diagonal = matrix[i][j] == matrix[i - 1][j - 1] + pair_score
        else:
            from_diagonal = False

        if from_diagonal:
            i, j = i - 1, j - 1
            aligned1.append(seq1[i])
            aligned2.append(seq2[j])
        elif i > 0 and matrix[i][j] == matrix[i - 1][j] + gap:
            i -= 1
            aligned1.append(seq1[i])
            aligned2.append(GAP_CHAR)
        else:
            j -= 1
            aligned1.append(GAP_CHAR)
            aligned2.append(seq2[j])
        path.append((i, j))

    return "".join(reversed(aligned1)), "".join(reversed(aligned2)), path[::-1]


def _identity_percent(aligned1: str, aligned2: str) -> float:
    """Aynı harfe sahip sütunların, boşluklar dahil hizalama uzunluğuna oranı."""
    if not aligned1:
        return 0.0
    # Bir sütunda iki boşluk birden bulunamaz; eşit karakterler hep bazdır.
    matches = sum(a == b for a, b in zip(aligned1, aligned2, strict=True))
    return round(100 * matches / len(aligned1), 2)
