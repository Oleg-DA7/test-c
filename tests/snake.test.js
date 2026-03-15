import test from "node:test";
import assert from "node:assert/strict";

import { createInitialState, placeFood, queueDirection, stepGame } from "../src/snake.js";

test("moves one cell in the queued direction", () => {
  let state = createInitialState({ boardSize: 8 }, () => 0);
  state = queueDirection(state, "down");
  state = stepGame(state, () => 0);

  assert.deepEqual(state.snake[0], { x: 4, y: 5 });
  assert.equal(state.direction, "down");
});

test("ignores reversing direction into the snake body", () => {
  let state = createInitialState({ boardSize: 8 }, () => 0);
  state = queueDirection(state, "left");

  assert.equal(state.nextDirection, "right");
});

test("grows and increments score after eating food", () => {
  let state = createInitialState({ boardSize: 8 }, () => 0.99);
  state = {
    ...state,
    food: { x: 5, y: 4 }
  };

  state = stepGame(state, () => 0);

  assert.equal(state.score, 1);
  assert.equal(state.snake.length, 4);
  assert.deepEqual(state.snake[0], { x: 5, y: 4 });
});

test("marks game over after hitting a wall", () => {
  let state = createInitialState({ boardSize: 4 }, () => 0);
  state = stepGame(state, () => 0);
  state = stepGame(state, () => 0);

  assert.equal(state.isGameOver, true);
});

test("places food only on unoccupied cells", () => {
  const food = placeFood(
    {
      boardSize: 3,
      snake: [
        { x: 0, y: 0 },
        { x: 1, y: 0 },
        { x: 2, y: 0 },
        { x: 0, y: 1 },
        { x: 1, y: 1 },
        { x: 2, y: 1 },
        { x: 0, y: 2 },
        { x: 1, y: 2 }
      ]
    },
    () => 0
  );

  assert.deepEqual(food, { x: 2, y: 2 });
});
