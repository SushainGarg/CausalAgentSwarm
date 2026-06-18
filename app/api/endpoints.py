import json
import asyncio
from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import StreamingResponse
from app.agents.graph import swarm_intelligence_graph

router = APIRouter()

@router.get("/investigate")
async def investigate_anomaly_stream(
    region: str = Query("NCE"),
    week: str = Query("Week 22"),
    exclusivity_rank: float = Query(9.4), # 👈 Pulled right from your slider
    origins: str = Query("TEB,LBG,VNY"),   # 👈 Comma-separated top sources
    telemetry: str = Query("Private jet spike noted...")
):
    initial_state = {
        "region": region,
        "target_week": week,
        "target_year": "2024",
        "luxury_exclusivity_index": exclusivity_rank,
        "top_origin_hubs": [o.strip() for o in origins.split(",")],
        "commercial_vs_private_ratio": 4.2,
        "telemetry_summary": telemetry,
        "spawn_list": [],
        "gathered_briefs": []
    }

    async def event_generator():
        print(f"[API Lane]: Establishing streaming connection for {region} ({week})...")
        try:
            # Stream the graph step-by-step using LangGraph's async stream interface
            async for event in swarm_intelligence_graph.astream(initial_state, stream_mode="updates"):
                # An event is a dict mapping node_name -> output updates
                for node_name, node_output in event.items():
                    
                    # Prepare a standardized JSON packet for our frontend sidebar listeners
                    stream_payload = {
                        "node_activated": node_name,
                        "data_snapshot": {}
                    }

                    # Customize telemetry packets based on which node just checked in
                    if node_name == "orchestrator_triage":
                        stream_payload["data_snapshot"] = {
                            "spawn_count": len(node_output.get("spawn_list", [])),
                            "agents": [a.agent_name for a in node_output.get("spawn_list", [])]
                        }
                    elif node_name == "worker_factory_node":
                        # Parallel workers return lists of briefs to accumulate
                        briefs = node_output.get("gathered_briefs", [])
                        if briefs:
                            stream_payload["data_snapshot"] = {
                                "latest_worker_finished": briefs[-1].get("agent"),
                                "lens_applied": briefs[-1].get("lens")
                            }
                    elif node_name == "synthesis_aggregator":
                        stream_payload["data_snapshot"] = {
                            "markdown_report": node_output.get("final_executive_report")
                        }

                    # Format the token correctly as an SSE data transmission lane block
                    yield f"data: {json.dumps(stream_payload)}\n\n"
                    await asyncio.sleep(0.1) # Small throttle to allow frontend state updates
                    
            # Explicitly signal the frontend connection that the swarm has resolved and disconnected safely
            yield "data: {\"status\": \"COMPLETE\"}\n\n"

        except Exception as e:
            print(f"[API Stream Error Boundary]: {str(e)}")
            error_payload = {"status": "ERROR", "message": f"Swarm runtime breach: {str(e)}"}
            yield f"data: {json.dumps(error_payload)}\n\n"

    return StreamingResponse(event_generator(), media_type="text/event-stream")