"""
Ibrahim Osman
CSE 163 Section: AF
Final Project: downloads NBA per-game stats, advanced stats, and team
standings from Basketball-Reference for the 2015-2024 seasons and saves
each table as a CSV in the data/ folder.
"""

import os
import time
from io import StringIO

import pandas as pd
import requests

BASE_URL = 'https://www.basketball-reference.com/leagues/NBA_{}_{}.html'
SEASONS = range(2015, 2025)
DATA_FOLDER = 'data'
WAIT_SECONDS = 4


def get_tables(season: int, page: str) -> list[pd.DataFrame]:
    """
    Downloads the given Basketball-Reference page (per_game, advanced, or
    standings) for the given season and returns its tables.
    """
    response = requests.get(BASE_URL.format(season, page),
                            headers={'User-Agent': 'Mozilla/5.0'})
    response.raise_for_status()
    return pd.read_html(StringIO(response.text))


def main():
    os.makedirs(DATA_FOLDER, exist_ok=True)
    for season in SEASONS:
        for page in ['per_game', 'advanced']:
            table = get_tables(season, page)[0]
            table.to_csv(f'{DATA_FOLDER}/{page}_{season}.csv', index=False)
            time.sleep(WAIT_SECONDS)
        standings = get_tables(season, 'standings')
        east = standings[0].rename(columns={standings[0].columns[0]: 'Team'})
        west = standings[1].rename(columns={standings[1].columns[0]: 'Team'})
        both = pd.concat([east, west])
        both.to_csv(f'{DATA_FOLDER}/standings_{season}.csv', index=False)
        print(f'Saved {season}')
        time.sleep(WAIT_SECONDS)


if __name__ == '__main__':
    main()
