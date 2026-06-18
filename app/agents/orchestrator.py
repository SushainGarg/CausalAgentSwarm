from typing import List, Dict
from pydantic import BaseModel, Field
from langchain_google_genai import ChatGoogleGenerativeAI
from app.core.config import settings
from app.agents.state import SwarmMasterState, AgentSpawnConfig

# =====================================================================
# 1. DEFINE THE STRUCTURED OUTPUT SCHEMA FOR THE ORCHESTRATOR
# =====================================================================

class OrchestrationDiscovery(BaseModel):
    """The formal JSON schema structure Gemini must respond with."""
    reasoning_justification: str = Field(
        description="A brief deduction explaining if the raw telemetry points to complex hidden movements (M&A, Marine issues, Sanctions)."
    )
    dynamic_spawns: List[AgentSpawnConfig] = Field(
        default=[],
        description="A list of completely custom engineered tracking profiles required above and beyond standard defaults."
    )

# =====================================================================
# 2. DEFINE THE BASELINE PLAYBOOK (GUARANTEED TO RUN)
# =====================================================================

def get_baseline_playbook(region: str, week: str, year: str) -> List[AgentSpawnConfig]:
    """Returns the foundational safety-net profiles anchored directly to our historical year lock."""
    return [
        AgentSpawnConfig(
            agent_name="Litigation Watch",
            specialty_lens="Regulatory, Court Actions & Local Penalties",
            system_prompt=(
                f"You are a legal analyst specializing in regional restrictions during the historical year {year}. "
                f"Search for local court filings, civil lawsuits, customs enforcement adjustments, or freeze orders taking place in this area."
            ),
            search_queries=[
                f"court filing lawsuit court case {region} {year} {week}",
                f"regulatory injunction enforcement freeze {region} {year}"
            ],
            depth_budget=2 # Standard baseline check depth
        ),
        AgentSpawnConfig(
            agent_name="Events & Logistics Scout",
            specialty_lens="High-Net-Worth Event Calendars",
            system_prompt=(
                f"You are an elite event logistics asset tracker looking at the year {year}. Target prominent global gatherings, "
                f"high-end galas, yacht regattas, economic forums, golf tournaments, or exclusive concerts occurring here."
            ),
            search_queries=[
                f"conference festival convention event summit {region} {year} {week}",
                f"vip luxury gathering schedule {region} {year}"
            ],
            depth_budget=2
        ),
        AgentSpawnConfig(
            agent_name="Property & Housing Tracker",
            specialty_lens="Luxury Real Estate & Villa Volatility",
            system_prompt=(
                f"You are an ultra-high-net-worth real estate market tracker. Isolate significant historical spikes in luxury villa "
                f"rentals, family office relocations, or ultra-premium residential listings matching the zone during {year}."
            ),
            search_queries=[
                f"luxury real estate market listing buy sell {region} {year} {week}",
                f"family office residential development villa {region} {year}"
            ],
            depth_budget=1 # Surface scan is usually enough for property baselines
        )
    ]

# =====================================================================
# 3. THE ORCHESTRATOR TRIAGE NODE
# =====================================================================

async def orchestrator_triage_node(state: SwarmMasterState) -> Dict:
    """
    Initializes the investigation. Deploys the safety-net baseline profiles and 
    leverages Gemini's native structured output engine to dynamically append hyper-specialized workers.
    """
    region = state["region"]
    week = state["target_week"]
    year = state.get("target_year", "2024") # 🔒 Pulling our historical year lock
    telemetry = state.get("telemetry_summary", "No baseline telemetry data supplied.")
    
    # Extract our new structured signals!
    exclusivity = state.get("luxury_exclusivity_index", 0.0)
    origins = state.get("top_origin_hubs", [])
    ratio = state.get("commercial_vs_private_ratio", 1.0)

    print(f"[Orchestrator]: Triggering investigative diagnostic over {region} for historical window {year}-{week}...")
    
    # 1. Load our guaranteed baseline safety-net list mapped to the target year
    master_spawn_list = get_baseline_playbook(region, week, year)
    
    # 2. Check if an API key is available to run advanced discovery
    if not settings.GEMINI_API_KEY:
        print("[Orchestrator Warning]: GEMINI_API_KEY missing. Proceeding strictly with baseline safety-net execution.")
        return {"spawn_list": master_spawn_list}
        
    try:
        # 3. Initialize Gemini 
        model = ChatGoogleGenerativeAI(
            model="gemini-2.5-flash", 
            api_key=settings.GEMINI_API_KEY,
            temperature=0.2
        )
        structured_llm = model.with_structured_output(OrchestrationDiscovery, method="json_schema")
        
        # 4. Synthesize structured dashboard telemetry parameters for our prompts
        dashboard_signals = (
            f"--- DASHBOARD METRICS CHANNEL ---\n"
            f"Target Location Hub (IATA Code): {region}\n"
            f"Luxury Exclusivity Rank: {exclusivity}/10.0\n"
            f"High-Volume Origin Nodes: {', '.join(origins)}\n"
            f"Private Jet Volume Ratio: {ratio}x multiplier\n"
            f"---------------------------------"
        )

        # Force disambiguation explicitly in system directives
        system_instruction = (
            f"You are the Core Director of a Multi-Agent Intelligence Swarm tracking aviation metrics for the year {year}.\n\n"
            f"CRITICAL DISAMBIGUATION RULES:\n"
            f"1. You must explicitly decode the 3-letter IATA code into its true physical region before suggestion rules (e.g. NCE = Nice/French Riviera/Cannes, France; TEB = Teterboro, NJ; LBG = Paris Le Bourget).\n"
            f"2. Never suggest agents that search for generic corporate names or completely different geographic regions sharing the acronym (e.g. NCE is Nice, NOT North Carolina).\n"
            f"3. All search_queries generated for custom agents MUST explicitly contain the year '{year}' and the resolved city/country name.\n"
            f"4. Assign a 'depth_budget' (1-3) based on severity. Standard categories (Litigation, Events, Property) are ALREADY running. Do NOT duplicate them."
        )
        
        user_prompt = f"{dashboard_signals}\n\nUnstructured Telemetry Prompt:\n{telemetry}"
        
        # 5. Invoke the structured call
        discovery: OrchestrationDiscovery = await structured_llm.ainvoke([
            ("system", system_instruction),
            ("human", user_prompt)
        ])
        
        print(f"[Orchestrator Reasoning]: {discovery.reasoning_justification}")
        
        # 6. Append dynamic custom agents if synthesized
        if discovery.dynamic_spawns:
            for custom_agent in discovery.dynamic_spawns:
                print(f"[Orchestrator]: Anomaly piggyback detected! Spawning custom worker: '{custom_agent.agent_name}' with Depth Budget: {custom_agent.depth_budget}")
                master_spawn_list.append(custom_agent)
        else:
            print("[Orchestrator]: No specialized indicators detected. Sticking purely to default playbooks.")
            
    except Exception as e:
        print(f"[Orchestrator Error]: Failed to evaluate advanced discovery track: {str(e)}. Falling back safely to baseline.")
        
    return {"spawn_list": master_spawn_list}