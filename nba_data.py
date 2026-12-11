"""
Ibrahim Osman
CSE 163 Section: AF
Final Project: loads, cleans, and combines the Basketball-Reference
per-game stats, advanced stats, and team standings for NBA guards from the
2015-2024 seasons.
"""

import pandas as pd

SEASONS = range(2015, 2025)
MIN_GAMES = 20
MIN_MINUTES = 15
TEAM_ABBREVIATIONS = {
    'Atlanta Hawks': 'ATL', 'Boston Celtics': 'BOS', 'Brooklyn Nets': 'BRK',
    'Charlotte Hornets': 'CHO', 'Chicago Bulls': 'CHI',
    'Cleveland Cavaliers': 'CLE', 'Dallas Mavericks': 'DAL',
    'Denver Nuggets': 'DEN', 'Detroit Pistons': 'DET',
    'Golden State Warriors': 'GSW', 'Houston Rockets': 'HOU',
    'Indiana Pacers': 'IND', 'Los Angeles Clippers': 'LAC',
    'Los Angeles Lakers': 'LAL', 'Memphis Grizzlies': 'MEM',
    'Miami Heat': 'MIA', 'Milwaukee Bucks': 'MIL',
    'Minnesota Timberwolves': 'MIN', 'New Orleans Pelicans': 'NOP',
    'New York Knicks': 'NYK', 'Oklahoma City Thunder': 'OKC',
    'Orlando Magic': 'ORL', 'Philadelphia 76ers': 'PHI',
    'Phoenix Suns': 'PHO', 'Portland Trail Blazers': 'POR',
    'Sacramento Kings': 'SAC', 'San Antonio Spurs': 'SAS',
    'Toronto Raptors': 'TOR', 'Utah Jazz': 'UTA', 'Washington Wizards': 'WAS'
}


def load_table(folder: str, page: str) -> pd.DataFrame:
    """
    Reads every season's CSV for the given page (per_game, advanced, or
    standings) from the folder and stacks them into one DataFrame with a
    Season column.
    """
    seasons = []
    for season in SEASONS:
        table = pd.read_csv(f'{folder}/{page}_{season}.csv')
        table['Season'] = season
        seasons.append(table)
    return pd.concat(seasons, ignore_index=True)


def clean_players(players: pd.DataFrame) -> pd.DataFrame:
    """
    Cleans a stacked per-game or advanced table: renames 'Tm' to 'Team',
    removes repeated header rows and the 'League Average' row, and turns
    stat columns into numbers. Returns a new DataFrame.
    """
    players = players.rename(columns={'Tm': 'Team'})
    is_header_row = players['Player'] == 'Player'
    is_average_row = players['Player'] == 'League Average'
    players = players[~is_header_row & ~is_average_row].copy()
    text_columns = ['Player', 'Team', 'Pos', 'Awards']
    for column in players.columns:
        if column not in text_columns:
            players[column] = pd.to_numeric(players[column], errors='coerce')
    return players


def filter_guards(players: pd.DataFrame) -> pd.DataFrame:
    """
    Keeps only guards (a position that includes PG or SG) who played at
    least MIN_GAMES games and MIN_MINUTES minutes per game.
    """
    is_guard = players['Pos'].str.contains('PG|SG', na=False)
    enough_games = players['G'] >= MIN_GAMES
    enough_minutes = players['MP'] >= MIN_MINUTES
    return players[is_guard & enough_games & enough_minutes]


def is_season_total(players: pd.DataFrame) -> pd.Series:
    """
    Returns a mask that is True for the row that holds each player's full
    season: either their only row, or the combined row (TOT, 2TM, 3TM...)
    for players who were traded.
    """
    is_combined = players['Team'].str.match(r'^(TOT|\dTM)$', na=False)
    player_seasons = players.groupby(['Player', 'Season'])['Team']
    row_counts = player_seasons.transform('count')
    return is_combined | (row_counts == 1)


def merge_player_stats(per_game: pd.DataFrame,
                       advanced: pd.DataFrame) -> pd.DataFrame:
    """
    Joins per-game and advanced stats on Player, Season, and Team, keeping
    only the advanced columns needed for the research questions.
    """
    advanced_columns = advanced[['Player', 'Season', 'Team', 'TS%', 'USG%']]
    return per_game.merge(advanced_columns, on=['Player', 'Season', 'Team'])


def clean_standings(standings: pd.DataFrame) -> pd.DataFrame:
    """
    Cleans the stacked standings table: removes the '*' that marks playoff
    teams, adds each team's abbreviation, and adds an Is_Winning column
    that is True when the team won more games than it lost.
    """
    standings = standings.copy()
    team_names = standings['Team'].str.replace('*', '', regex=False)
    standings['Team_Name'] = team_names
    standings['Team'] = standings['Team_Name'].map(TEAM_ABBREVIATIONS)
    standings['W'] = pd.to_numeric(standings['W'], errors='coerce')
    standings['L'] = pd.to_numeric(standings['L'], errors='coerce')
    standings = standings[standings['Team'].notna()]
    standings['Is_Winning'] = standings['W'] > standings['L']
    return standings[['Team', 'Team_Name', 'Season', 'W', 'L', 'Is_Winning']]


def team_guard_stats(guards: pd.DataFrame,
                     standings: pd.DataFrame) -> pd.DataFrame:
    """
    Averages guard TS% and AST/TOV ratio for each team and season (using
    only per-team rows, not traded totals) and joins the team's wins.
    """
    team_rows = guards[~guards['Team'].str.match(r'^(TOT|\dTM)$', na=False)]
    team_averages = team_rows.groupby(['Team', 'Season'])[['TS%']].mean()
    return team_averages.reset_index().merge(standings, on=['Team', 'Season'])
