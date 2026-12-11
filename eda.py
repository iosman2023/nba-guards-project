"""
Ibrahim Osman
CSE 163 Section: AF
Final Project: exploratory data analysis of NBA guard stats (2015-2024).
Prints dataset sizes, missing data, and summaries, and saves plots for
each dataset and each joined dataset into the plots/ folder.
"""

import os

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

import analysis
import nba_data

DATA_FOLDER = 'data'
PLOT_FOLDER = 'plots'
VARIABLES = ['PTS', '3PA', '3P', 'AST', 'TOV', 'TS%', 'USG%', 'W']


def describe_dataset(name: str, data: pd.DataFrame) -> None:
    """
    Prints the size, missing data, and seven-number summary of the
    variables of interest for the given dataset.
    """
    print(f'===== {name} =====')
    print('Rows, columns:', data.shape)
    missing = data.isna().sum()
    print('Missing values per column (only columns with any):')
    print(missing[missing > 0])
    columns = [column for column in VARIABLES if column in data.columns]
    print(data[columns].describe().round(2))
    print()


def save_plot(file_name: str, title: str) -> None:
    """
    Adds the given title to the current plot and saves it in PLOT_FOLDER
    under the given file name.
    """
    plt.title(title)
    plt.savefig(f'{PLOT_FOLDER}/{file_name}', bbox_inches='tight')
    plt.close('all')


def main():
    sns.set_theme()
    os.makedirs(PLOT_FOLDER, exist_ok=True)
    per_game = nba_data.clean_players(
        nba_data.load_table(DATA_FOLDER, 'per_game'))
    advanced = nba_data.clean_players(
        nba_data.load_table(DATA_FOLDER, 'advanced'))
    standings = nba_data.clean_standings(
        nba_data.load_table(DATA_FOLDER, 'standings'))
    describe_dataset('Per-game (all players)', per_game)
    describe_dataset('Advanced (all players)', advanced)
    describe_dataset('Standings', standings)
    print('Position counts (per-game):')
    print(per_game['Pos'].value_counts())

    guards, teams = analysis.load_guards(DATA_FOLDER)
    describe_dataset('Joined: guards per-game + advanced', guards)
    describe_dataset('Joined: team guard TS% + standings', teams)
    print('Guard rows per season:')
    print(guards['Season'].value_counts().sort_index())
    print('Winning vs losing teams:')
    print(teams['Is_Winning'].value_counts())
    key_columns = ['PTS', '3PA', 'AST', 'TS%', 'USG%', '3PT_Share']
    print('Skew of key variables:')
    print(guards[key_columns].skew().round(2))

    sns.histplot(data=guards, x='PTS')
    save_plot('per_game_pts_hist.png', 'Guard Points per Game (2015-2024)')
    sns.scatterplot(data=guards, x='3PA', y='PTS', alpha=0.4)
    save_plot('per_game_3pa_pts.png', 'Guard 3-Point Attempts vs Points')
    sns.histplot(data=guards, x='TS%')
    save_plot('advanced_ts_hist.png', 'Guard True Shooting % (2015-2024)')
    sns.scatterplot(data=guards, x='USG%', y='TS%', alpha=0.4)
    save_plot('advanced_usg_ts.png', 'Guard Usage Rate vs True Shooting %')
    sns.histplot(data=standings, x='W', bins=15)
    save_plot('standings_wins_hist.png', 'Team Wins per Season (2015-2024)')
    sns.boxplot(data=standings, x='Season', y='W')
    plt.xticks(rotation=45)
    save_plot('standings_wins_by_season.png', 'Team Wins by Season')


if __name__ == '__main__':
    main()
