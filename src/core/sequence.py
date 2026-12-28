"""Tek bir DNA dizisinin doğrulanması ve temel analizleri."""

MAX_LENGTH = 1000
VALID_BASES = set("ACGT")
COMPLEMENT = str.maketrans("ACGT", "TGCA")

# Standart genetik kod: her amino asidin tek harfli kodu ve kodonları. '*' dur kodonudur.
CODONS_BY_AMINO_ACID = {
    "A": "GCT GCC GCA GCG",
    "C": "TGT TGC",
    "D": "GAT GAC",
    "E": "GAA GAG",
    "F": "TTT TTC",
    "G": "GGT GGC GGA GGG",
    "H": "CAT CAC",
    "I": "ATT ATC ATA",
    "K": "AAA AAG",
    "L": "TTA TTG CTT CTC CTA CTG",
    "M": "ATG",
    "N": "AAT AAC",
    "P": "CCT CCC CCA CCG",
    "Q": "CAA CAG",
    "R": "CGT CGC CGA CGG AGA AGG",
    "S": "TCT TCC TCA TCG AGT AGC",
    "T": "ACT ACC ACA ACG",
    "V": "GTT GTC GTA GTG",
    "W": "TGG",
    "Y": "TAT TAC",
    "*": "TAA TAG TGA",
}
CODON_TABLE = {
    codon: amino_acid
    for amino_acid, codons in CODONS_BY_AMINO_ACID.items()
    for codon in codons.split()
}


class InvalidSequenceError(ValueError):
    """Dizi boşsa, çok uzunsa veya geçersiz karakter içeriyorsa fırlatılır."""


def validate_sequence(raw: str) -> str:
    """Boşlukları siler, büyük harfe çevirir ve geçerli diziyi döndürür."""
    sequence = "".join(raw.split()).upper()
    if not sequence:
        raise InvalidSequenceError("Dizi boş olamaz.")
    if len(sequence) > MAX_LENGTH:
        raise InvalidSequenceError(f"Dizi en fazla {MAX_LENGTH} baz olabilir.")
    invalid = sorted(set(sequence) - VALID_BASES)
    if invalid:
        raise InvalidSequenceError(
            f"Geçersiz karakter: {', '.join(invalid)}. Yalnızca A, C, G, T kullanılabilir."
        )
    return sequence


def gc_percent(sequence: str) -> float:
    """G ve C bazlarının yüzdesini iki ondalıkla döndürür."""
    gc_count = sequence.count("G") + sequence.count("C")
    return round(100 * gc_count / len(sequence), 2)


def reverse_complement(sequence: str) -> str:
    """Her bazı eşiyle değiştirir (A-T, C-G) ve diziyi tersten yazar."""
    return sequence.translate(COMPLEMENT)[::-1]


def translate(sequence: str) -> str:
    """İlk bazdan başlayarak kodonları amino asitlere çevirir.

    İlk dur kodonunda '*' yazıp biter. Sonda kalan 1-2 baz dikkate alınmaz.
    """
    protein = ""
    for start in range(0, len(sequence) - 2, 3):
        amino_acid = CODON_TABLE[sequence[start : start + 3]]
        protein += amino_acid
        if amino_acid == "*":
            break
    return protein


def analyze_sequence(raw: str) -> dict[str, int | float | str]:
    """Diziyi doğrular ve `POST /api/analyze` yanıtındaki alanları hesaplar."""
    sequence = validate_sequence(raw)
    return {
        "length": len(sequence),
        "gc_percent": gc_percent(sequence),
        "reverse_complement": reverse_complement(sequence),
        "protein": translate(sequence),
    }
