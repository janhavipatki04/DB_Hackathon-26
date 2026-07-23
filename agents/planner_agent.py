"""Planner Agent responsible for reading infrastructure specifications and preparing planning contexts."""

import json
import os
from typing import Any, Dict, List


class PlannerAgent:
    """Agent that loads infrastructure_spec.json and prepares initial planning data."""

    def __init__(self, spec_path: str = "generated/infrastructure_spec.json"):
        self.spec_path = spec_path

    def read_specification(self) -> Dict[str, Any]:
        """Read and parse infrastructure_spec.json file."""
        if not os.path.exists(self.spec_path):
            raise FileNotFoundError(f"Infrastructure specification file not found at: {self.spec_path}")

        with open(self.spec_path, "r", encoding="utf-8") as f:
            spec_data = json.load(f)

        resources: List[Dict[str, Any]] = spec_data.get("resources", [])
        project_info: Dict[str, Any] = spec_data.get("project", {})

        return {
            "project": project_info,
            "resources": resources,
            "total_resources": len(resources)
        }
