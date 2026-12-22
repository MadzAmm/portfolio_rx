from typing import Any
import reflex as rx
from reflex_web.lib.loader import PROJECTS

# Data statis dimuat 1x di luar rx.State
_MBG: dict[str, Any] = PROJECTS.get("mbg-telemetry", {})
MBG_ROWS: list[dict[str, Any]] = _MBG.get("rows", [])
MBG_CLUSTERS: list[str] = _MBG.get("clusters", ["All"])


class MbgState(rx.State):
    selected_cluster: str = "All"
    max_transit: int = 150
    min_temp: float = 45.0
    x_metric: str = "transit_min"
    chart_mode: str = "composed"

    @rx.event
    def set_cluster(self, cluster: str):
        self.selected_cluster = cluster

    @rx.event
    def set_max_transit(self, val: list[int | float]):
        if val:
            self.max_transit = int(val[0])

    @rx.event
    def set_min_temp(self, val: list[int | float]):
        if val:
            self.min_temp = float(val[0])

    @rx.event
    def set_x_metric(self, metric: str):
        self.x_metric = metric

    @rx.event
    def set_chart_mode(self, mode: str):
        self.chart_mode = mode

    @rx.event
    def reset_filters(self):
        self.selected_cluster = "All"
        self.max_transit = 150
        self.min_temp = 45.0
        self.x_metric = "transit_min"
        self.chart_mode = "composed"

    @rx.var
    def filtered_data(self) -> list[dict[str, Any]]:
        rows = []
        for r in MBG_ROWS:
            if self.selected_cluster != "All" and r["cluster"] != self.selected_cluster:
                continue
            if r["transit_min"] > self.max_transit:
                continue
            if r["arrival_temp_c"] < self.min_temp:
                continue
            rows.append(r)

        if self.x_metric == "arrival_temp_c":
            return sorted(rows, key=lambda x: x["arrival_temp_c"])
        return sorted(rows, key=lambda x: x["transit_min"])

    @rx.var
    def cluster_summary(self) -> list[dict[str, Any]]:
        buckets: dict[str, list[dict[str, Any]]] = {}
        for r in self.filtered_data:
            buckets.setdefault(r["cluster"], []).append(r)

        summary = []
        for cluster_name, items in buckets.items():
            n = len(items)
            summary.append(
                {
                    "cluster": cluster_name,
                    "avg_waste": round(sum(i["plate_waste_pct"] for i in items) / n, 1),
                    "avg_spoilage": round(
                        sum(i["spoilage_index"] for i in items) / n, 1
                    ),
                    "avg_cost_k": round(
                        sum(i["effective_cost_k"] for i in items) / n, 2
                    ),
                    "total_trays": sum(i["trays_audited"] for i in items),
                }
            )
        return summary

    @rx.var
    def total_trays_label(self) -> str:
        total = sum(r["trays_audited"] for r in self.filtered_data)
        return f"{total:,}"

    @rx.var
    def avg_waste_label(self) -> str:
        rows = self.filtered_data
        if not rows:
            return "0.0%"
        avg = sum(r["plate_waste_pct"] for r in rows) / len(rows)
        return f"{avg:.1f}%"

    @rx.var
    def avg_cost_label(self) -> str:
        rows = self.filtered_data
        if not rows:
            return "Rp 0.0k"
        avg = sum(r["effective_cost_k"] for r in rows) / len(rows)
        return f"Rp {avg:.2f}k"

    @rx.var
    def high_risk_count(self) -> int:
        return sum(1 for r in self.filtered_data if r["spoilage_index"] >= 50.0)
