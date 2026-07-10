from crewai import Task
from pydantic import BaseModel, Field

class FinalImpactAnalysis(BaseModel):
    ceo_summary: str = Field(..., description="Summary of the CEO's perspective (vision & strategy)")
    cfo_summary: str = Field(..., description="Summary of the CFO's perspective (financials & ROI)")
    cmo_summary: str = Field(..., description="Summary of the CMO's perspective (brand & market share)")
    revenue_score: int = Field(..., description="Consensus impact on revenue (0-100, 50 is neutral)")
    cost_efficiency_score: int = Field(..., description="Consensus impact on cost efficiency (0-100, 50 is neutral)")
    brand_score: int = Field(..., description="Consensus impact on brand reputation (0-100, 50 is neutral)")
    morale_score: int = Field(..., description="Consensus impact on employee morale (0-100, 50 is neutral)")
    market_share_score: int = Field(..., description="Consensus impact on market share (0-100, 50 is neutral)")

def create_board_task(agent, term):
    return Task(
        description=f'Analyze the overall impact of the following proposed business decision: "{term}". You must think from the perspectives of a CEO, a CFO, and a CMO. Then, assign aggregate scores (0-100) for Revenue, Cost Efficiency, Brand, Morale, and Market Share. 50 represents a neutral impact.',
        expected_output='A JSON object containing the summaries from each perspective and the final scores. ONLY output valid JSON.',
        agent=agent,
        output_json=FinalImpactAnalysis
    )
