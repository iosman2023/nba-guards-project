"""
Ibrahim Osman
CSE 163 Section: AF
Final Project: answers the four research questions about NBA guards
(2015-2024). Runs a statistical test for each question, prints the
results, and saves one plot per question in the results/ folder.
"""

import os

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
from scipy import stats

import nba_data

DATA_FOLDER = 'data'
RESULTS_FOLDER = 'results'
STATS_TO_COMPARE = ['USG%', '3PA', 'AST', 'TS%']


def add_guard_columns(guards: pd.DataFrame) -> pd.DataFrame:
    """
    Returns a copy of the guard data with two new columns: 3PT_Share,
    the share of a guard's points that came from three pointers, and
    AST_TOV, the guard's assists per turnover.
    """
    result = guards.copy()
    result['3PT_Share'] = result['3P'] * 3 / result['PTS']
    result['AST_TOV'] = result['AST'] / result['TOV']
    return result


def add_win_pct(teams: pd.DataFrame) -> pd.DataFrame:
    """
    Returns a copy of the team data with a Win_Pct column, the share of
    games each team won (W divided by W + L).
    """
    result = teams.copy()
    result['Win_Pct'] = result['W'] / (result['W'] + result['L'])
    return result


def load_guards(folder: str) -> tuple[pd.DataFrame, pd.DataFrame]:
    """
    Loads and cleans the data in the given folder. Returns two
    DataFrames: one row per guard season (with 3PT_Share, AST_TOV and
    the team's Is_Winning label), and one row per team season (with the
    average guard TS% and the team's win percentage).
    """
    per_game = nba_data.clean_players(nba_data.load_table(folder, 'per_game'))
    advanced = nba_data.clean_players(nba_data.load_table(folder, 'advanced'))
    standings = nba_data.clean_standings(
        nba_data.load_table(folder, 'standings'))
    players = nba_data.merge_player_stats(
        nba_data.filter_guards(per_game), advanced)
    teams = add_win_pct(nba_data.team_guard_stats(players, standings))
    is_total = nba_data.is_season_total(players)
    guards = add_guard_columns(players[is_total])
    team_labels = teams[['Team', 'Season', 'Is_Winning']]
    guards = guards.merge(team_labels, how='left', on=['Team', 'Season'])
    return guards, teams


def scoring_correlations(guards: pd.DataFrame) -> pd.DataFrame:
    """
    Returns a DataFrame indexed by stat (each stat in STATS_TO_COMPARE)
    with the Pearson correlation between that stat and points per game
    (r), its p-value (p), and the Spearman rank correlation (spearman).
    """
    rows = []
    for stat in STATS_TO_COMPARE:
        pearson = stats.pearsonr(guards[stat], guards['PTS'])
        spearman = stats.spearmanr(guards[stat], guards['PTS'])
        rows.append({'stat': stat, 'r': pearson[0], 'p': pearson[1],
                     'spearman': spearman[0]})
    return pd.DataFrame(rows).set_index('stat')


def shooting_and_winning(teams: pd.DataFrame) -> tuple[float, float]:
    """
    Returns the Pearson correlation between a team's average guard TS%
    and its win percentage, and the p-value, as a tuple (r, p).
    """
    result = stats.pearsonr(teams['TS%'], teams['Win_Pct'])
    return result[0], result[1]


def three_point_change(guards: pd.DataFrame, start: int,
                       end: int) -> tuple[float, float, float]:
    """
    Compares guards' 3PT_Share in the start season and the end season
    with Welch's t-test. Returns (start mean, end mean, p-value).
    """
    start_share = guards.loc[guards['Season'] == start, '3PT_Share']
    end_share = guards.loc[guards['Season'] == end, '3PT_Share']
    result = stats.ttest_ind(end_share, start_share, equal_var=False)
    return start_share.mean(), end_share.mean(), result[1]


def ball_control_by_winning(guards: pd.DataFrame
                            ) -> tuple[float, float, float]:
    """
    Compares AST_TOV for guards on winning teams and guards on losing
    teams with Welch's t-test. Guards without a team label (traded
    players' combined rows) are left out. Returns (winning mean, losing
    mean, p-value).
    """
    labeled = guards[guards['Is_Winning'].notna()]
    is_winning = labeled['Is_Winning'].astype(bool)
    winning = labeled.loc[is_winning, 'AST_TOV']
    losing = labeled.loc[~is_winning, 'AST_TOV']
    result = stats.ttest_ind(winning, losing, equal_var=False)
    return winning.mean(), losing.mean(), result[1]


def plot_results(guards: pd.DataFrame, teams: pd.DataFrame,
                 correlations: pd.DataFrame) -> None:
    """
    Saves one plot for each research question into RESULTS_FOLDER.
    """
    os.makedirs(RESULTS_FOLDER, exist_ok=True)
    sns.set_theme()

    sns.barplot(x=correlations['r'], y=correlations.index)
    plt.title('Correlation of Each Stat with Points per Game')
    plt.xlabel('Pearson correlation (r)')
    plt.ylabel('Stat')
    plt.savefig(f'{RESULTS_FOLDER}/q1_correlations.png', bbox_inches='tight')
    plt.close()

    sns.lineplot(data=guards, x='Season', y='3PT_Share', marker='o')
    plt.title('Share of Guard Points from Three Pointers')
    plt.ylabel('Share of points from threes')
    plt.savefig(f'{RESULTS_FOLDER}/q3_three_share.png', bbox_inches='tight')
    plt.close()

    sns.regplot(data=teams, x='TS%', y='Win_Pct')
    plt.title('Team Guard True Shooting % vs Win Percentage')
    plt.xlabel('Average guard TS%')
    plt.ylabel('Win percentage')
    plt.savefig(f'{RESULTS_FOLDER}/q2_ts_wins.png', bbox_inches='tight')
    plt.close()

    labeled = guards[guards['Is_Winning'].notna()]
    sns.boxplot(data=labeled, x='Is_Winning', y='AST_TOV')
    plt.title('Guard Assists per Turnover on Losing vs Winning Teams')
    plt.xlabel('Team had a winning record')
    plt.ylabel('Assists per turnover')
    plt.savefig(f'{RESULTS_FOLDER}/q4_ast_tov.png', bbox_inches='tight')
    plt.close()


def main():
    guards, teams = load_guards(DATA_FOLDER)
    correlations = scoring_correlations(guards)
    print('Q1: correlation of each stat with points per game')
    print(correlations.round(3))
    r, p = shooting_and_winning(teams)
    print(f'Q2: r = {r:.3f}, p = {p:.2g}, teams = {len(teams)}')
    start, end, p = three_point_change(guards, 2015, 2024)
    print(f'Q3: 2015 mean = {start:.3f}, 2024 mean = {end:.3f}, p = {p:.2g}')
    winning, losing, p = ball_control_by_winning(guards)
    print(f'Q4: winning = {winning:.3f}, losing = {losing:.3f}, p = {p:.2g}')
    plot_results(guards, teams, correlations)


if __name__ == '__main__':
    main()
