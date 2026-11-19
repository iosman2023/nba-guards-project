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


def save_plot(file_name: str, title: str, caption: str) -> None:
    """
    Adds a title and caption to the current plot and saves it.
    """
    plt.title(title)
    plt.figtext(0.5, -0.05, caption, ha='center', fontsize=9, wrap=True)
    plt.savefig(f'{PLOT_FOLDER}/{file_name}', bbox_inches='tight')
    plt.close('all')


def main():
    sns.set_theme()
    os.makedirs(PLOT_FOLDER, exist_ok=True)
    per_game = nba_data.clean_players(nba_data.load_table(DATA_FOLDER, 'per_game'))
    advanced = nba_data.clean_players(nba_data.load_table(DATA_FOLDER, 'advanced'))
    standings = nba_data.clean_standings(nba_data.load_table(DATA_FOLDER, 'standings'))

    describe_dataset('Per-game (all players)', per_game)
    describe_dataset('Advanced (all players)', advanced)
    describe_dataset('Standings', standings)
    print('Position counts (per-game):')
    print(per_game['Pos'].value_counts())
    print('Unmatched standings teams:', standings['Team'].isna().sum())
    print()

    guards = nba_data.filter_guards(per_game)
    players = nba_data.merge_player_stats(guards, advanced)
    season_totals = players[nba_data.is_season_total(players)].copy()
    season_totals['3PT_Share'] = season_totals['3P'] * 3 / season_totals['PTS']
    season_totals['AST_TOV'] = season_totals['AST'] / season_totals['TOV']
    teams = nba_data.team_guard_stats(players, standings)
    describe_dataset('Joined: guards per-game + advanced (season totals)',
                     season_totals)
    describe_dataset('Joined: team guard TS% + standings', teams)
    print('Guard position counts:')
    print(season_totals['Pos'].value_counts())
    print('Guard rows per season:')
    print(season_totals['Season'].value_counts().sort_index())
    print('Winning vs losing teams:')
    print(teams['Is_Winning'].value_counts())
    print('Mean 3PT share by season:')
    print(season_totals.groupby('Season')['3PT_Share'].mean().round(3))
    print('Skew of key variables:')
    print(season_totals[['PTS', '3PA', 'AST', 'TS%', 'USG%', '3PT_Share']].skew().round(2))
    print(teams[['TS%', 'W']].skew().round(2))

    sns.histplot(data=guards, x='PTS')
    save_plot('per_game_pts_hist.png', 'Guard Points per Game (2015-2024)',
              'Most guards score under 15 points per game, and a few stars score far more.')
    sns.scatterplot(data=guards, x='3PA', y='PTS', alpha=0.4)
    save_plot('per_game_3pa_pts.png', 'Guard 3-Point Attempts vs Points',
              'Guards who take more threes tend to score more points.')
    sns.histplot(data=season_totals, x='TS%')
    save_plot('advanced_ts_hist.png', 'Guard True Shooting % (2015-2024)',
              'Guard TS% is centered in the mid-50s with a fairly symmetric spread.')
    sns.scatterplot(data=season_totals, x='USG%', y='TS%', alpha=0.4)
    save_plot('advanced_usg_ts.png', 'Guard Usage Rate vs True Shooting %',
              'Usage rate and shooting efficiency are only loosely related.')
    sns.histplot(data=standings, x='W', bins=15)
    save_plot('standings_wins_hist.png', 'Team Wins per Season (2015-2024)',
              'Team win totals spread widely, from very bad to very good teams.')
    sns.boxplot(data=standings, x='Season', y='W')
    plt.xticks(rotation=45)
    save_plot('standings_wins_by_season.png', 'Team Wins by Season',
              'The 2020 and 2021 seasons had fewer games, so win totals are lower.')
    sns.regplot(data=season_totals, x='USG%', y='PTS', scatter_kws={'alpha': 0.3})
    save_plot('joined_usg_pts.png', 'Guard Usage Rate vs Points (joined data)',
              'Usage rate has a strong positive relationship with points per game.')
    sns.lineplot(data=season_totals, x='Season', y='3PT_Share')
    save_plot('joined_3pt_share.png', 'Share of Guard Points from 3-Pointers',
              'The share of guard points from threes rose over the decade.')
    sns.regplot(data=teams, x='TS%', y='W', scatter_kws={'alpha': 0.5})
    save_plot('joined_team_ts_wins.png', 'Team Guard TS% vs Wins (joined data)',
              'Teams whose guards shoot more efficiently tend to win more games.')
    team_wins = teams[['Team', 'Season', 'Is_Winning']]
    winning_guards = season_totals.merge(team_wins, on=['Team', 'Season'])
    sns.boxplot(data=winning_guards, x='Is_Winning', y='AST_TOV')
    save_plot('joined_ast_tov.png', 'Guard AST/TOV on Winning vs Losing Teams',
              'Guards on winning teams have a slightly higher assist-to-turnover ratio.')


if __name__ == '__main__':
    main()
