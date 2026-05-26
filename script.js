function hanoi(n, from, aux, to, moves) {
  if (n === 1) {
    moves.push(`将盘子 1 从 ${from} 移动到 ${to}`);
    return;
  }

  hanoi(n - 1, from, to, aux, moves);
  moves.push(`将盘子 ${n} 从 ${from} 移动到 ${to}`);
  hanoi(n - 1, aux, from, to, moves);
}

function solve() {
  const diskInput = document.getElementById("diskCount");
  const stepsElement = document.getElementById("steps");
  const summaryElement = document.getElementById("summary");

  const n = Number(diskInput.value);
  stepsElement.innerHTML = "";

  if (!Number.isInteger(n) || n < 1 || n > 12) {
    summaryElement.textContent = "请输入 1 到 12 之间的整数。";
    return;
  }

  const moves = [];
  hanoi(n, "A 柱", "B 柱", "C 柱", moves);

  summaryElement.textContent = `共需移动 ${moves.length} 步（最少步数 = 2^n - 1）。`;
  const fragment = document.createDocumentFragment();
  moves.forEach((move) => {
    const li = document.createElement("li");
    li.textContent = move;
    fragment.appendChild(li);
  });
  stepsElement.appendChild(fragment);
}

document.getElementById("solveBtn").addEventListener("click", solve);
window.addEventListener("DOMContentLoaded", solve);
