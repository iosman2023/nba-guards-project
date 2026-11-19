"""
Ibrahim Osman
CSE 163 Section: AF
Final Project: tests the cleaning and merging functions in nba_data.py on
small hand-made CSV files where the correct answers are known.
"""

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


def main():
    test_clean_players()
    test_filter_guards()
    test_is_season_total()
    test_clean_standings()
    print('All tests passed!')


if __name__ == '__main__':
    main()
