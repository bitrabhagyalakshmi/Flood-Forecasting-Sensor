"""
Coverage Formulation, Spatial Proximity Matrices, and Objective Evaluation Functions.
Calculates risk coverage, population coverage, infrastructure protection, and coverage gaps.
"""

import sys
from pathlib import Path
from typing import Dict, Any, List
import numpy as np
import pandas as pd

# Add project root to sys.path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from utils.helpers import compute_distance_matrix, min_max_normalize
from utils.config import DEFAULT_OPTIMIZATION_CONFIG


class BasinCoverageModel:
    """
    Formulates and evaluates multi-attribute spatial coverage for candidate locations.
    """

    def __init__(
        self,
        candidate_locations_df: pd.DataFrame,
        sensing_radius_km: float = 18.0,
        weights: Dict[str, float] = None,
    ):
        self.df = candidate_locations_df.copy().reset_index(drop=True)
        self.num_locations = len(self.df)
        self.sensing_radius_km = sensing_radius_km
        self.weights = weights or DEFAULT_OPTIMIZATION_CONFIG["weights"]

        # Compute pairwise distance matrix (N x N)
        self.dist_matrix = compute_distance_matrix(self.df)

        # Precompute boolean coverage matrix: cov_matrix[i, j] == 1 iff sensor at i covers target j
        self.cov_matrix = (self.dist_matrix <= self.sensing_radius_km).astype(int)

        # Normalized location attributes
        self.norm_risk = min_max_normalize(self.df["baseline_risk_score"].values)
        self.norm_pop = min_max_normalize(self.df["population"].values)
        self.norm_infra = min_max_normalize(self.df["critical_infrastructure_count"].values)
        # Closer to river => higher proximity score
        inv_dist_river = 1.0 / (1.0 + self.df["distance_to_river_km"].values)
        self.norm_river = min_max_normalize(inv_dist_river)

        # Baseline point priority score
        self.point_priority = (
            self.weights["w_risk"] * self.norm_risk
            + self.weights["w_population"] * self.norm_pop
            + self.weights["w_infrastructure"] * self.norm_infra
            + self.weights["w_river_proximity"] * self.norm_river
        )

    def update_risk_scores(self, dynamic_risk_scores: np.ndarray):
        """
        Dynamically updates the risk scores and recomputes point priorities
        when new ML flood forecasts arrive (Dynamic Coupling).
        """
        self.norm_risk = min_max_normalize(dynamic_risk_scores)
        self.point_priority = (
            self.weights["w_risk"] * self.norm_risk
            + self.weights["w_population"] * self.norm_pop
            + self.weights["w_infrastructure"] * self.norm_infra
            + self.weights["w_river_proximity"] * self.norm_river
        )

    def evaluate_placement(self, binary_solution: np.ndarray | List[int]) -> Dict[str, Any]:
        """
        Evaluates a binary sensor placement vector of length N (1 = sensor placed, 0 = no sensor).
        Returns comprehensive coverage metrics and fitness score.
        """
        sol = np.array(binary_solution, dtype=int)
        num_sensors_placed = int(np.sum(sol))

        if num_sensors_placed == 0:
            return {
                "fitness": 0.0,
                "total_coverage_pct": 0.0,
                "risk_coverage_pct": 0.0,
                "high_risk_coverage_pct": 0.0,
                "population_coverage_pct": 0.0,
                "infrastructure_coverage_pct": 0.0,
                "covered_indices": [],
                "uncovered_indices": list(range(self.num_locations)),
                "num_sensors_placed": 0,
            }

        # Covered target vector: Target j is covered if at least one selected sensor i covers it
        # covered_targets[j] = 1 if sum_i(sol[i] * cov_matrix[i, j]) > 0 else 0
        coverage_counts = np.dot(sol, self.cov_matrix)
        is_covered = (coverage_counts > 0).astype(int)

        # Metrics
        total_cov_pct = (np.sum(is_covered) / self.num_locations) * 100.0

        # Weighted Risk Covered %
        total_risk_val = np.sum(self.norm_risk)
        risk_cov_pct = (
            (np.sum(is_covered * self.norm_risk) / total_risk_val * 100.0)
            if total_risk_val > 0 else 0.0
        )

        # High-Risk Targets (top 35% risk threshold)
        high_risk_mask = self.norm_risk >= 0.65
        high_risk_total = np.sum(high_risk_mask)
        high_risk_cov_pct = (
            (np.sum(is_covered[high_risk_mask]) / high_risk_total * 100.0)
            if high_risk_total > 0 else 100.0
        )

        # Population Covered %
        total_pop = np.sum(self.df["population"].values)
        pop_cov_pct = (
            (np.sum(is_covered * self.df["population"].values) / total_pop * 100.0)
            if total_pop > 0 else 0.0
        )

        # Infrastructure Covered %
        total_infra = np.sum(self.df["critical_infrastructure_count"].values)
        infra_cov_pct = (
            (np.sum(is_covered * self.df["critical_infrastructure_count"].values) / total_infra * 100.0)
            if total_infra > 0 else 0.0
        )

        # Overall composite priority covered
        total_priority = np.sum(self.point_priority)
        covered_priority = np.sum(is_covered * self.point_priority)
        fitness_score = (covered_priority / total_priority) if total_priority > 0 else 0.0

        covered_indices = np.where(is_covered == 1)[0].tolist()
        uncovered_indices = np.where(is_covered == 0)[0].tolist()
        placed_indices = np.where(sol == 1)[0].tolist()

        return {
            "fitness": float(fitness_score),
            "total_coverage_pct": round(total_cov_pct, 2),
            "risk_coverage_pct": round(risk_cov_pct, 2),
            "high_risk_coverage_pct": round(high_risk_cov_pct, 2),
            "population_coverage_pct": round(pop_cov_pct, 2),
            "infrastructure_coverage_pct": round(infra_cov_pct, 2),
            "num_sensors_placed": num_sensors_placed,
            "placed_indices": placed_indices,
            "covered_indices": covered_indices,
            "uncovered_indices": uncovered_indices,
            "coverage_counts": coverage_counts.tolist(),
        }
