"""
Ibrahim Osman
CSE 163 Section: AF
Final Project: tests the functions in analysis.py on small hand-made
DataFrames where the correct answers can be worked out by hand.
"""

import math

import pandas as pd

import analysis


def test_add_guard_columns() -> None:
    """
    Tests add_guard_columns, and that it does not change its input.
    """
    guards = pd.DataFrame({'3P': [2.0, 0.0], 'PTS': [20.0, 10.0],
                           'AST': [6.0, 1.0], 'TOV': [2.0, 4.0]})
    result = analysis.add_guard_columns(guards)
    assert [0.3, 0.0] == list(result['3PT_Share'])
    assert [3.0, 0.25] == list(result['AST_TOV'])
    assert '3PT_Share' not in guards.columns


def test_add_win_pct() -> None:
    """
    Tests add_win_pct, and that it does not change its input.
    """
    teams = pd.DataFrame({'W': [60, 41], 'L': [20, 41]})
    result = analysis.add_win_pct(teams)
    assert [0.75, 0.5] == list(result['Win_Pct'])
    assert 'Win_Pct' not in teams.columns


def test_scoring_correlations() -> None:
    """
    Tests scoring_correlations with a stat that matches points exactly
    and one that moves exactly opposite to points.
    """
    guards = pd.DataFrame({'PTS': [10.0, 20.0, 30.0, 25.0],
                           'USG%': [10.0, 20.0, 30.0, 25.0],
                           '3PA': [4.0, 3.0, 1.0, 2.0],
                           'AST': [1.0, 5.0, 2.0, 4.0],
                           'TS%': [0.5, 0.6, 0.55, 0.52]})
    result = analysis.scoring_correlations(guards)
    assert ['USG%', '3PA', 'AST', 'TS%'] == list(result.index)
    assert math.isclose(1.0, result.loc['USG%', 'r'])
    assert math.isclose(-1.0, result.loc['3PA', 'spearman'])


def test_shooting_and_winning() -> None:
    """
    Tests shooting_and_winning on teams where win percentage rises in a
    straight line with guard TS%.
    """
    teams = pd.DataFrame({'TS%': [0.50, 0.55, 0.60],
                          'Win_Pct': [0.3, 0.5, 0.7]})
    r, p = analysis.shooting_and_winning(teams)
    assert math.isclose(1.0, r)
    assert 0 <= p <= 1


def test_three_point_change() -> None:
    """
    Tests three_point_change, making sure seasons other than the two
    compared are ignored.
    """
    guards = pd.DataFrame({'Season': [2015, 2015, 2020, 2024, 2024],
                           '3PT_Share': [0.2, 0.3, 0.9, 0.4, 0.5]})
    start, end, p = analysis.three_point_change(guards, 2015, 2024)
    assert math.isclose(0.25, start)
    assert math.isclose(0.45, end)
    assert 0 <= p <= 1


def test_ball_control_by_winning() -> None:
    """
    Tests ball_control_by_winning, making sure guards with no team label
    are left out.
    """
    guards = pd.DataFrame({'Is_Winning': [True, True, False, False, None],
                           'AST_TOV': [3.0, 4.0, 1.0, 2.0, 100.0]})
    winning, losing, p = analysis.ball_control_by_winning(guards)
    assert math.isclose(3.5, winning)
    assert math.isclose(1.5, losing)
    assert 0 <= p <= 1


def main():
    test_add_guard_columns()
    test_add_win_pct()
    test_scoring_correlations()
    test_shooting_and_winning()
    test_three_point_change()
    test_ball_control_by_winning()
    print('All tests passed!')


if __name__ == '__main__':
    main()
