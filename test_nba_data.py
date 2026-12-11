"""
Ibrahim Osman
CSE 163 Section: AF
Final Project: tests the cleaning and merging functions in nba_data.py on
small hand-made CSV files where the correct answers are known.
"""

import math

import pandas as pd

import nba_data

PLAYER_FILE = 'test_files/players.csv'
STANDINGS_FILE = 'test_files/standings.csv'


def test_clean_players() -> None:
    """
    Tests that header rows and the League Average row are removed and that
    stats become numbers.
    """
    players = nba_data.clean_players(pd.read_csv(PLAYER_FILE))
    assert 6 == len(players)
    assert 'League Average' not in set(players['Player'])
    assert 20.0 == players['PTS'].iloc[0]


def test_filter_guards() -> None:
    """
    Tests that centers and guards with too few games or minutes are removed.
    """
    players = nba_data.clean_players(pd.read_csv(PLAYER_FILE))
    guards = nba_data.filter_guards(players)
    assert {'Guard One', 'Traded Guard'} == set(guards['Player'])


def test_is_season_total() -> None:
    """
    Tests that only one row per player-season is kept: the 2TM row for the
    traded guard and the only row for everyone else.
    """
    players = nba_data.clean_players(pd.read_csv(PLAYER_FILE))
    players['Season'] = 2024
    guards = nba_data.filter_guards(players)
    totals = guards[nba_data.is_season_total(guards)]
    assert 2 == len(totals)
    assert ['BOS', '2TM'] == list(totals['Team'])


def test_clean_standings() -> None:
    """
    Tests that the playoff '*' is removed, names map to abbreviations, and
    winning teams are labeled correctly.
    """
    standings = pd.read_csv(STANDINGS_FILE)
    standings['Season'] = 2024
    cleaned = nba_data.clean_standings(standings)
    assert ['BOS', 'LAL'] == list(cleaned['Team'])
    assert [True, False] == list(cleaned['Is_Winning'])


def test_merge_player_stats() -> None:
    """
    Tests that merge_player_stats only joins rows that match on player,
    season and team, and adds TS% and USG%.
    """
    per_game = pd.DataFrame({'Player': ['A', 'A', 'B'],
                             'Season': [2024, 2024, 2024],
                             'Team': ['BOS', 'LAL', 'BOS'],
                             'PTS': [10.0, 12.0, 20.0]})
    advanced = pd.DataFrame({'Player': ['A', 'B', 'C'],
                             'Season': [2024, 2024, 2024],
                             'Team': ['BOS', 'BOS', 'BOS'],
                             'TS%': [0.5, 0.6, 0.7],
                             'USG%': [15.0, 25.0, 30.0]})
    merged = nba_data.merge_player_stats(per_game, advanced)
    assert ['A', 'B'] == list(merged['Player'])
    assert [0.5, 0.6] == list(merged['TS%'])


def test_team_guard_stats() -> None:
    """
    Tests that team_guard_stats averages guard TS% per team, leaves out
    traded players' combined rows, and joins each team's wins.
    """
    guards = pd.DataFrame({'Player': ['A', 'B', 'C'],
                           'Team': ['BOS', 'BOS', '2TM'],
                           'Season': [2024, 2024, 2024],
                           'TS%': [0.5, 0.6, 0.9]})
    standings = pd.DataFrame({'Team': ['BOS'], 'Season': [2024],
                              'W': [60], 'L': [22], 'Is_Winning': [True]})
    teams = nba_data.team_guard_stats(guards, standings)
    assert 1 == len(teams)
    assert math.isclose(0.55, teams['TS%'].iloc[0])
    assert 60 == teams['W'].iloc[0]


def main():
    test_clean_players()
    test_filter_guards()
    test_is_season_total()
    test_clean_standings()
    test_merge_player_stats()
    test_team_guard_stats()
    print('All tests passed!')


if __name__ == '__main__':
    main()
