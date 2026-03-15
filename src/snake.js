export const BOARD_SIZE = 16;
export const INITIAL_DIRECTION = "right";
export const TICK_MS = 140;

const DIRECTION_VECTORS = {
  up: { x: 0, y: -1 },
  down: { x: 0, y: 1 },
  left: { x: -1, y: 0 },
  right: { x: 1, y: 0 }
};

export function createInitialState(options = {}, random = Math.random) {
  const boardSize = options.boardSize ?? BOARD_SIZE;
  const center = Math.floor(boardSize / 2);
  const snake = [
    { x: center, y: center },
    { x: center - 1, y: center },
    { x: center - 2, y: center }
  ];

  const baseState = {
    boardSize,
    snake,
    direction: INITIAL_DIRECTION,
    nextDirection: INITIAL_DIRECTION,
    food: null,
    score: 0,
    isPaused: false,
    isGameOver: false
  };

  return {
    ...baseState,
    food: placeFood(baseState, random)
  };
}

export function queueDirection(state, direction) {
  if (!(direction in DIRECTION_VECTORS)) {
    return state;
  }

  if (isOppositeDirection(state.direction, direction) && state.snake.length > 1) {
    return state;
  }

  return {
    ...state,
    nextDirection: direction
  };
}

export function togglePause(state) {
  if (state.isGameOver) {
    return state;
  }

  return {
    ...state,
    isPaused: !state.isPaused
  };
}

export function restartGame(options = {}, random = Math.random) {
  return createInitialState(options, random);
}

export function stepGame(state, random = Math.random) {
  if (state.isGameOver || state.isPaused) {
    return state;
  }

  const direction = state.nextDirection;
  const nextHead = movePoint(state.snake[0], direction);
  const willEat = pointsEqual(nextHead, state.food);
  const bodyToCheck = willEat ? state.snake : state.snake.slice(0, -1);

  if (isOutOfBounds(nextHead, state.boardSize) || bodyToCheck.some((segment) => pointsEqual(segment, nextHead))) {
    return {
      ...state,
      direction,
      nextDirection: direction,
      isGameOver: true
    };
  }

  const snake = [nextHead, ...state.snake];

  if (!willEat) {
    snake.pop();
  }

  const nextState = {
    ...state,
    snake,
    direction,
    nextDirection: direction,
    score: state.score + (willEat ? 1 : 0)
  };

  if (!willEat) {
    return nextState;
  }

  const food = placeFood(nextState, random);
  return {
    ...nextState,
    food,
    isGameOver: food === null
  };
}

export function placeFood(state, random = Math.random) {
  const openCells = [];

  for (let y = 0; y < state.boardSize; y += 1) {
    for (let x = 0; x < state.boardSize; x += 1) {
      const occupied = state.snake.some((segment) => segment.x === x && segment.y === y);
      if (!occupied) {
        openCells.push({ x, y });
      }
    }
  }

  if (openCells.length === 0) {
    return null;
  }

  const index = Math.floor(random() * openCells.length);
  return openCells[index];
}

export function serializePoint(point) {
  return `${point.x},${point.y}`;
}

function movePoint(point, direction) {
  const vector = DIRECTION_VECTORS[direction];
  return {
    x: point.x + vector.x,
    y: point.y + vector.y
  };
}

function isOutOfBounds(point, boardSize) {
  return point.x < 0 || point.y < 0 || point.x >= boardSize || point.y >= boardSize;
}

function isOppositeDirection(current, next) {
  return (
    (current === "up" && next === "down") ||
    (current === "down" && next === "up") ||
    (current === "left" && next === "right") ||
    (current === "right" && next === "left")
  );
}

function pointsEqual(a, b) {
  return a !== null && b !== null && a.x === b.x && a.y === b.y;
}
