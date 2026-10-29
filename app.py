import os
import json
import streamlit as st
import plotly.graph_objects as go
from dotenv import load_dotenv
from crewai import Crew, Process

# Import from our existing logic
from agents import create_executive_board
from tasks import create_board_task

# Page config
st.set_page_config(
    page_title="Executive Strategy Dashboard",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Load env variables
load_dotenv()

# Custom CSS for styling
st.markdown("""
<style>
    .metric-card {
        background-color: #1a1e24;
        border-radius: 10px;
        padding: 15px 20px;
        border-left: 5px solid #00b4d8;
        margin-bottom: 10px;
    }
    .badge-pill {
        display: inline-block;
        padding: 4px 12px;
        border-radius: 20px;
        font-weight: 600;
        font-size: 0.85rem;
    }
    .badge-green { background-color: #1b4332; color: #74c69d; border: 1px solid #2d6a4f; }
    .badge-amber { background-color: #4a3c10; color: #ffb703; border: 1px solid #b08968; }
    .badge-red { background-color: #49111c; color: #ff4d6d; border: 1px solid #800f2f; }
</style>
""", unsafe_allow_html=True)


def create_radar_chart(scores_dict):
    """Draws an enhanced interactive 360-degree radar chart."""
    categories = ['Revenue', 'Cost Efficiency', 'Brand', 'Morale', 'Market Share']
    scores = [
        scores_dict.get("revenue_score", 50),
        scores_dict.get("cost_efficiency_score", 50),
        scores_dict.get("brand_score", 50),
        scores_dict.get("morale_score", 50),
        scores_dict.get("market_share_score", 50)
    ]
    
    # Close the loop
    closed_categories = categories + [categories[0]]
    closed_scores = scores + [scores[0]]

    fig = go.Figure()

    # Neutral reference boundary (at 50)
    fig.add_trace(go.Scatterpolar(
        r=[50] * 6,
        theta=closed_categories,
        mode='lines',
        name='Neutral Baseline (50)',
        line=dict(color='rgba(200, 200, 200, 0.4)', dash='dash', width=1.5),
        hoverinfo='skip'
    ))

    # Proposal impact polygon
    fig.add_trace(go.Scatterpolar(
        r=closed_scores,
        theta=closed_categories,
        fill='toself',
        name='Proposal Impact',
        fillcolor='rgba(0, 180, 216, 0.35)',
        line=dict(color='#00b4d8', width=3),
        marker=dict(size=8, color='#90e0ef')
    ))

    fig.update_layout(
        polar=dict(
            radialaxis=dict(
                visible=True,
                range=[0, 100],
                tickvals=[0, 25, 50, 75, 100],
                ticktext=['0', '25', 'Neutral 50', '75', '100'],
                gridcolor='rgba(255, 255, 255, 0.1)',
                angle=90
            ),
            angularaxis=dict(
                gridcolor='rgba(255, 255, 255, 0.1)',
                linecolor='rgba(255, 255, 255, 0.2)'
            )
        ),
        showlegend=True,
        legend=dict(orientation="h", yanchor="bottom", y=-0.2, xanchor="center", x=0.5),
        margin=dict(l=40, r=40, t=30, b=40),
        height=380
    )
    return fig


def create_viability_gauge(avg_score):
    """Draws an interactive gauge meter for overall viability."""
    if avg_score >= 65:
        bar_color = "#2ec4b6"
    elif avg_score >= 45:
        bar_color = "#ffb703"
    else:
        bar_color = "#e63946"

    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=avg_score,
        domain={'x': [0, 1], 'y': [0, 1]},
        title={'text': "Strategic Viability Index", 'font': {'size': 18}},
        gauge={
            'axis': {'range': [0, 100], 'tickwidth': 1, 'tickcolor': "white"},
            'bar': {'color': bar_color, 'thickness': 0.3},
            'bgcolor': "rgba(0,0,0,0)",
            'borderwidth': 1,
            'bordercolor': "gray",
            'steps': [
                {'range': [0, 45], 'color': "rgba(230, 57, 70, 0.25)"},
                {'range': [45, 65], 'color': "rgba(255, 183, 3, 0.25)"},
                {'range': [65, 100], 'color': "rgba(46, 196, 182, 0.25)"}
            ],
            'threshold': {
                'line': {'color': "white", 'width': 3},
                'thickness': 0.75,
                'value': avg_score
            }
        }
    ))

    fig.update_layout(
        height=260,
        margin=dict(l=30, r=30, t=50, b=20)
    )
    return fig


def create_net_impact_chart(scores_dict):
    """Draws a diverging bar chart showing positive/negative deviation from 50 (neutral)."""
    categories = ['Revenue', 'Cost Efficiency', 'Brand', 'Morale', 'Market Share']
    deviations = [
        scores_dict.get("revenue_score", 50) - 50,
        scores_dict.get("cost_efficiency_score", 50) - 50,
        scores_dict.get("brand_score", 50) - 50,
        scores_dict.get("morale_score", 50) - 50,
        scores_dict.get("market_share_score", 50) - 50
    ]

    colors = ['#2ec4b6' if d >= 0 else '#e63946' for d in deviations]

    fig = go.Figure(go.Bar(
        x=deviations,
        y=categories,
        orientation='h',
        marker=dict(color=colors, line=dict(color='rgba(255,255,255,0.2)', width=1)),
        text=[f"{'+' if d > 0 else ''}{d}" for d in deviations],
        textposition='outside'
    ))

    fig.update_layout(
        title="Net Deviation from Neutral Baseline (± from 50)",
        xaxis=dict(
            range=[-55, 55],
            zeroline=True,
            zerolinewidth=2,
            zerolinecolor='white',
            gridcolor='rgba(255, 255, 255, 0.1)',
            title="Deviation from Neutral Baseline"
        ),
        yaxis=dict(autorange="reversed"),
        margin=dict(l=30, r=40, t=50, b=30),
        height=320
    )
    return fig


def main():
    st.title("📈 Executive Strategy & Impact Simulator")
    st.markdown("Simulate an autonomous C-Suite board (CEO, CFO, CMO) to deliberate and graphically map any business proposal.")

    # Sidebar configuration
    with st.sidebar:
        st.header("⚙️ Configuration")
        default_key = os.getenv("GEMINI_API_KEY", "")
        api_key = st.text_input("Gemini API Key", value=default_key, type="password", help="Your Google Gemini API Key")

        st.markdown("---")
        st.header("👔 The C-Suite Board")
        st.markdown("🏛️ **CEO** • Long-term Vision & Strategy")
        st.markdown("💰 **CFO** • ROI, Budget & Cost Efficiency")
        st.markdown("📢 **CMO** • Market Position & Brand Equity")
        st.markdown("⚖️ **Synthesizer** • Consensus & Risk Modeling")

        st.markdown("---")
        st.markdown("### 💡 Example Proposals")
        if st.button("4-Day Workweek"):
            st.session_state["example_topic"] = "Switching company to a 4-day workweek with same salary"
        if st.button("Replace Support with AI"):
            st.session_state["example_topic"] = "Replacing Tier-1 customer support entirely with AI chatbots"
        if st.button("Mandatory Return to Office"):
            st.session_state["example_topic"] = "Enforcing mandatory 5 days a week return to office"

    # Main Input Area
    st.markdown("### 🎯 Enter a Strategic Proposal")
    default_input = st.session_state.get("example_topic", "")
    topic = st.text_input(
        "What corporate decision should the board analyze?",
        value=default_input,
        placeholder="e.g. Acquiring our primary competitor for $50M, or Switching to a remote-first culture"
    )

    col_btn, _ = st.columns([2, 5])
    with col_btn:
        run_analysis = st.button("🚀 Analyze Strategic Impact", type="primary", use_container_width=True)

    if run_analysis:
        if not api_key:
            st.error("⚠️ Please provide a Gemini API Key in the sidebar.")
            return

        if not topic.strip():
            st.warning("⚠️ Please enter a proposal to analyze.")
            return

        # Set the API key explicitly for this run
        os.environ["GEMINI_API_KEY"] = api_key

        with st.spinner("🧠 The Executive Board is convening to model impact across all departments..."):
            try:
                board = create_executive_board()
                t_board = create_board_task(board, topic)

                crew = Crew(
                    agents=[board],
                    tasks=[t_board],
                    process=Process.sequential,
                    verbose=True
                )

                result = crew.kickoff()

                # Parse JSON
                try:
                    if hasattr(t_board.output, 'json_dict') and t_board.output.json_dict:
                        data = t_board.output.json_dict
                    else:
                        output_str = str(result)
                        if "```json" in output_str:
                            output_str = output_str.split("```json")[1].split("```")[0]
                        elif "```" in output_str:
                            output_str = output_str.split("```")[1].split("```")[0]
                        data = json.loads(output_str.strip())
                except Exception:
                    data = {
                        "ceo_summary": "Board deliberation parsed as raw text. Recommendation remains neutral.",
                        "cfo_summary": "Financial impact modeled as baseline neutral.",
                        "cmo_summary": "Market reaction expected to align with baseline expectations.",
                        "revenue_score": 50,
                        "cost_efficiency_score": 50,
                        "brand_score": 50,
                        "morale_score": 50,
                        "market_share_score": 50,
                        "recommendation": "Review Proposals Carefully",
                        "risk_level": "Medium"
                    }

                # Compute high-level analytics
                scores = {
                    "Revenue": data.get("revenue_score", 50),
                    "Cost Efficiency": data.get("cost_efficiency_score", 50),
                    "Brand": data.get("brand_score", 50),
                    "Morale": data.get("morale_score", 50),
                    "Market Share": data.get("market_share_score", 50)
                }

                avg_viability = round(sum(scores.values()) / len(scores), 1)
                best_metric = max(scores, key=scores.get)
                worst_metric = min(scores, key=scores.get)
                risk = data.get("risk_level", "Medium")
                recommendation = data.get("recommendation", "Proceed with Caution")

                st.markdown("---")
                st.subheader(f"📊 Executive Strategic Report: *\"{topic}\"*")

                # --- 1. TOP EXECUTIVE KPI SCORECARD ---
                kpi1, kpi2, kpi3, kpi4 = st.columns(4)
                with kpi1:
                    delta_val = f"{avg_viability - 50:+.1f} vs baseline"
                    st.metric(label="🎯 Viability Index", value=f"{avg_viability}/100", delta=delta_val)
                with kpi2:
                    st.metric(label="🛡️ Risk Assessment", value=risk)
                with kpi3:
                    st.metric(label="🚀 Top Opportunity", value=best_metric, delta=f"{scores[best_metric]} pts")
                with kpi4:
                    st.metric(label="⚠️ Greatest Vulnerability", value=worst_metric, delta=f"{scores[worst_metric] - 50:+.0f} pts")

                # Recommendation banner
                rec_color = "badge-green" if avg_viability >= 65 else ("badge-amber" if avg_viability >= 45 else "badge-red")
                st.markdown(f"""
                <div style="padding: 12px 18px; border-radius: 8px; background: rgba(255,255,255,0.05); margin: 15px 0;">
                    <b>Executive Board Verdict:</b> <span class="badge-pill {rec_color}">{recommendation}</span>
                </div>
                """, unsafe_allow_html=True)

                # --- 2. GRAPHICAL VISUALIZATIONS ---
                tab_visuals, tab_perspectives, tab_raw = st.tabs([
                    "📊 Graphical Dashboards", 
                    "👔 Executive Board Breakdown", 
                    "📄 Full Report & Export"
                ])

                with tab_visuals:
                    v_col1, v_col2 = st.columns([1, 1])
                    with v_col1:
                        st.markdown("#### 🕸️ 360° Multi-Departmental Impact (Radar)")
                        st.caption("Polygon expands beyond the dotted baseline (50) for positive gains.")
                        fig_radar = create_radar_chart(data)
                        st.plotly_chart(fig_radar, use_container_width=True)

                    with v_col2:
                        st.markdown("#### ⏱️ Strategic Health Meter (Gauge)")
                        fig_gauge = create_viability_gauge(avg_viability)
                        st.plotly_chart(fig_gauge, use_container_width=True)

                    st.markdown("---")
                    st.markdown("#### ⚖️ Net Departmental Deviations (Relative to Neutral 50)")
                    fig_bars = create_net_impact_chart(data)
                    st.plotly_chart(fig_bars, use_container_width=True)

                with tab_perspectives:
                    p1, p2, p3 = st.columns(3)
                    with p1:
                        st.markdown("### 👑 CEO Perspective")
                        st.caption("Vision, Alignment & Strategic Moat")
                        st.info(data.get("ceo_summary", "No commentary provided."))
                    with p2:
                        st.markdown("### 💰 CFO Perspective")
                        st.caption("Cost, Runway & Profitability")
                        st.info(data.get("cfo_summary", "No commentary provided."))
                    with p3:
                        st.markdown("### 📢 CMO Perspective")
                        st.caption("Brand, Culture & Customer Loyalty")
                        st.info(data.get("cmo_summary", "No commentary provided."))

                with tab_raw:
                    report_md = f"""# Executive Strategy Impact Report
**Topic:** {topic}
**Overall Viability:** {avg_viability}/100
**Risk Assessment:** {risk}
**Board Verdict:** {recommendation}

## Metric Scores
- Revenue Impact: {scores['Revenue']}/100
- Cost Efficiency: {scores['Cost Efficiency']}/100
- Brand Reputation: {scores['Brand']}/100
- Employee Morale: {scores['Morale']}/100
- Market Share: {scores['Market Share']}/100

## Detailed Perspectives
### CEO
{data.get("ceo_summary", "")}

### CFO
{data.get("cfo_summary", "")}

### CMO
{data.get("cmo_summary", "")}
"""
                    st.text_area("Markdown Report Preview", report_md, height=220)
                    st.download_button(
                        label="📥 Download Executive Report (.md)",
                        data=report_md,
                        file_name="executive_impact_report.md",
                        mime="text/markdown"
                    )

            except Exception as e:
                st.error(f"❌ An error occurred during board analysis: {str(e)}")


if __name__ == "__main__":
    main()
