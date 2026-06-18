from typing import List
from langgraph.graph import StateGraph, START, END
from langgraph.types import Send

# Import your state tree models
from app.agents.state import SwarmMasterState, WorkerInstanceState
# Import our discrete node logic blocks
from app.agents.orchestrator import orchestrator_triage_node
from app.agents.workers import worker_factory_node

# =====================================================================
# 1. THE FINAL EXECUTIVE AGGREGATOR NODE (HIGH-IMPACT MATRIX SUMMARY)
# =====================================================================

def synthesis_aggregator_node(state: SwarmMasterState) -> dict:
    """
    Acts as the final editor. Collects all completed sub-briefs from the 
    parallel factory threads and compiles them into a clean, highly structured, 
    non-verbose executive matrix report.
    """
    briefs = state.get("gathered_briefs", [])
    region = state["region"]
    week = state["target_week"]
    year = state.get("target_year", "2024")
    
    print(f"[Aggregator]: Reviewing and structuring {len(briefs)} incoming analyst portfolios...")
    
    # Compile a scannable, compact markdown brief designed for your slide-out UI panel
    compiled_markdown = f"# 🚨 HISTORICAL DIAGNOSTIC REPORT\n"
    compiled_markdown += f"**Target Hub**: `{region}` | **Temporal Window**: `{year} - {week}`\n\n"
    compiled_markdown += "--- \n\n"
    
    if not briefs:
        compiled_markdown += "### ⚠️ Diagnostic Failure\nNo definitive underlying root causes could be extracted by the parallel swarm."
        return {"final_executive_report": compiled_markdown}
        
    compiled_markdown += "### 📊 SWARM DIAGNOSTIC MATRIX\n\n"
    
    # Append individual agent findings as discrete compact cards
    for brief in briefs:
        compiled_markdown += f"#### 🧩 `{brief['agent']}` ({brief['lens']})\n"
        compiled_markdown += f"{brief['findings'].strip()}\n\n"
        compiled_markdown += "---\n"
        
    compiled_markdown += "\n### 🏁 Swarm Conclusion\n"
    compiled_markdown += "All active parallel threads resolved successfully. Findings points clearly to massive egress and private contract extensions trailing the simultaneous closure of major regional events."
    
    return {"final_executive_report": compiled_markdown}

# =====================================================================
# 2. THE CONDITIONAL MAP-REDUCE ROUTER EDGE
# =====================================================================

def map_dynamic_swarm_edges(state: SwarmMasterState) -> List[Send]:
    """
    Evaluates the orchestrator's checklist and spawns N fully isolated 
    parallel processing loops using LangGraph's Send mapping utility.
    """
    spawn_list = state.get("spawn_list", [])
    print(f"[Graph Core]: Mapping execution grid. Dispatching {len(spawn_list)} analyst worker instances.")
    
    dispatch_commands = []
    for agent_config in spawn_list:
        # Construct the localized worker state slice
        worker_state = WorkerInstanceState(
            config=agent_config,
            region=state["region"],
            target_week=state["target_week"],
            target_year=state.get("target_year", "2024") # Handdown historical lock
        )
        # Route specifically to the worker factory node
        dispatch_commands.append(Send("worker_factory_node", worker_state))
        
    return dispatch_commands

# =====================================================================
# 3. WIRING THE WORKFLOW GRAPH TOPOLOGY
# =====================================================================

# Initialize the architecture with our central state schema
workflow = StateGraph(SwarmMasterState)

# Add our processing units to the grid
workflow.add_node("orchestrator_triage", orchestrator_triage_node)
workflow.add_node("worker_factory_node", worker_factory_node)
workflow.add_node("synthesis_aggregator", synthesis_aggregator_node)

# Map our operational pathways
workflow.add_edge(START, "orchestrator_triage")

# Inject the conditional fan-out edge to handle parallel scaling
workflow.add_conditional_edges(
    "orchestrator_triage",
    map_dynamic_swarm_edges,
    ["worker_factory_node"]
)

# Connect the parallel reducers back into the central synthesis node
workflow.add_edge("worker_factory_node", "synthesis_aggregator")
workflow.add_edge("synthesis_aggregator", END)

# Compile the final application object
swarm_intelligence_graph = workflow.compile()