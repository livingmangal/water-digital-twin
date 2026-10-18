"""
Digital Twin Core — Network Graph Model & Mass-Balance Conservation Engine
Implements the topological node-link hydraulic network for the Ken-Betwa River Link.
"""

import os
import json
from dataclasses import dataclass
from enum import Enum
from typing import Dict, List, Any, Optional, Tuple
import networkx as nx
import numpy as np
import geopandas as gpd


class NodeType(str, Enum):
    RESERVOIR = "RESERVOIR"
    JUNCTION = "JUNCTION"
    DEMAND = "DEMAND"
    HEADWATER = "HEADWATER"
    CONFLUENCE = "CONFLUENCE"
    EFLOW_GAUGE = "EFLOW_GAUGE"


class EdgeType(str, Enum):
    RIVER_REACH = "RIVER_REACH"
    CANAL = "CANAL"
    OUTFLOW = "OUTFLOW"


@dataclass
class NodeState:
    node_id: str
    node_type: NodeType
    name: str
    storage_mcm: float = 0.0
    gross_capacity_mcm: float = 0.0
    dead_storage_mcm: float = 0.0
    inflow_mcm: float = 0.0
    outflow_mcm: float = 0.0
    spill_mcm: float = 0.0
    evaporation_mcm: float = 0.0
    demand_mcm: float = 0.0
    supply_mcm: float = 0.0
    deficit_mcm: float = 0.0
    coords: Tuple[float, float] = (0.0, 0.0)


@dataclass
class EdgeState:
    edge_id: str
    from_node: str
    to_node: str
    edge_type: EdgeType
    name: str
    flow_mcm: float = 0.0
    max_capacity_mcm: float = 9999.0
    loss_factor: float = 0.0
    pumping_head_m: float = 0.0
    energy_kwh: float = 0.0


class WaterTwinGraph:
    """
    Hydraulic Node-Link Directed Graph for Inter-Basin Water Transfer Twin.
    Maintains strict conservation of mass at every timestep:
    Storage(t) = Storage(t-1) + Inflows(t) - Outflows(t) - Evaporation(t) - Spill(t)
    """

    def __init__(self):
        self.graph = nx.DiGraph()
        self.nodes_data: Dict[str, NodeState] = {}
        self.edges_data: Dict[str, EdgeState] = {}
        self.current_step = 0
        self.history: List[Dict[str, Any]] = []

    @classmethod
    def from_geospatial(cls, data_dir: str) -> "WaterTwinGraph":
        """Constructs the hydraulic network directly from Phase 1 GeoJSON layers."""
        twin = cls()

        # 1. Load Reservoirs
        res_path = os.path.join(data_dir, "reservoirs.geojson")
        if os.path.exists(res_path):
            res_gdf = gpd.read_file(res_path)
            for _, row in res_gdf.iterrows():
                coords = (row.geometry.x, row.geometry.y)
                init_storage = row["dead_storage_mcm"] + 0.60 * row["live_capacity_mcm"]
                n_state = NodeState(
                    node_id=row["res_id"],
                    node_type=NodeType.RESERVOIR,
                    name=row["name"],
                    storage_mcm=init_storage,
                    gross_capacity_mcm=row["gross_capacity_mcm"],
                    dead_storage_mcm=row["dead_storage_mcm"],
                    coords=coords,
                )
                twin.add_node(n_state)

        # 2. Add Upstream Headwater & Intermediate Junction Nodes (real coordinates)
        headwaters = [
            ("KEN_HEADWATERS", "Ken Headwaters (Jabalpur / Kaimur)", NodeType.HEADWATER, (80.1500, 23.8500)),
            ("BETWA_HEADWATERS", "Betwa Headwaters (Raisen)", NodeType.HEADWATER, (77.3500, 23.0000)),
            ("GAUGE_PANNA", "Panna Reserve E-Flow Checkpoint", NodeType.EFLOW_GAUGE, (80.0500, 24.7200)),
            ("JUNCTION_BARWA_SAGAR", "Barwa Sagar Canal Outfall", NodeType.JUNCTION, (78.7480, 25.3680)),
            ("YAMUNA_KEN_CONFLUENCE", "Ken-Yamuna Confluence (Chilla Ghat)", NodeType.CONFLUENCE, (80.5167, 25.7667)),
            ("YAMUNA_BETWA_CONFLUENCE", "Betwa-Yamuna Confluence (Hamirpur)", NodeType.CONFLUENCE, (80.2125, 25.9175)),
        ]
        for nid, name, ntype, coords in headwaters:
            if nid not in twin.nodes_data:
                twin.add_node(NodeState(node_id=nid, node_type=ntype, name=name, coords=coords))

        # 3. Load Demands
        demands_path = os.path.join(data_dir, "demands.geojson")
        if os.path.exists(demands_path):
            demands_gdf = gpd.read_file(demands_path)
            for _, row in demands_gdf.iterrows():
                coords = (row.geometry.x, row.geometry.y)
                n_state = NodeState(
                    node_id=row["demand_id"],
                    node_type=NodeType.DEMAND,
                    name=row["name"],
                    demand_mcm=row["annual_demand_mcm"] / 12.0,
                    coords=coords,
                )
                twin.add_node(n_state)

        # 4. Load River Reaches
        rivers_path = os.path.join(data_dir, "rivers.geojson")
        if os.path.exists(rivers_path):
            rivers_gdf = gpd.read_file(rivers_path)
            for _, row in rivers_gdf.iterrows():
                cap_mcm = row["max_capacity_m3s"] * 2.592
                e_state = EdgeState(
                    edge_id=row["reach_id"],
                    from_node=row["from_node"],
                    to_node=row["to_node"],
                    edge_type=EdgeType.RIVER_REACH,
                    name=row["name"],
                    max_capacity_mcm=cap_mcm,
                    loss_factor=0.03,
                )
                twin.add_edge(e_state)

        # 5. Load Link Canal
        canals_path = os.path.join(data_dir, "canals.geojson")
        if os.path.exists(canals_path):
            canals_gdf = gpd.read_file(canals_path)
            for _, row in canals_gdf.iterrows():
                e_state = EdgeState(
                    edge_id=row["canal_id"],
                    from_node=row["from_node"],
                    to_node=row["to_node"],
                    edge_type=EdgeType.CANAL,
                    name=row["name"],
                    max_capacity_mcm=float(row["monthly_capacity_mcm"]),
                    loss_factor=row["loss_rate_pct"] / 100.0,
                    pumping_head_m=18.0,
                )
                twin.add_edge(e_state)

        # Connect canal outfall to Betwa system (Barwa Sagar to Parichha)
        twin.add_edge(EdgeState(
            edge_id="CANAL_OUTFALL_LINK",
            from_node="JUNCTION_BARWA_SAGAR",
            to_node="RES_PARICHHA",
            edge_type=EdgeType.CANAL,
            name="Barwa Sagar to Parichha Feed",
            max_capacity_mcm=250.0,
            loss_factor=0.02,
        ))

        # Connect Demands to serving nodes
        twin.add_edge(EdgeState(
            edge_id="FEED_DEMAND_MP",
            from_node="JUNCTION_BARWA_SAGAR",
            to_node="DEMAND_IRR_MP",
            edge_type=EdgeType.OUTFLOW,
            name="Canal Lift to MP Irrigation",
        ))
        twin.add_edge(EdgeState(
            edge_id="FEED_DEMAND_UP",
            from_node="RES_MATATILA",
            to_node="DEMAND_IRR_UP",
            edge_type=EdgeType.OUTFLOW,
            name="Matatila & Barwa Sagar Feed to UP Irrigation",
        ))
        twin.add_edge(EdgeState(
            edge_id="FEED_DEMAND_DRINKING",
            from_node="RES_PARICHHA",
            to_node="DEMAND_DRINKING",
            edge_type=EdgeType.OUTFLOW,
            name="Parichha Pipeline to Jhansi/Banda/Mahoba",
        ))
        twin.add_edge(EdgeState(
            edge_id="FEED_EFLOW_PANNA",
            from_node="GAUGE_PANNA",
            to_node="DEMAND_EFLOW_PANNA",
            edge_type=EdgeType.OUTFLOW,
            name="Ken Riverbed E-Flow",
        ))

        return twin

    def add_node(self, node: NodeState):
        self.nodes_data[node.node_id] = node
        self.graph.add_node(node.node_id, **node.__dict__)

    def add_edge(self, edge: EdgeState):
        self.edges_data[edge.edge_id] = edge
        self.graph.add_edge(edge.from_node, edge.to_node, **edge.__dict__)

    def step(
        self,
        inflows: Dict[str, float],
        demands: Dict[str, float],
        canal_transfer_mcm: float,
        evaporation_rates: Optional[Dict[str, float]] = None,
    ) -> Dict[str, Any]:
        """Advances the Digital Twin by one monthly timestep with strict mass balance."""
        self.current_step += 1
        evap_rates = evaporation_rates or {
            "RES_DAUDHAN": 0.015,
            "RES_RAJGHAT": 0.018,
            "RES_MATATILA": 0.020,
            "RES_PARICHHA": 0.025,
        }

        # Apply Inflows & Demands
        for nid, val in inflows.items():
            if nid in self.nodes_data:
                self.nodes_data[nid].inflow_mcm = max(0.0, float(val))

        for did, val in demands.items():
            if did in self.nodes_data:
                self.nodes_data[did].demand_mcm = max(0.0, float(val))

        # Track starting reservoir storage for mass-balance verification
        res_ids = ["RES_DAUDHAN", "RES_RAJGHAT", "RES_MATATILA", "RES_PARICHHA"]
        start_storage_tot = sum(self.nodes_data[r].storage_mcm for r in res_ids)

        # --- A. DONOR BASIN: Daudhan Dam Routing ---
        daudhan = self.nodes_data["RES_DAUDHAN"]
        ken_head_inflow = self.nodes_data["KEN_HEADWATERS"].inflow_mcm
        daudhan_direct_inflow = inflows.get("RES_DAUDHAN", 0.0)
        total_ken_inflow = ken_head_inflow + daudhan_direct_inflow
        daudhan.inflow_mcm = total_ken_inflow

        daudhan_evap = daudhan.storage_mcm * evap_rates.get("RES_DAUDHAN", 0.015)
        daudhan.evaporation_mcm = daudhan_evap

        panna_eflow_target = self.nodes_data["DEMAND_EFLOW_PANNA"].demand_mcm
        water_pool_daudhan = daudhan.storage_mcm + total_ken_inflow - daudhan_evap

        # 1. Release required E-flow down Ken river (Priority 1: minimum 15.6 MCM/mo = 6 m3/s lean floor)
        eflow_release = min(
            max(panna_eflow_target, 15.55),
            max(0.0, water_pool_daudhan - daudhan.dead_storage_mcm),
        )

        # 2. Canal Transfer (bounded by physical capacity & surplus above dead storage + eflow)
        canal_edge = self.edges_data["CANAL_KB_LINK"]
        desired_transfer = min(max(0.0, canal_transfer_mcm), canal_edge.max_capacity_mcm)
        surplus_for_transfer = max(0.0, water_pool_daudhan - daudhan.dead_storage_mcm - eflow_release)
        actual_transfer = min(desired_transfer, surplus_for_transfer)

        canal_edge.flow_mcm = actual_transfer
        canal_edge.energy_kwh = actual_transfer * 3633.0 * canal_edge.pumping_head_m
        canal_loss = actual_transfer * canal_edge.loss_factor
        transferred_delivered = actual_transfer - canal_loss

        # 3. Update Daudhan Storage and Spill
        net_daudhan_storage = water_pool_daudhan - eflow_release - actual_transfer
        daudhan_spill = 0.0
        if net_daudhan_storage > daudhan.gross_capacity_mcm:
            daudhan_spill = net_daudhan_storage - daudhan.gross_capacity_mcm
            daudhan.storage_mcm = daudhan.gross_capacity_mcm
        else:
            daudhan.storage_mcm = max(daudhan.dead_storage_mcm, net_daudhan_storage)

        daudhan.spill_mcm = daudhan_spill
        daudhan.outflow_mcm = eflow_release + actual_transfer + daudhan_spill

        # Ken River Downstream Flow (E-flow + Spill)
        ken_middle_flow = eflow_release + daudhan_spill
        self.edges_data["KEN_MIDDLE_PANNA"].flow_mcm = ken_middle_flow

        panna_node = self.nodes_data["DEMAND_EFLOW_PANNA"]
        panna_node.supply_mcm = ken_middle_flow
        panna_node.deficit_mcm = max(0.0, panna_eflow_target - ken_middle_flow)
        self.nodes_data["GAUGE_PANNA"].outflow_mcm = ken_middle_flow

        ken_lower_flow = ken_middle_flow * (1.0 - self.edges_data["KEN_LOWER"].loss_factor)
        self.edges_data["KEN_LOWER"].flow_mcm = ken_lower_flow
        self.nodes_data["YAMUNA_KEN_CONFLUENCE"].inflow_mcm = ken_lower_flow

        # --- B. CANAL DISTRIBUTION TO BUNDELKHAND MP & BETWA ---
        barwa_node = self.nodes_data["JUNCTION_BARWA_SAGAR"]
        barwa_node.inflow_mcm = transferred_delivered

        mp_irr_demand = self.nodes_data["DEMAND_IRR_MP"].demand_mcm
        mp_irr_supply = min(mp_irr_demand, transferred_delivered * 0.55)
        self.nodes_data["DEMAND_IRR_MP"].supply_mcm = mp_irr_supply
        self.nodes_data["DEMAND_IRR_MP"].deficit_mcm = max(0.0, mp_irr_demand - mp_irr_supply)

        canal_rem_for_betwa = transferred_delivered - mp_irr_supply

        # --- C. RECIPIENT BASIN: Betwa Cascade (Rajghat -> Matatila -> Parichha) ---
        # 1. Rajghat Dam
        rajghat = self.nodes_data["RES_RAJGHAT"]
        betwa_head_inflow = self.nodes_data["BETWA_HEADWATERS"].inflow_mcm
        rajghat_inflow = betwa_head_inflow + inflows.get("RES_RAJGHAT", 0.0)
        rajghat.inflow_mcm = rajghat_inflow
        rajghat_evap = rajghat.storage_mcm * evap_rates.get("RES_RAJGHAT", 0.018)
        rajghat.evaporation_mcm = rajghat_evap

        rajghat_pool = rajghat.storage_mcm + rajghat_inflow - rajghat_evap
        rajghat_release = min(max(35.0, rajghat_pool * 0.14), max(0.0, rajghat_pool - rajghat.dead_storage_mcm))

        rajghat_net = rajghat_pool - rajghat_release
        rajghat_spill = 0.0
        if rajghat_net > rajghat.gross_capacity_mcm:
            rajghat_spill = rajghat_net - rajghat.gross_capacity_mcm
            rajghat.storage_mcm = rajghat.gross_capacity_mcm
        else:
            rajghat.storage_mcm = max(rajghat.dead_storage_mcm, rajghat_net)

        rajghat.spill_mcm = rajghat_spill
        rajghat_total_outflow = rajghat_release + rajghat_spill
        rajghat.outflow_mcm = rajghat_total_outflow
        rajghat_to_matatila = rajghat_total_outflow * (1.0 - self.edges_data["BETWA_RAJGHAT_MATATILA"].loss_factor)
        self.edges_data["BETWA_RAJGHAT_MATATILA"].flow_mcm = rajghat_to_matatila

        # 2. Matatila Dam (post-sedimentation 882 MCM gross / 175 MCM dead) + Canal UP supplement
        matatila = self.nodes_data["RES_MATATILA"]
        matatila_inflow = rajghat_to_matatila + inflows.get("RES_MATATILA", 0.0)
        matatila.inflow_mcm = matatila_inflow
        matatila_evap = matatila.storage_mcm * evap_rates.get("RES_MATATILA", 0.020)
        matatila.evaporation_mcm = matatila_evap

        up_irr_demand = self.nodes_data["DEMAND_IRR_UP"].demand_mcm
        matatila_pool = matatila.storage_mcm + matatila_inflow - matatila_evap

        # Supply UP irrigation from Matatila live storage + Barwa Sagar Betwa supplement
        up_from_matatila = min(up_irr_demand, max(0.0, matatila_pool - matatila.dead_storage_mcm))
        up_remaining_need = max(0.0, up_irr_demand - up_from_matatila)
        up_from_canal = min(up_remaining_need, canal_rem_for_betwa * 0.65)
        up_irr_supply = up_from_matatila + up_from_canal

        self.nodes_data["DEMAND_IRR_UP"].supply_mcm = up_irr_supply
        self.nodes_data["DEMAND_IRR_UP"].deficit_mcm = max(0.0, up_irr_demand - up_irr_supply)

        canal_to_parichha = canal_rem_for_betwa - up_from_canal
        self.edges_data["CANAL_OUTFALL_LINK"].flow_mcm = canal_to_parichha

        matatila_release = min(
            max(25.0, (matatila_pool - up_from_matatila) * 0.18),
            max(0.0, matatila_pool - up_from_matatila - matatila.dead_storage_mcm),
        )
        matatila_net = matatila_pool - up_from_matatila - matatila_release
        matatila_spill = 0.0
        if matatila_net > matatila.gross_capacity_mcm:
            matatila_spill = matatila_net - matatila.gross_capacity_mcm
            matatila.storage_mcm = matatila.gross_capacity_mcm
        else:
            matatila.storage_mcm = max(matatila.dead_storage_mcm, matatila_net)

        matatila.spill_mcm = matatila_spill
        matatila_total_outflow = matatila_release + matatila_spill
        matatila.outflow_mcm = matatila_total_outflow + up_from_matatila
        matatila_to_parichha = matatila_total_outflow * (1.0 - self.edges_data["BETWA_MATATILA_PARICHHA"].loss_factor)
        self.edges_data["BETWA_MATATILA_PARICHHA"].flow_mcm = matatila_to_parichha

        # 3. Parichha Weir (68 MCM ICID Heritage Pondage)
        parichha = self.nodes_data["RES_PARICHHA"]
        parichha_inflow = matatila_to_parichha + canal_to_parichha + inflows.get("RES_PARICHHA", 0.0)
        parichha.inflow_mcm = parichha_inflow
        parichha_evap = parichha.storage_mcm * evap_rates.get("RES_PARICHHA", 0.025)
        parichha.evaporation_mcm = parichha_evap

        drinking_demand = self.nodes_data["DEMAND_DRINKING"].demand_mcm
        parichha_pool = parichha.storage_mcm + parichha_inflow - parichha_evap

        drinking_supply = min(drinking_demand, max(0.0, parichha_pool - parichha.dead_storage_mcm))
        self.nodes_data["DEMAND_DRINKING"].supply_mcm = drinking_supply
        self.nodes_data["DEMAND_DRINKING"].deficit_mcm = max(0.0, drinking_demand - drinking_supply)

        parichha_net = parichha_pool - drinking_supply
        parichha_spill = 0.0
        parichha_release = min(12.0, max(0.0, parichha_net - parichha.dead_storage_mcm))

        parichha_rem = parichha_net - parichha_release
        if parichha_rem > parichha.gross_capacity_mcm:
            parichha_spill = parichha_rem - parichha.gross_capacity_mcm
            parichha.storage_mcm = parichha.gross_capacity_mcm
        else:
            parichha.storage_mcm = max(parichha.dead_storage_mcm, parichha_rem)

        parichha.spill_mcm = parichha_spill
        parichha.outflow_mcm = drinking_supply + parichha_release + parichha_spill

        betwa_lower_flow = (parichha_release + parichha_spill) * (1.0 - self.edges_data["BETWA_LOWER"].loss_factor)
        self.edges_data["BETWA_LOWER"].flow_mcm = betwa_lower_flow
        self.nodes_data["YAMUNA_BETWA_CONFLUENCE"].inflow_mcm = betwa_lower_flow

        # End storage & Mass-balance audit across full network
        end_storage_tot = sum(self.nodes_data[r].storage_mcm for r in res_ids)
        tot_inflow_sys = total_ken_inflow + rajghat_inflow + inflows.get("RES_MATATILA", 0.0) + inflows.get("RES_PARICHHA", 0.0)
        tot_evap_sys = daudhan_evap + rajghat_evap + matatila_evap + parichha_evap
        tot_supply_sys = mp_irr_supply + up_irr_supply + drinking_supply
        tot_reach_loss = (
            canal_loss
            + (ken_middle_flow - ken_lower_flow)
            + (rajghat_total_outflow - rajghat_to_matatila)
            + (matatila_total_outflow - matatila_to_parichha)
            + ((parichha_release + parichha_spill) - betwa_lower_flow)
        )
        tot_yamuna_out = ken_lower_flow + betwa_lower_flow
        mass_balance_err = (start_storage_tot + tot_inflow_sys) - (
            end_storage_tot + tot_evap_sys + tot_supply_sys + tot_reach_loss + tot_yamuna_out
        )

        total_deficit = (
            self.nodes_data["DEMAND_IRR_MP"].deficit_mcm
            + self.nodes_data["DEMAND_IRR_UP"].deficit_mcm
            + self.nodes_data["DEMAND_DRINKING"].deficit_mcm
            + self.nodes_data["DEMAND_EFLOW_PANNA"].deficit_mcm
        )

        step_summary = {
            "step": self.current_step,
            "daudhan_storage": daudhan.storage_mcm,
            "rajghat_storage": rajghat.storage_mcm,
            "matatila_storage": matatila.storage_mcm,
            "parichha_storage": parichha.storage_mcm,
            "canal_transfer": actual_transfer,
            "canal_energy_kwh": canal_edge.energy_kwh,
            "panna_eflow_mcm": ken_middle_flow,
            "panna_eflow_deficit": self.nodes_data["DEMAND_EFLOW_PANNA"].deficit_mcm,
            "daudhan_spill": daudhan_spill,
            "total_flood_spill": daudhan_spill + rajghat_spill + matatila_spill + parichha_spill,
            "mp_irr_deficit": self.nodes_data["DEMAND_IRR_MP"].deficit_mcm,
            "up_irr_deficit": self.nodes_data["DEMAND_IRR_UP"].deficit_mcm,
            "drinking_deficit": self.nodes_data["DEMAND_DRINKING"].deficit_mcm,
            "total_water_deficit": total_deficit,
            "total_inflow_mcm": round(tot_inflow_sys, 2),
            "total_evap_mcm": round(tot_evap_sys, 2),
            "total_supply_mcm": round(tot_supply_sys, 2),
            "yamuna_outflow_mcm": round(tot_yamuna_out, 2),
            "mass_balance_error_mcm": round(mass_balance_err, 6),
        }
        self.history.append(step_summary)
        return step_summary

    def get_state_vector(self) -> np.ndarray:
        """Returns normalized state vector [Daudhan_fill%, Rajghat_fill%, Matatila_fill%, Parichha_fill%]."""
        d_fill = self.nodes_data["RES_DAUDHAN"].storage_mcm / self.nodes_data["RES_DAUDHAN"].gross_capacity_mcm
        r_fill = self.nodes_data["RES_RAJGHAT"].storage_mcm / self.nodes_data["RES_RAJGHAT"].gross_capacity_mcm
        m_fill = self.nodes_data["RES_MATATILA"].storage_mcm / self.nodes_data["RES_MATATILA"].gross_capacity_mcm
        p_fill = self.nodes_data["RES_PARICHHA"].storage_mcm / self.nodes_data["RES_PARICHHA"].gross_capacity_mcm
        return np.array([d_fill, r_fill, m_fill, p_fill], dtype=np.float32)

    def reset(self, initial_fill_pct: float = 0.50):
        """Resets all reservoirs to a specified fill percentage."""
        for nid in ["RES_DAUDHAN", "RES_RAJGHAT", "RES_MATATILA", "RES_PARICHHA"]:
            node = self.nodes_data[nid]
            node.storage_mcm = node.dead_storage_mcm + initial_fill_pct * (node.gross_capacity_mcm - node.dead_storage_mcm)
            node.spill_mcm = 0.0
            node.outflow_mcm = 0.0
            node.deficit_mcm = 0.0
        self.current_step = 0
        self.history.clear()
