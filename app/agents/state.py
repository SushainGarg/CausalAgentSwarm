import operator
from typing import List, Dict, Annotated
from pydantic import BaseModel, Field
from typing_extensions import TypedDict

class AgentSpawnConfig(BaseModel):
    """The tailored blueprint used to spin up an automated analyst cell."""
    agent_name: str = Field(description="The display identity of the worker (e.g., 'M&A Scout')")
    specialty_lens: str = Field(description="The analytical perspective this agent must hold")
    system_prompt: str = Field(description="Custom localized runtime directives generated for this incident")
    search_queries: List[str] = Field(description="Targeted queries optimized for searching live web indices")
    depth_budget: int = Field(default=2, description="Number of recursive research loops this agent is permitted to chase.")

class WorkerInstanceState(BaseModel):
    """The isolated state handed to a parallel execution track."""
    config: AgentSpawnConfig
    region: str
    target_week: str
    target_year: str = "2024"  # 🔒 Historical anchor lock
    
    # 📊 NEW STRUCTURED DASHBOARD SIGNAL PAYLOAD (Locks geographic anchors)
    luxury_exclusivity_index: float = 0.0
    top_origin_hubs: List[str] = Field(default_factory=list)
    commercial_vs_private_ratio: float = 1.0

class SwarmMasterState(TypedDict):
    """The global dictionary tracking data across the entire LangGraph infrastructure."""
    region: str
    target_week: str           # e.g., "Week 22"
    target_year: str           # e.g., "2024"
    telemetry_summary: str     # Raw text logs
    
    # 📊 NEW STRUCTURED DASHBOARD SIGNAL PAYLOAD
    luxury_exclusivity_index: float
    top_origin_hubs: List[str]
    commercial_vs_private_ratio: float
    
    spawn_list: List[AgentSpawnConfig]
    gathered_briefs: Annotated[List[Dict], operator.add] # Combines parallel outputs smoothly
    final_executive_report: str