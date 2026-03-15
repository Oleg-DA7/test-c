import {
  BOARD_SIZE,
  TICK_MS,
  createInitialState,
  queueDirection,
  restartGame,
  serializePoint,
  stepGame,
  togglePause
} from "./snake.js";

const boardElement = document.querySelector("#board");
const scoreElement = document.querySelector("#score");
const statusElement = document.querySelector("#status");
const restartButton = document.querySelector("#restart-button");
const pauseButton = document.querySelector("#pause-button");
const controlButtons = document.querySelectorAll("[data-direction]");

const controlsMap = {
  ArrowUp: "up",
  KeyW: "up",
  ArrowDown: "down",
  KeyS: "down",
  ArrowLeft: "left",
  KeyA: "left",
  ArrowRight: "right",
  KeyD: "right"
};

let state = createInitialState();
let timerId = null;

renderBoard();
renderState();
startLoop();

document.addEventListener("keydown", (event) => {
  const direction = controlsMap[event.code];
  if (direction) {
    event.preventDefault();
    state = queueDirection(state, direction);
    return;
  }

  if (event.code === "Space") {
    event.preventDefault();
    handlePause();
  }
});

restartButton.addEventListener("click", () => {
  state = restartGame({ boardSize: BOARD_SIZE });
  renderState();
  startLoop();
});

pauseButton.addEventListener("click", handlePause);

controlButtons.forEach((button) => {
  button.addEventListener("click", () => {
    state = queueDirection(state, button.dataset.direction);
  });
});

function handlePause() {
  state = togglePause(state);
  renderState();
  startLoop();
}

function startLoop() {
  if (timerId !== null) {
    window.clearInterval(timerId);
    timerId = null;
  }

  if (state.isPaused || state.isGameOver) {
    return;
  }

  timerId = window.setInterval(() => {
    state = stepGame(state);
    renderState();

    if (state.isGameOver && timerId !== null) {
      window.clearInterval(timerId);
      timerId = null;
    }
  }, TICK_MS);
}

function renderBoard() {
  const cells = [];

  for (let index = 0; index < BOARD_SIZE * BOARD_SIZE; index += 1) {
    const cell = document.createElement("div");
    cell.className = "cell";
    boardElement.append(cell);
    cells.push(cell);
  }

  boardElement.dataset.cells = String(cells.length);
}

function renderState() {
  const cells = boardElement.children;
  const snakePositions = new Set(state.snake.map(serializePoint));
  const headPosition = serializePoint(state.snake[0]);
  const foodPosition = state.food ? serializePoint(state.food) : null;

  for (let y = 0; y < state.boardSize; y += 1) {
    for (let x = 0; x < state.boardSize; x += 1) {
      const cell = cells[y * state.boardSize + x];
      const key = `${x},${y}`;
      cell.className = "cell";

      if (snakePositions.has(key)) {
        cell.classList.add("cell--snake");
      }

      if (key === headPosition) {
        cell.classList.add("cell--head");
      }

      if (key === foodPosition) {
        cell.classList.add("cell--food");
      }
    }
  }

  scoreElement.textContent = String(state.score);
  statusElement.textContent = state.isGameOver ? "Game Over" : state.isPaused ? "Paused" : "Running";
  pauseButton.textContent = state.isPaused ? "Resume" : "Pause";
}
