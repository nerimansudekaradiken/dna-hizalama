// Skor matrisini çizer. Yalnızca görünen hücreler DOM'a eklenir; böylece
// 1000 x 1000 bazlık matris de tarayıcıyı yavaşlatmadan gezilebilir.

import { cellCandidates, heat, scoreRange, visibleRange } from "./matrix.js";

const CELL_HEIGHT = 36;
const MIN_CELL_WIDTH = 46;
const ARROWS = {
  ArrowUp: [-1, 0],
  ArrowDown: [1, 0],
  ArrowLeft: [0, -1],
  ArrowRight: [0, 1],
};

export class MatrixView {
  constructor(viewport, explanation) {
    this.viewport = viewport;
    this.explanation = explanation;
    this.data = null;
    this.framePending = false;

    viewport.addEventListener("scroll", () => this.scheduleDraw());
    viewport.addEventListener("keydown", (event) => this.onKeyDown(event));
    viewport.addEventListener("click", (event) => {
      const cell = event.target.closest(".cell");
      if (cell) this.select(Number(cell.dataset.i), Number(cell.dataset.j));
    });
    new ResizeObserver(() => this.scheduleDraw()).observe(viewport);
  }

  /** `data`: { matrix, path, seq1, seq2, scores } */
  show(data) {
    this.data = data;
    this.range = scoreRange(data.matrix);
    this.rows = data.matrix.length;
    this.cols = data.matrix[0].length;
    this.pathCells = new Set(data.path.map(([i, j]) => `${i},${j}`));

    const longest = Math.max(String(this.range.min).length, String(this.range.max).length);
    this.cellWidth = Math.max(MIN_CELL_WIDTH, longest * 10 + 16);

    this.columnHeader = element("div", "column-header");
    this.rowHeader = element("div", "row-header");
    this.cells = element("div", "cells");
    this.columnHeader.style.height = `${CELL_HEIGHT}px`;
    this.rowHeader.style.height = `${this.rows * CELL_HEIGHT}px`;
    this.rowHeader.style.width = `${this.cellWidth}px`;
    this.cells.style.top = `${CELL_HEIGHT}px`;
    this.cells.style.left = `${this.cellWidth}px`;

    const sheet = element("div", "sheet");
    sheet.style.width = `${(this.cols + 1) * this.cellWidth}px`;
    sheet.style.height = `${(this.rows + 1) * CELL_HEIGHT}px`;
    sheet.append(this.columnHeader, this.rowHeader, this.cells);
    this.viewport.replaceChildren(sheet);
    this.viewport.scrollTo(0, 0);

    this.viewport.setAttribute(
      "aria-label",
      `Skor matrisi, ${this.rows} satır ve ${this.cols} sütun. Ok tuşlarıyla hücre seçin.`,
    );
    this.selected = null;
    this.explanation.replaceChildren();
    this.draw();
  }

  select(i, j) {
    this.selected = [i, j];
    this.explain();
    this.scrollToCell(i, j);
    this.draw();
  }

  onKeyDown(event) {
    const step = ARROWS[event.key];
    if (!step || !this.data) return;
    event.preventDefault();
    if (!this.selected) {
      this.select(0, 0);
      return;
    }
    this.select(
      clamp(this.selected[0] + step[0], this.rows - 1),
      clamp(this.selected[1] + step[1], this.cols - 1),
    );
  }

  /** Seçilen hücreyi, yapışkan başlıkların altında kalmayacak şekilde görünür yapar. */
  scrollToCell(i, j) {
    const view = this.viewport;
    const left = j * this.cellWidth;
    const top = i * CELL_HEIGHT;
    const maxLeft = left + 2 * this.cellWidth - view.clientWidth;
    const maxTop = top + 2 * CELL_HEIGHT - view.clientHeight;
    if (view.scrollLeft > left) view.scrollLeft = left;
    else if (view.scrollLeft < maxLeft) view.scrollLeft = maxLeft;
    if (view.scrollTop > top) view.scrollTop = top;
    else if (view.scrollTop < maxTop) view.scrollTop = maxTop;
  }

  scheduleDraw() {
    if (this.framePending || !this.data) return;
    this.framePending = true;
    requestAnimationFrame(() => {
      this.framePending = false;
      this.draw();
    });
  }

  draw() {
    const { seq1, seq2, matrix } = this.data;
    const view = this.viewport;
    const rows = visibleRange(view.scrollTop, view.clientHeight, CELL_HEIGHT, this.rows);
    const cols = visibleRange(view.scrollLeft, view.clientWidth, this.cellWidth, this.cols);

    const corner = element("div", "corner");
    corner.style.width = `${this.cellWidth}px`;
    const columnLabels = [corner];
    for (let j = cols.start; j < cols.end; j += 1) {
      columnLabels.push(this.place("label", 0, j + 1, j === 0 ? "-" : seq2[j - 1]));
    }
    this.columnHeader.replaceChildren(...columnLabels);

    const rowLabels = [];
    const cells = [];
    for (let i = rows.start; i < rows.end; i += 1) {
      rowLabels.push(this.place("label", i, 0, i === 0 ? "-" : seq1[i - 1]));
      for (let j = cols.start; j < cols.end; j += 1) {
        cells.push(this.createCell(i, j, matrix[i][j]));
      }
    }
    this.rowHeader.replaceChildren(...rowLabels);
    this.cells.replaceChildren(...cells);
  }

  createCell(i, j, value) {
    const cell = this.place("cell", i, j, value);
    const { sign, strength } = heat(value, this.range);
    cell.dataset.i = i;
    cell.dataset.j = j;
    cell.classList.add(sign);
    cell.style.setProperty("--strength", `${Math.round(strength * 100)}%`);
    cell.classList.toggle("on-path", this.pathCells.has(`${i},${j}`));
    cell.classList.toggle("selected", this.isSelected(i, j));
    return cell;
  }

  isSelected(i, j) {
    return this.selected !== null && this.selected[0] === i && this.selected[1] === j;
  }

  place(className, row, column, text) {
    const node = element("div", className, text);
    node.style.width = `${this.cellWidth}px`;
    node.style.height = `${CELL_HEIGHT}px`;
    node.style.transform = `translate(${column * this.cellWidth}px, ${row * CELL_HEIGHT}px)`;
    return node;
  }

  /** Seçilen hücrenin değerinin nasıl bulunduğunu yazar. */
  explain() {
    const { matrix, seq1, seq2, scores } = this.data;
    const [i, j] = this.selected;
    const title = element("p", "explanation-title", `F(${i}, ${j}) = ${matrix[i][j]}`);
    const candidates = cellCandidates(matrix, seq1, seq2, scores, i, j);

    if (candidates.length === 0) {
      const note = element("p", "", "Başlangıç hücresi: henüz harf hizalanmadığı için skor 0.");
      this.explanation.replaceChildren(title, note);
      return;
    }
    const list = element("ul", "candidates");
    for (const { direction, from, add, reason, total, best } of candidates) {
      const sum = `${from} + ${add < 0 ? `(${add})` : add} = ${total}`;
      const item = element("li", best ? "best" : "");
      item.append(
        element("span", "direction", direction),
        element("span", "sum", sum),
        element("span", "reason", best ? `${reason}, en büyük` : reason),
      );
      list.append(item);
    }
    this.explanation.replaceChildren(title, list);
  }
}

export function element(tag, className = "", text = null) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (text !== null) node.textContent = text;
  return node;
}

function clamp(value, max) {
  return Math.min(Math.max(value, 0), max);
}
