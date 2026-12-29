// Arayüz hesaplarının testleri. Çalıştırma: node --test tests/web/*.test.mjs

import assert from "node:assert/strict";
import { test } from "node:test";

import {
  alignmentColumns,
  cellCandidates,
  heat,
  removeGaps,
  scoreRange,
  visibleRange,
} from "../../src/web/matrix.js";

// PRD'deki örnek: GAT / GCAT, +1 / -1 / -2.
const MATRIX = [
  [0, -2, -4, -6, -8],
  [-2, 1, -1, -3, -5],
  [-4, -1, 0, 0, -2],
  [-6, -3, -2, -1, 1],
];
const SCORES = { match: 1, mismatch: -1, gap: -2 };
const candidatesAt = (i, j) => cellCandidates(MATRIX, "GAT", "GCAT", SCORES, i, j);

test("boşluklar silinince asıl dizi elde edilir", () => {
  assert.equal(removeGaps("G-A-T"), "GAT");
});

test("hizalama sütunları türlerine ayrılır", () => {
  const kinds = alignmentColumns("G-AT", "GCAA").map((column) => column.kind);
  assert.deepEqual(kinds, ["match", "gap", "match", "mismatch"]);
});

test("en küçük ve en büyük skor bulunur", () => {
  assert.deepEqual(scoreRange(MATRIX), { min: -8, max: 1 });
});

test("renk yönü skorun işaretine, koyuluğu uç değere göre belirlenir", () => {
  const range = { min: -8, max: 2 };
  assert.deepEqual(heat(0, range), { sign: "zero", strength: 0 });
  assert.deepEqual(heat(1, range), { sign: "positive", strength: 0.5 });
  assert.deepEqual(heat(-8, range), { sign: "negative", strength: 1 });
});

test("yalnızca görünen aralık seçilir ve matrisin dışına taşmaz", () => {
  assert.deepEqual(visibleRange(0, 360, 36, 1001, 3), { start: 0, end: 13 });
  assert.deepEqual(visibleRange(3600, 360, 36, 1001, 3), { start: 97, end: 113 });
  assert.deepEqual(visibleRange(0, 360, 36, 4, 3), { start: 0, end: 4 });
});

test("hücrenin üç seçeneği elle hesaplananla aynıdır", () => {
  // F(2, 3): A ile A eşleşir; çapraz -1 + 1 = 0, yukarı -3 - 2 = -5, sol 0 - 2 = -2.
  const summary = candidatesAt(2, 3).map(({ direction, total, best }) => [direction, total, best]);
  assert.deepEqual(summary, [
    ["çapraz", 0, true],
    ["yukarı", -5, false],
    ["sol", -2, false],
  ]);
});

test("kenar hücrelerde yalnızca geçerli yönler vardır", () => {
  assert.deepEqual(candidatesAt(0, 0), []);
  assert.deepEqual(candidatesAt(0, 2).map((candidate) => candidate.direction), ["sol"]);
  assert.deepEqual(candidatesAt(2, 0).map((candidate) => candidate.direction), ["yukarı"]);
});

test("her hücrede en az bir seçenek hücrenin değerini verir", () => {
  for (let i = 0; i < 4; i += 1) {
    for (let j = 0; j < 5; j += 1) {
      if (i + j > 0) assert.ok(candidatesAt(i, j).some((candidate) => candidate.best));
    }
  }
});
