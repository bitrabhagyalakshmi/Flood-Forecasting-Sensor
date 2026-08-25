"""
Communication Node Placement and Network Topology Optimizer.
Optimizes placement of relay communication nodes and builds the 3-tier connectivity graph:
Sensors -> Communication Relay Nodes -> Command Gateways.
Calculates network graph metrics (hop counts, latency proxy, connectivity %).
"""

import sys
from pathlib import Path
from typing import Dict, Any, List
import numpy as np
import pandas as pd
import networkx as nx

# Add project root to sys.path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from utils.config import DEFAULT_OPTIMIZATION_CONFIG
from utils.constants import COMMAND_GATEWAYS
from utils.helpers import haversine_distance, compute_distance_matrix
from sensor_placement.generate_locations import get_candidate_locations


def optimize_communication_nodes(
    sensor_placed_indices: List[int],
    candidate_locations_df: pd.DataFrame = None,
    comm_node_budget: int = 10,
    sensor_tx_range_km: float = 35.0,
    relay_gw_range_km: float = 140.0,
) -> Dict[str, Any]:
    """
    Places communication relay nodes among candidate locations to maximize
    connectivity from all deployed sensors to command gateways.
    """
    if candidate_locations_df is None:
        candidate_locations_df = get_candidate_locations()

    df_locs = candidate_locations_df.copy().reset_index(drop=True)
    n = len(df_locs)
    budget = min(comm_node_budget, n)

    if len(sensor_placed_indices) == 0:
        return {
            "relay_indices": [],
            "relay_nodes": [],
            "sensor_connections": [],
            "relay_gateway_connections": [],
            "network_connectivity_pct": 0.0,
            "connected_sensor_count": 0,
            "isolated_sensor_count": 0,
            "avg_hop_count": 0.0,
            "network_graph": None,
        }

    # Coordinates of deployed sensors
    sensor_df = df_locs.iloc[sensor_placed_indices].reset_index(drop=True)
    num_sensors = len(sensor_df)

    # 1. Greedy Relay Selection to Cover Deployed Sensors
    # Candidate relays are evaluated based on how many sensors they can connect + proximity to Gateways
    chosen_relays = []
    unconnected_sensors = set(range(num_sensors))

    # Precalculate distances: Candidate Relays (all N locations) -> Deployed Sensors
    cand_coords = df_locs[["lat", "lon"]].values
    sens_coords = sensor_df[["lat", "lon"]].values

    dist_cand_to_sensors = np.zeros((n, num_sensors), dtype=float)
    for i in range(n):
        for j in range(num_sensors):
            dist_cand_to_sensors[i, j] = haversine_distance(
                cand_coords[i, 0], cand_coords[i, 1], sens_coords[j, 0], sens_coords[j, 1]
            )

    # Precalculate distance: Candidate Relays -> Nearest Command Gateway
    gw_coords = [[gw["lat"], gw["lon"]] for gw in COMMAND_GATEWAYS]
    dist_cand_to_gw = np.zeros((n, len(COMMAND_GATEWAYS)), dtype=float)
    for i in range(n):
        for k in range(len(COMMAND_GATEWAYS)):
            dist_cand_to_gw[i, k] = haversine_distance(
                cand_coords[i, 0], cand_coords[i, 1], gw_coords[k][0], gw_coords[k][1]
            )
    min_dist_to_any_gw = np.min(dist_cand_to_gw, axis=1)

    for _ in range(budget):
        best_cand = -1
        best_score = -1.0

        for cand in range(n):
            if cand in chosen_relays:
                continue

            # Sensors covered by this candidate relay
            covered_sens = [
                s_idx for s_idx in unconnected_sensors
                if dist_cand_to_sensors[cand, s_idx] <= sensor_tx_range_km
            ]
            gw_reachable = min_dist_to_any_gw[cand] <= relay_gw_range_km

            # Relay scoring: prioritize connecting unconnected sensors & reachability to gateway
            cand_score = len(covered_sens) * 10.0 + (5.0 if gw_reachable else 0.0) - (min_dist_to_any_gw[cand] * 0.02)

            if cand_score > best_score:
                best_score = cand_score
                best_cand = cand

        if best_cand == -1:
            break

        chosen_relays.append(best_cand)
        # Update unconnected sensors
        for s_idx in list(unconnected_sensors):
            if dist_cand_to_sensors[best_cand, s_idx] <= sensor_tx_range_km:
                unconnected_sensors.remove(s_idx)

    # 2. Build Network Connections & Topology Graph
    G = nx.Graph()

    # Add Gateways
    for gw in COMMAND_GATEWAYS:
        G.add_node(
            gw["gateway_id"],
            name=gw["name"],
            node_type="Gateway",
            lat=gw["lat"],
            lon=gw["lon"],
        )

    # Add Relay Nodes
    relay_nodes_info = []
    relay_gw_edges = []
    for r_idx in chosen_relays:
        row = df_locs.iloc[r_idx]
        relay_id = f"RELAY_{row['location_id']}"
        relay_info = {
            "relay_id": relay_id,
            "candidate_index": r_idx,
            "name": f"Relay @ {row['name']}",
            "lat": row["lat"],
            "lon": row["lon"],
            "sub_basin": row["sub_basin"],
            "basin": row["basin"],
        }
        relay_nodes_info.append(relay_info)
        G.add_node(
            relay_id,
            name=relay_info["name"],
            node_type="Relay",
            lat=row["lat"],
            lon=row["lon"],
        )

        # Connect Relay to closest Gateway if within range
        closest_gw_idx = int(np.argmin(dist_cand_to_gw[r_idx]))
        gw = COMMAND_GATEWAYS[closest_gw_idx]
        d_to_gw = dist_cand_to_gw[r_idx, closest_gw_idx]

        if d_to_gw <= relay_gw_range_km:
            G.add_edge(relay_id, gw["gateway_id"], distance_km=round(d_to_gw, 2), link_type="Relay-Gateway")
            relay_gw_edges.append({
                "from_id": relay_id,
                "from_lat": row["lat"],
                "from_lon": row["lon"],
                "to_id": gw["gateway_id"],
                "to_name": gw["name"],
                "to_lat": gw["lat"],
                "to_lon": gw["lon"],
                "distance_km": round(d_to_gw, 2),
            })

    # Add Sensor Nodes & Connect to Closest Relay
    sensor_edges = []
    connected_sensors = 0

    for s_local_idx, s_global_idx in enumerate(sensor_placed_indices):
        s_row = df_locs.iloc[s_global_idx]
        sensor_id = f"SENS_{s_row['location_id']}"
        G.add_node(
            sensor_id,
            name=f"Sensor @ {s_row['name']}",
            node_type="Sensor",
            lat=s_row["lat"],
            lon=s_row["lon"],
        )

        # Find closest chosen relay within transmission range
        best_relay_idx = None
        min_relay_dist = float("inf")

        for r_idx in chosen_relays:
            d = dist_cand_to_sensors[r_idx, s_local_idx]
            if d <= sensor_tx_range_km and d < min_relay_dist:
                min_relay_dist = d
                best_relay_idx = r_idx

        if best_relay_idx is not None:
            r_row = df_locs.iloc[best_relay_idx]
            relay_id = f"RELAY_{r_row['location_id']}"
            G.add_edge(sensor_id, relay_id, distance_km=round(min_relay_dist, 2), link_type="Sensor-Relay")
            sensor_edges.append({
                "sensor_id": sensor_id,
                "sensor_name": s_row["name"],
                "sensor_lat": s_row["lat"],
                "sensor_lon": s_row["lon"],
                "relay_id": relay_id,
                "relay_lat": r_row["lat"],
                "relay_lon": r_row["lon"],
                "distance_km": round(min_relay_dist, 2),
            })
            connected_sensors += 1

    # Network Metrics
    connectivity_pct = (connected_sensors / num_sensors * 100.0) if num_sensors > 0 else 0.0
    isolated_sensors = num_sensors - connected_sensors

    # Average Hop Count from connected sensors to any Gateway
    hop_counts = []
    gw_node_ids = set(gw["gateway_id"] for gw in COMMAND_GATEWAYS)

    for s_global_idx in sensor_placed_indices:
        s_row = df_locs.iloc[s_global_idx]
        sensor_id = f"SENS_{s_row['location_id']}"
        if sensor_id in G:
            shortest_path_len = float("inf")
            for gw_id in gw_node_ids:
                if nx.has_path(G, sensor_id, gw_id):
                    path_len = nx.shortest_path_length(G, sensor_id, gw_id)
                    if path_len < shortest_path_len:
                        shortest_path_len = path_len
            if shortest_path_len != float("inf"):
                hop_counts.append(shortest_path_len)

    avg_hops = float(np.mean(hop_counts)) if len(hop_counts) > 0 else 0.0

    return {
        "relay_indices": chosen_relays,
        "relay_nodes": relay_nodes_info,
        "sensor_connections": sensor_edges,
        "relay_gateway_connections": relay_gw_edges,
        "network_connectivity_pct": round(connectivity_pct, 2),
        "connected_sensor_count": connected_sensors,
        "isolated_sensor_count": isolated_sensors,
        "avg_hop_count": round(avg_hops, 2),
        "gateways": COMMAND_GATEWAYS,
        "num_relays_placed": len(chosen_relays),
    }


if __name__ == "__main__":
    from sensor_placement.sensor_optimizer import optimize_sensor_placement
    res_ga = optimize_sensor_placement(sensor_budget=40)
    net_res = optimize_communication_nodes(res_ga["placed_indices"], comm_node_budget=10)
    print(f"Network Optimization: {net_res['connected_sensor_count']}/{len(res_ga['placed_indices'])} sensors connected ({net_res['network_connectivity_pct']}%), Avg Hops: {net_res['avg_hop_count']}")
