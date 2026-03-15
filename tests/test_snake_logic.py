import unittest

from snake_logic import GameState, Point, create_initial_state, place_food, queue_direction, step_game


class SnakeLogicTests(unittest.TestCase):
    def test_moves_one_cell_in_queued_direction(self) -> None:
        state = create_initial_state(board_size=8, random_func=lambda: 0)
        state = queue_direction(state, "down")
        state = step_game(state, random_func=lambda: 0)

        self.assertEqual(state.snake[0], Point(4, 5))
        self.assertEqual(state.direction, "down")

    def test_ignores_reverse_direction(self) -> None:
        state = create_initial_state(board_size=8, random_func=lambda: 0)
        state = queue_direction(state, "left")

        self.assertEqual(state.next_direction, "right")

    def test_grows_and_scores_after_eating(self) -> None:
        state = create_initial_state(board_size=8, random_func=lambda: 0.99)
        state = GameState(
            board_size=state.board_size,
            snake=state.snake,
            direction=state.direction,
            next_direction=state.next_direction,
            food=Point(5, 4),
            score=state.score,
            is_paused=state.is_paused,
            is_game_over=state.is_game_over,
        )

        state = step_game(state, random_func=lambda: 0)

        self.assertEqual(state.score, 1)
        self.assertEqual(len(state.snake), 4)
        self.assertEqual(state.snake[0], Point(5, 4))

    def test_wall_collision_marks_game_over(self) -> None:
        state = create_initial_state(board_size=4, random_func=lambda: 0)
        state = step_game(state, random_func=lambda: 0)
        state = step_game(state, random_func=lambda: 0)

        self.assertTrue(state.is_game_over)

    def test_food_placement_uses_open_cells_only(self) -> None:
        state = GameState(
            board_size=3,
            snake=(
                Point(0, 0),
                Point(1, 0),
                Point(2, 0),
                Point(0, 1),
                Point(1, 1),
                Point(2, 1),
                Point(0, 2),
                Point(1, 2),
            ),
            direction="right",
            next_direction="right",
            food=None,
            score=0,
            is_paused=False,
            is_game_over=False,
        )

        food = place_food(state, random_func=lambda: 0)
        self.assertEqual(food, Point(2, 2))


if __name__ == "__main__":
    unittest.main()
