"""
Sensor Placement Optimization Module.
Implements:
1. Greedy Maximal Priority Coverage Algorithm (Level 1)
2. Genetic Algorithm Optimization with Constraint Handling (Level 2)
3. Multi-Objective Pareto Frontier Analysis (Level 3)
"""

import sys
from pathlib import Path
from typing import Dict, Any, List, Tuple
import numpy as np
import pandas as pd

# Add project root to sys.path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from utils.config import DEFAULT_OPTIMIZATION_CONFIG
from sensor_placement.generate_locations import get_candidate_locations
from sensor_placement.coverage_model import BasinCoverageModel


def greedy_sensor_placement(
    coverage_model: BasinCoverageModel,
    sensor_budget: int = 50,
) -> Dict[str, Any]:
    """
    Level 1: Greedy Heuristic Algorithm.
    Iteratively selects the candidate location that provides the maximum marginal priority gain
    to the currently uncovered locations, until the budget is exhausted.
    """
    n = coverage_model.num_locations
    budget = min(sensor_budget, n)
    solution = np.zeros(n, dtype=int)
    covered_targets = np.zeros(n, dtype=int)

    selected_order = []

    for step in range(budget):
        best_gain = -1.0
        best_cand = -1

        for cand in range(n):
            if solution[cand] == 1:
                continue

            # Targets covered by this candidate
            cand_covers = coverage_model.cov_matrix[cand]
            # Marginal newly covered targets
            newly_covered = (cand_covers == 1) & (covered_targets == 0)
            marginal_gain = np.sum(coverage_model.point_priority[newly_covered])

            # Secondary tie-breaker: point priority of candidate itself
            marginal_gain += 1e-4 * coverage_model.point_priority[cand]

            if marginal_gain > best_gain:
                best_gain = marginal_gain
                best_cand = cand

        if best_cand == -1:
            break

        solution[best_cand] = 1
        selected_order.append(best_cand)
        covered_targets = ((covered_targets + coverage_model.cov_matrix[best_cand]) > 0).astype(int)

    metrics = coverage_model.evaluate_placement(solution)
    metrics["algorithm"] = "Greedy Maximal Priority Heuristic"
    metrics["selected_order"] = selected_order
    metrics["solution_vector"] = solution.tolist()
    return metrics


def genetic_algorithm_placement(
    coverage_model: BasinCoverageModel,
    sensor_budget: int = 50,
    pop_size: int = 60,
    generations: int = 40,
    crossover_prob: float = 0.85,
    mutation_prob: float = 0.08,
    random_seed: int = 42,
) -> Dict[str, Any]:
    """
    Level 2: Genetic Algorithm Optimization.
    Evolves binary sensor placement chromosomes towards maximum risk and infrastructure coverage
    while maintaining hard/penalized sensor budget constraints.
    """
    np.random.seed(random_seed)
    n = coverage_model.num_locations
    budget = min(sensor_budget, n)

    # 1. Initialize Population (with heuristic seeding)
    population = []
    # Seed 1: Greedy solution
    greedy_res = greedy_sensor_placement(coverage_model, sensor_budget=budget)
    population.append(np.array(greedy_res["solution_vector"], dtype=int))

    # Seed 2: Top highest individual priority points
    top_priority_indices = np.argsort(coverage_model.point_priority)[::-1][:budget]
    top_chrom = np.zeros(n, dtype=int)
    top_chrom[top_priority_indices] = 1
    population.append(top_chrom)

    # Remaining: Random feasible binary chromosomes with exact budget
    for _ in range(pop_size - len(population)):
        chrom = np.zeros(n, dtype=int)
        chosen_indices = np.random.choice(n, size=budget, replace=False)
        chrom[chosen_indices] = 1
        population.append(chrom)

    def compute_fitness(chrom: np.ndarray) -> float:
        num_placed = int(np.sum(chrom))
        eval_res = coverage_model.evaluate_placement(chrom)
        raw_fitness = eval_res["fitness"]
        # Penalty if budget exceeded
        penalty = 0.0
        if num_placed > budget:
            penalty = 0.05 * (num_placed - budget)
        return max(0.0, raw_fitness - penalty)

    fitness_history = []
    best_overall_chrom = None
    best_overall_fitness = -1.0

    for gen in range(generations):
        # Evaluate current generation
        fitnesses = [compute_fitness(ind) for ind in population]

        gen_best_idx = int(np.argmax(fitnesses))
        gen_best_fitness = fitnesses[gen_best_idx]
        gen_avg_fitness = float(np.mean(fitnesses))

        if gen_best_fitness > best_overall_fitness:
            best_overall_fitness = gen_best_fitness
            best_overall_chrom = population[gen_best_idx].copy()

        fitness_history.append({
            "generation": gen + 1,
            "best_fitness": round(gen_best_fitness, 4),
            "avg_fitness": round(gen_avg_fitness, 4),
        })

        # Tournament Selection
        new_population = []
        # Elitism: retain top 2 individuals
        sorted_indices = np.argsort(fitnesses)[::-1]
        new_population.append(population[sorted_indices[0]].copy())
        new_population.append(population[sorted_indices[1]].copy())

        tournament_k = 4
        while len(new_population) < pop_size:
            # Select Parent 1
            t1 = np.random.choice(pop_size, size=tournament_k, replace=False)
            p1 = population[t1[np.argmax([fitnesses[i] for i in t1])]]

            # Select Parent 2
            t2 = np.random.choice(pop_size, size=tournament_k, replace=False)
            p2 = population[t2[np.argmax([fitnesses[i] for i in t2])]]

            # Crossover (Two-Point Crossover)
            c1, c2 = p1.copy(), p2.copy()
            if np.random.rand() < crossover_prob:
                pt1 = np.random.randint(1, n - 2)
                pt2 = np.random.randint(pt1 + 1, n)
                c1[pt1:pt2] = p2[pt1:pt2]
                c2[pt1:pt2] = p1[pt1:pt2]

            # Mutation & Budget Repair
            for child in [c1, c2]:
                if np.random.rand() < mutation_prob:
                    # Random swap: turn off one active, turn on one inactive
                    ones = np.where(child == 1)[0]
                    zeros = np.where(child == 0)[0]
                    if len(ones) > 0 and len(zeros) > 0:
                        child[np.random.choice(ones)] = 0
                        child[np.random.choice(zeros)] = 1

                # Repair budget if exceeded
                current_sum = np.sum(child)
                if current_sum > budget:
                    active = np.where(child == 1)[0]
                    drop_count = current_sum - budget
                    # Drop lowest priority active sensors
                    active_priorities = coverage_model.point_priority[active]
                    lowest_prio_idx = active[np.argsort(active_priorities)[:drop_count]]
                    child[lowest_prio_idx] = 0
                elif current_sum < budget:
                    inactive = np.where(child == 0)[0]
                    add_count = budget - current_sum
                    inactive_priorities = coverage_model.point_priority[inactive]
                    highest_prio_idx = inactive[np.argsort(inactive_priorities)[::-1][:add_count]]
                    child[highest_prio_idx] = 1

                new_population.append(child)
                if len(new_population) >= pop_size:
                    break

        population = new_population[:pop_size]

    metrics = coverage_model.evaluate_placement(best_overall_chrom)
    metrics["algorithm"] = "Genetic Algorithm Optimization"
    metrics["convergence_history"] = fitness_history
    metrics["solution_vector"] = best_overall_chrom.tolist()
    return metrics


def multi_objective_pareto_optimizer(
    coverage_model: BasinCoverageModel,
    budget_range: Tuple[int, int] = (10, 60),
    step: int = 5,
) -> List[Dict[str, Any]]:
    """
    Level 3: Multi-Objective Optimization.
    Computes the Pareto efficiency frontier balancing Sensor Budget vs Risk/Population Coverage.
    """
    pareto_frontier = []
    min_b, max_b = budget_range
    for b in range(min_b, max_b + 1, step):
        res = greedy_sensor_placement(coverage_model, sensor_budget=b)
        pareto_frontier.append({
            "sensor_budget": b,
            "total_coverage_pct": res["total_coverage_pct"],
            "risk_coverage_pct": res["risk_coverage_pct"],
            "high_risk_coverage_pct": res["high_risk_coverage_pct"],
            "population_coverage_pct": res["population_coverage_pct"],
            "infrastructure_coverage_pct": res["infrastructure_coverage_pct"],
            "fitness": res["fitness"],
        })
    return pareto_frontier


def optimize_sensor_placement(
    algorithm: str = "genetic",
    sensor_budget: int = 50,
    sensing_radius_km: float = 18.0,
    dynamic_risk_scores: np.ndarray = None,
    candidate_locations_df: pd.DataFrame = None,
) -> Dict[str, Any]:
    """
    Main unified sensor placement coordinator.
    """
    if candidate_locations_df is None:
        candidate_locations_df = get_candidate_locations()

    cov_model = BasinCoverageModel(
        candidate_locations_df=candidate_locations_df,
        sensing_radius_km=sensing_radius_km,
    )

    if dynamic_risk_scores is not None and len(dynamic_risk_scores) == len(candidate_locations_df):
        cov_model.update_risk_scores(dynamic_risk_scores)

    if algorithm.lower() in ["greedy", "heuristic"]:
        return greedy_sensor_placement(cov_model, sensor_budget=sensor_budget)
    else:
        return genetic_algorithm_placement(cov_model, sensor_budget=sensor_budget)


if __name__ == "__main__":
    df_locs = get_candidate_locations()
    res_greedy = optimize_sensor_placement(algorithm="greedy", sensor_budget=40)
    print(f"Greedy Result: Coverage = {res_greedy['total_coverage_pct']}%, High-Risk = {res_greedy['high_risk_coverage_pct']}%")
    res_ga = optimize_sensor_placement(algorithm="genetic", sensor_budget=40)
    print(f"GA Result:     Coverage = {res_ga['total_coverage_pct']}%, High-Risk = {res_ga['high_risk_coverage_pct']}%")
