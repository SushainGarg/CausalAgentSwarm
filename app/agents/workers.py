import asyncio
from pydantic import BaseModel, Field
from typing import List, Dict
from langchain_google_genai import ChatGoogleGenerativeAI
from app.core.config import settings
from app.agents.state import WorkerInstanceState
from app.services.search_service import search_web

# =====================================================================
# 1. STRUCTURED SCHEMAS FOR WORKER INTERNAL THINKING
# =====================================================================

class SearchQueryOptimizer(BaseModel):
    """Schema for the lightweight query generation pass."""
    optimized_queries: List[str] = Field(
        description="3 highly targeted search strings blending the agent specialty lens with raw telemetry details."
    )

class DeepDiveAssessment(BaseModel):
    """Schema used by the agent to determine if a clue warrants an immediate second look."""
    uncovered_specific_clue: bool = Field(
        description="True if a specific corporate entity, project code, deal, or named individual was found that needs verification."
    )
    clue_justification: str = Field(
        description="A brief sentence explaining why this clue is critical to chasing the root cause."
    )
    deep_dive_query: str = Field(
        default="",
        description="A highly specific search string focused entirely on investigating that single uncovered clue."
    )

# =====================================================================
# 2. THE RECURSIVE WORKER RUNTIME FACTORY NODE (UNTHROTTLED PAID TIER)
# =====================================================================

async def worker_factory_node(state: WorkerInstanceState) -> Dict:
    config = state.config
    region = state.region
    week = state.target_week
    year = state.target_year
    
    # Pull incoming structured dashboard values for context injections
    exclusivity = state.luxury_exclusivity_index
    origins = state.top_origin_hubs
    
    print(f"[{config.agent_name}]: Core activated for {region} ({year}). Executing high-speed parallel track...")
    
    model = ChatGoogleGenerativeAI(
        model="gemini-2.5-flash", 
        api_key=settings.GEMINI_API_KEY, 
        temperature=0.2
    )

    # -----------------------------------------------------------------
    # STEP 1: THE TACTICAL SEARCH OPTIMIZER PASS (IMMEDIATE PARALLEL)
    # -----------------------------------------------------------------
    optimized_queries = config.search_queries 
    try:
        query_generator = model.with_structured_output(SearchQueryOptimizer, method="json_schema")
        
        # Formulate the resolved geographic context explicitly
        geo_anchor_prompt = (
            f"You are a Tactical Search Optimization Assistant specialized in historical investigations.\n"
            f"Agent Role: {config.agent_name} | Specialty Lens: {config.specialty_lens}\n"
            f"Target Location Resolved: IATA code '{region}'. (Strictly resolve this code to its true physical location, e.g., NCE = Nice/French Riviera/Cannes, France; TEB = Teterboro, NJ; LBG = Paris Le Bourget).\n"
            f"Target Temporal Window: Year {year}, {week}\n\n"
            f"DASHBOARD REAL-TIME METRICS:\n"
            f"- Top Origin Flights: {', '.join(origins)}\n"
            f"- Exclusivity Rank: {exclusivity}/10.0\n\n"
            f"CRITICAL ASSIGNMENT:\n"
            f"Generate 3 highly precise web search queries. Do NOT search for unrelated US states (e.g., North Carolina) "
            f"sharing acronyms. Every query MUST explicitly include the year '{year}' and the fully resolved city/region names."
        )
        # Direct parallel async execution
        optimization_res = await query_generator.ainvoke([("user", geo_anchor_prompt)])
        optimized_queries = optimization_res.optimized_queries
        print(f"[{config.agent_name}]: Search strings optimized for {year}. Targets: {optimized_queries}")
            
    except Exception as e:
        print(f"[{config.agent_name} Warning]: Optimizer pass failed ({str(e)}). Utilizing baseline queries.")

    # -----------------------------------------------------------------
    # STEP 2: EXECUTE PASS 1 SEARCH
    # -----------------------------------------------------------------
    pass1_raw_data = await search_web(optimized_queries)
    accumulated_evidence = f"### Pass 1 Preliminary Findings:\n{pass1_raw_data}"
    
    # -----------------------------------------------------------------
    # STEP 3: DYNAMIC RECURSIVE DEEP-DIVE LOOP (UNTHROTTLED)
    # -----------------------------------------------------------------
    current_depth = 1
    max_budget = config.depth_budget
    
    while current_depth < max_budget:
        try:
            clue_assessor = model.with_structured_output(DeepDiveAssessment, method="json_schema")
            assessment_prompt = (
                f"You are the internal audit mechanism for {config.agent_name}.\n"
                f"Review your accumulated web search discoveries for {region} during the historical year {year}, week {week}.\n"
                f"CRITICAL DISAMBIGUATION: Ensure all clues strictly pertain to the physical location of IATA code '{region}' (e.g. Nice, France; Teterboro, NJ; Paris Le Bourget). WIPE OUT irrelevant results concerning different regions.\n\n"
                f"Current Evidence Snippets:\n{accumulated_evidence}"
            )
            # Fired instantly without checking semaphores or waiting
            assessment: DeepDiveAssessment = await clue_assessor.ainvoke([("user", assessment_prompt)])
            
            if assessment.uncovered_specific_clue and assessment.deep_dive_query:
                current_depth += 1
                print(f"[{config.agent_name} 🎯 Deep Dive Level {current_depth} Activated]: {assessment.clue_justification}")
                
                secure_historical_query = f"{assessment.deep_dive_query} {year}"
                pass_n_raw_data = await search_web([secure_historical_query])
                accumulated_evidence += f"\n\n### Pass {current_depth} Deep-Dive Escalation [{assessment.clue_justification}]:\n{pass_n_raw_data}"
            else:
                print(f"[{config.agent_name}]: Signal matrix resolved at depth {current_depth}. Ending tracking loop.")
                break
                
        except Exception as e:
            print(f"[{config.agent_name} Warning]: Deep-dive assessment loop broken at depth {current_depth} ({str(e)}).")
            break

    # -----------------------------------------------------------------
    # STEP 4: FINAL REASONING SYNTHESIS (CONCISE LENGTH CONSTRAINED)
    # -----------------------------------------------------------------
    final_synthesis_prompt = (
        f"System Prompt Persona:\n{config.system_prompt}\n\n"
        f"Your mission is to write a highly compressed, ultra-concise subfield summary analysis explaining an anomaly at resolved IATA region '{region}' "
        f"during the historical year {year}, week {week} based strictly on your accumulated search findings.\n\n"
        f"CRITICAL CHRONOLOGY LIMITS:\n"
        f"1. Ignore any search findings or news items referring to years other than {year} (such as 2025 or 2026).\n"
        f"2. Isolate only the true physical location of IATA '{region}'.\n\n"
        f"CRITICAL STYLING & LENGTH CONSTRAINTS:\n"
        f"- Your total response MUST be under 120 words.\n"
        f"- Do NOT write long essays or write introductory overviews.\n"
        f"- Structure your output strictly as exactly two bullet points:\n"
        f"  * **Historical Context**: (One sentence explaining the baseline scene in {year})\n"
        f"  * **Causal Relationship**: (One or two sentences explaining why the telemetry spike directly occurred)\n\n"
        f"Accumulated Evidence Materialized:\n{accumulated_evidence}"
    )
    
    # Direct final processing call
    final_analysis_brief = await model.ainvoke([("user", final_synthesis_prompt)])
    
    return {
        "gathered_briefs": [{
            "agent": config.agent_name,
            "lens": config.specialty_lens,
            "findings": final_analysis_brief.content
        }]
    }