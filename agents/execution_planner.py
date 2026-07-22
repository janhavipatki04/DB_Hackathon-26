"""Execution Planner Agent responsible for compiling ordered deployment steps."""

from typing import Any, Dict, List


class ExecutionPlanner:
    """Agent that produces a topologically sorted execution plan."""

    def create_execution_plan(self, analyzed_resources: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Sort resources based on dependency tier and return step-by-step execution list.
        """
        # Sort by tier (ascending), then by service name for deterministic output
        sorted_resources = sorted(
            analyzed_resources,
            key=lambda r: (r.get("tier", 4), r.get("service", ""))
        )

        execution_steps = []
        for idx, res in enumerate(sorted_resources, start=1):
            execution_steps.append({
                "step": idx,
                "plugin": res.get("plugin", "unknown_plugin"),
                "service": res.get("service", "Unknown Service"),
                "configuration": res.get("configuration", {}),
                "prerequisites": res.get("prerequisites", [])
            })

        return execution_steps
