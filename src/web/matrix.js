// Skor matrisinin tarayıcıdan bağımsız hesapları. DOM kullanmaz; testleri tests/web/ altındadır.

/** Hizalanmış dizilerden boşlukları silerek asıl dizileri bulur. */
export function removeGaps(aligned) {
  return aligned.replaceAll("-", "");
}

/** Hizalamanın her sütununu harfleri ve türüyle döner: match, mismatch veya gap. */
export function alignmentColumns(aligned1, aligned2) {
  return Array.from(aligned1, (top, index) => {
    const bottom = aligned2[index];
    let kind = top === bottom ? "match" : "mismatch";
    if (top === "-" || bottom === "-") kind = "gap";
    return { top, bottom, kind };
  });
}

/** Matristeki en küçük ve en büyük skor. Matris 1 milyon hücre olabildiği için döngü kullanılır. */
export function scoreRange(matrix) {
  let min = Infinity;
  let max = -Infinity;
  for (const row of matrix) {
    for (const value of row) {
      if (value < min) min = value;
      if (value > max) max = value;
    }
  }
  return { min, max };
}

/**
 * Hücrenin renk yönü ve koyuluğu (0-1). Sıfır nötrdür.
 * Negatif ve pozitif skorlar kendi uç değerlerine göre ayrı ölçeklenir.
 */
export function heat(value, { min, max }) {
  if (value > 0) return { sign: "positive", strength: value / max };
  if (value < 0) return { sign: "negative", strength: value / min };
  return { sign: "zero", strength: 0 };
}

/** Görünen alana düşen satır (veya sütun) aralığı; `end` dahil değildir. */
export function visibleRange(scroll, viewport, cellSize, count, buffer = 3) {
  return {
    start: Math.max(0, Math.floor(scroll / cellSize) - buffer),
    end: Math.min(count, Math.ceil((scroll + viewport) / cellSize) + buffer),
  };
}

/**
 * F(i, j) hücresine gelen seçenekler ve hangilerinin en iyi olduğu.
 * İlk satır ve sütunda tek seçenek, (0, 0) hücresinde ise hiç seçenek yoktur.
 */
export function cellCandidates(matrix, seq1, seq2, scores, i, j) {
  const candidates = [];
  if (i > 0 && j > 0) {
    const same = seq1[i - 1] === seq2[j - 1];
    candidates.push({
      direction: "çapraz",
      from: matrix[i - 1][j - 1],
      add: same ? scores.match : scores.mismatch,
      reason: same ? "eşleşme" : "uyuşmazlık",
    });
  }
  if (i > 0) {
    candidates.push({
      direction: "yukarı", from: matrix[i - 1][j], add: scores.gap, reason: "boşluk",
    });
  }
  if (j > 0) {
    candidates.push({
      direction: "sol", from: matrix[i][j - 1], add: scores.gap, reason: "boşluk",
    });
  }
  return candidates.map((candidate) => {
    const total = candidate.from + candidate.add;
    return { ...candidate, total, best: total === matrix[i][j] };
  });
}
