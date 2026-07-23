"""LangGraph Workflow orchestrating Planner, Dependency, Plugin Selector, Execution Planner, and Observer nodes."""

from typing import Any, Dict, List, TypedDict
from langgraph.graph import StateGraph, START, END

from agents.planner_agent import PlannerAgent
from agents.dependency_agent import DependencyAgent
from agents.plugin_selector import PluginSelector
from agents.execution_planner import ExecutionPlanner
from agents.observer_agent import ObserverAgent


class WorkflowState(TypedDict, total=False):
    spec_path: str
    planner_data: Dict[str, Any]
    dependency_data: Dict[str, Any]
    plugin_data: List[Dict[str, Any]]
    execution_steps: List[Dict[str, Any]]
    logs: List[str]


def planner_node(state: WorkflowState) -> WorkflowState:
    """Planner Node: Read infrastructure specification file."""
    spec_path = state.get("spec_path", "generated/infrastructure_spec.json")
    planner = PlannerAgent(spec_path=spec_path)
    planner_data = planner.read_specification()
    
    logs = list(state.get("logs", []))
    logs.append("Planner Started")
    logs.append("Reading Infrastructure Specification")

    return {
        **state,
        "planner_data": planner_data,
        "logs": logs
    }


def dependency_node(state: WorkflowState) -> WorkflowState:
    """Dependency Analyzer Node: Detect resource dependencies."""
    planner_data = state.get("planner_data", {})
    resources = planner_data.get("resources", [])
    
    dep_agent = DependencyAgent()
    dependency_data = dep_agent.analyze_dependencies(resources)

    logs = list(state.get("logs", []))
    logs.append("Dependencies Calculated")

    return {
        **state,
        "dependency_data": dependency_data,
        "logs": logs
    }


def plugin_selector_node(state: WorkflowState) -> WorkflowState:
    """Plugin Selector Node: Map services to plugin directories."""
    dependency_data = state.get("dependency_data", {})
    resources = dependency_data.get("resources", [])

    selector = PluginSelector()
    plugin_data = selector.verify_and_resolve_plugins(resources)

    logs = list(state.get("logs", []))
    logs.append("Plugin Selection Started")

    return {
        **state,
        "plugin_data": plugin_data,
        "logs": logs
    }


def execution_planner_node(state: WorkflowState) -> WorkflowState:
    """Execution Planner Node: Compile ordered deployment steps."""
    plugin_data = state.get("plugin_data", [])

    planner = ExecutionPlanner()
    execution_steps = planner.create_execution_plan(plugin_data)

    logs = list(state.get("logs", []))
    logs.append("Execution Plan Generated")

    return {
        **state,
        "execution_steps": execution_steps,
        "logs": logs
    }


def observer_node(state: WorkflowState) -> WorkflowState:
    """Observer Node: Log human review status."""
    logs = list(state.get("logs", []))
    logs.append("Waiting For Human Approval")

    return {
        **state,
        "logs": logs
    }


def build_langgraph_workflow():
    """Construct StateGraph workflow."""
    workflow = StateGraph(WorkflowState)

    workflow.add_node("planner", planner_node)
    workflow.add_node("dependency", dependency_node)
    workflow.add_node("plugin_selector", plugin_selector_node)
    workflow.add_node("execution_planner", execution_planner_node)
    workflow.add_node("observer", observer_node)

    workflow.add_edge(START, "planner")
    workflow.add_edge("planner", "dependency")
    workflow.add_edge("dependency", "plugin_selector")
    workflow.add_edge("plugin_selector", "execution_planner")
    workflow.add_edge("execution_planner", "observer")
    workflow.add_edge("observer", END)

    return workflow.compile()


def run_langgraph_workflow(spec_path: str = "generated/infrastructure_spec.json", observer: ObserverAgent = None) -> Dict[str, Any]:
    """Execute compiled LangGraph workflow and append logs to Observer."""
    app = build_langgraph_workflow()

    initial_state: WorkflowState = {
        "spec_path": spec_path,
        "logs": []
    }

    final_state = app.invoke(initial_state)

    if observer:
        for msg in final_state.get("logs", []):
            observer.log(msg)

    return final_state
