"""
Spatial Candidate Location Generator and Manager for Krishna and Godavari Basins.
"""

import sys
from pathlib import Path
import pandas as pd

# Add project root to sys.path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from utils.config import DATASET_SPATIAL
from preprocessing.prepare_dataset import load_or_generate_datasets, generate_candidate_spatial_points


def get_candidate_locations(force_reload: bool = False) -> pd.DataFrame:
    """
    Returns the dataframe of candidate sensor and disaster-response locations
    across Krishna and Godavari basins.
    """
    if force_reload or not DATASET_SPATIAL.exists():
        df_main, df_river, df_spatial = load_or_generate_datasets()
        return df_spatial

    return pd.read_csv(DATASET_SPATIAL)
