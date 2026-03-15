from __future__ import annotations

from dataclasses import dataclass, replace
from random import random as default_random
from typing import Callable

BOARD_SIZE = 16
INITIAL_DIRECTION = "right"
TICK_MS = 140


@dataclass(frozen=True)
class Point:
    x: int
    y: int


@dataclass(frozen=True)
class GameState:
    board_size: int
    snake: tuple[Point, ...]
    direction: str
    next_direction: str
    food: Point | None
    score: int
    is_paused: bool
    is_game_over: bool


DIRECTION_VECTORS = {
    "up": Point(0, -1),
    "down": Point(0, 1),
    "left": Point(-1, 0),
    "right": Point(1, 0),
}


def create_initial_state(
    board_size: int = BOARD_SIZE, random_func: Callable[[], float] = default_random
) -> GameState:
    center = board_size // 2
    snake = (
        Point(center, center),
        Point(center - 1, center),
        Point(center - 2, center),
    )
    base_state = GameState(
        board_size=board_size,
        snake=snake,
        direction=INITIAL_DIRECTION,
        next_direction=INITIAL_DIRECTION,
        food=None,
        score=0,
        is_paused=False,
        is_game_over=False,
    )
    return replace(base_state, food=place_food(base_state, random_func))


def queue_direction(state: GameState, direction: str) -> GameState:
    if direction not in DIRECTION_VECTORS:
        return state

    if is_opposite_direction(state.direction, direction) and len(state.snake) > 1:
        return state

    return replace(state, next_direction=direction)


def toggle_pause(state: GameState) -> GameState:
    if state.is_game_over:
        return state
    return replace(state, is_paused=not state.is_paused)


def restart_game(
    board_size: int = BOARD_SIZE, random_func: Callable[[], float] = default_random
) -> GameState:
    return create_initial_state(board_size=board_size, random_func=random_func)


def step_game(state: GameState, random_func: Callable[[], float] = default_random) -> GameState:
    if state.is_game_over or state.is_paused:
        return state

    direction = state.next_direction
    next_head = move_point(state.snake[0], direction)
    will_eat = next_head == state.food
    body_to_check = state.snake if will_eat else state.snake[:-1]

    if is_out_of_bounds(next_head, state.board_size) or next_head in body_to_check:
        return replace(state, direction=direction, next_direction=direction, is_game_over=True)

    next_snake = (next_head, *state.snake)
    if not will_eat:
        next_snake = next_snake[:-1]

    next_state = replace(
        state,
        snake=next_snake,
        direction=direction,
        next_direction=direction,
        score=state.score + (1 if will_eat else 0),
    )

    if not will_eat:
        return next_state

    food = place_food(next_state, random_func)
    return replace(next_state, food=food, is_game_over=food is None)


def place_food(state: GameState, random_func: Callable[[], float] = default_random) -> Point | None:
    open_cells: list[Point] = []

    for y in range(state.board_size):
        for x in range(state.board_size):
            point = Point(x, y)
            if point not in state.snake:
                open_cells.append(point)

    if not open_cells:
        return None

    index = int(random_func() * len(open_cells))
    if index >= len(open_cells):
        index = len(open_cells) - 1
    return open_cells[index]


def move_point(point: Point, direction: str) -> Point:
    vector = DIRECTION_VECTORS[direction]
    return Point(point.x + vector.x, point.y + vector.y)


def is_out_of_bounds(point: Point, board_size: int) -> bool:
    return point.x < 0 or point.y < 0 or point.x >= board_size or point.y >= board_size


def is_opposite_direction(current: str, new: str) -> bool:
    return (
        (current == "up" and new == "down")
        or (current == "down" and new == "up")
        or (current == "left" and new == "right")
        or (current == "right" and new == "left")
    )
