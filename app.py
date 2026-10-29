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
    page_title="Executive AI Boardroom • Strategic Simulator",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Load env variables
load_dotenv()

# --- ULTRA-MODERN CSS STYLING ---
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800&display=swap');

    html, body, [class*="css"] {
        font-family: 'Plus Jakarta Sans', sans-serif;
    }

    /* Gradient Hero Title */
    .hero-title {
        font-size: 2.7rem;
        font-weight: 800;
        letter-spacing: -0.03em;
        background: linear-gradient(135deg, #00f2fe 0%, #4facfe 50%, #00c6ff 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.2rem;
    }

    .hero-subtitle {
        color: #94a3b8;
        font-size: 1.05rem;
        font-weight: 400;
        margin-bottom: 1.8rem;
    }

    /* Glassmorphic Container */
    .glass-card {
        background: rgba(17, 24, 39, 0.7);
        backdrop-filter: blur(14px);
        -webkit-backdrop-filter: blur(14px);
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 16px;
        padding: 22px 24px;
        box-shadow: 0 10px 30px rgba(0, 0, 0, 0.4);
        margin-bottom: 20px;
    }

    /* KPI Stat Boxes */
    .kpi-box {
        background: rgba(15, 23, 42, 0.75);
        border: 1px solid rgba(255, 255, 255, 0.07);
        border-radius: 14px;
        padding: 16px 20px;
        transition: transform 0.2s ease, border-color 0.2s ease;
    }
    .kpi-box:hover {
        transform: translateY(-2px);
        border-color: rgba(0, 242, 254, 0.4);
    }
    .kpi-label {
        color: #64748b;
        font-size: 0.8rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        margin-bottom: 6px;
    }
    .kpi-value {
        font-size: 1.8rem;
        font-weight: 800;
        color: #f8fafc;
        line-height: 1.2;
    }
    .kpi-delta {
        font-size: 0.85rem;
        font-weight: 600;
        margin-top: 4px;
    }
    .delta-pos { color: #10b981; }
    .delta-neg { color: #f43f5e; }
    .delta-neu { color: #94a3b8; }

    /* Modern Badges */
    .badge {
        display: inline-flex;
        align-items: center;
        gap: 6px;
        padding: 6px 14px;
        border-radius: 9999px;
        font-weight: 600;
        font-size: 0.88rem;
        letter-spacing: 0.02em;
    }
    .badge-emerald {
        background: rgba(16, 185, 129, 0.15);
        color: #34d399;
        border: 1px solid rgba(16, 185, 129, 0.35);
    }
    .badge-amber {
        background: rgba(245, 158, 11, 0.15);
        color: #fbbf24;
        border: 1px solid rgba(245, 158, 11, 0.35);
    }
    .badge-rose {
        background: rgba(244, 63, 94, 0.15);
        color: #fb7185;
        border: 1px solid rgba(244, 63, 94, 0.35);
    }

    /* Executive Persona Cards */
    .persona-card {
        border-radius: 14px;
        padding: 20px;
        height: 100%;
        border: 1px solid rgba(255, 255, 255, 0.08);
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.2);
    }
    .persona-ceo {
        background: linear-gradient(180deg, rgba(30, 41, 59, 0.85) 0%, rgba(15, 23, 42, 0.95) 100%);
        border-top: 3px solid #38bdf8;
    }
    .persona-cfo {
        background: linear-gradient(180deg, rgba(20, 45, 40, 0.85) 0%, rgba(15, 23, 42, 0.95) 100%);
        border-top: 3px solid #10b981;
    }
    .persona-cmo {
        background: linear-gradient(180deg, rgba(45, 25, 45, 0.85) 0%, rgba(15, 23, 42, 0.95) 100%);
        border-top: 3px solid #ec4899;
    }

    .persona-header {
        display: flex;
        align-items: center;
        gap: 12px;
        margin-bottom: 12px;
    }
    .persona-avatar {
        font-size: 1.8rem;
        background: rgba(255, 255, 255, 0.06);
        padding: 8px;
        border-radius: 12px;
    }
    .persona-title {
        font-size: 1.15rem;
        font-weight: 700;
        color: #f8fafc;
        margin: 0;
    }
    .persona-subtitle {
        font-size: 0.78rem;
        color: #94a3b8;
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }
    .persona-body {
        font-size: 0.92rem;
        line-height: 1.6;
        color: #cbd5e1;
    }

    /* Preset chip button styling */
    div[data-testid="stHorizontalBlock"] button {
        border-radius: 20px !important;
        font-size: 0.85rem !important;
        padding: 4px 14px !important;
        background: rgba(255, 255, 255, 0.05) !important;
        border: 1px solid rgba(255, 255, 255, 0.1) !important;
        color: #cbd5e1 !important;
    }
    div[data-testid="stHorizontalBlock"] button:hover {
        border-color: #00f2fe !important;
        color: #00f2fe !important;
        background: rgba(0, 242, 254, 0.08) !important;
    }

    /* Tab styling */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
    }
    .stTabs [data-baseweb="tab"] {
        border-radius: 8px;
        padding: 10px 18px;
        font-weight: 600;
    }
</style>
""", unsafe_allow_html=True)


def create_radar_chart(scores_dict):
    """Draws an ultra-modern 360-degree radar chart."""
    categories = ['Revenue', 'Cost Efficiency', 'Brand Reputation', 'Employee Morale', 'Market Share']
    scores = [
        scores_dict.get("revenue_score", 50),
        scores_dict.get("cost_efficiency_score", 50),
        scores_dict.get("brand_score", 50),
        scores_dict.get("morale_score", 50),
        scores_dict.get("market_share_score", 50)
    ]
    
    closed_categories = categories + [categories[0]]
    closed_scores = scores + [scores[0]]

    fig = go.Figure()

    # Dotted neutral reference circle
    fig.add_trace(go.Scatterpolar(
        r=[50] * 6,
        theta=closed_categories,
        mode='lines',
        name='Neutral Baseline (50)',
        line=dict(color='rgba(148, 163, 184, 0.4)', dash='dash', width=1.5),
        hoverinfo='skip'
    ))

    # Proposal impact polygon with neon cyan styling
    fig.add_trace(go.Scatterpolar(
        r=closed_scores,
        theta=closed_categories,
        fill='toself',
        name='Simulated Impact',
        fillcolor='rgba(0, 242, 254, 0.25)',
        line=dict(color='#00f2fe', width=3),
        marker=dict(size=9, color='#ffffff', line=dict(color='#00f2fe', width=2)),
        hovertemplate="<b>%{theta}</b><br>Score: %{r}/100<extra></extra>"
    ))

    fig.update_layout(
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font=dict(color='#e2e8f0', family='Plus Jakarta Sans, sans-serif'),
        polar=dict(
            bgcolor='rgba(15, 23, 42, 0.4)',
            radialaxis=dict(
                visible=True,
                range=[0, 100],
                tickvals=[0, 25, 50, 75, 100],
                ticktext=['0', '25', 'Neutral 50', '75', '100'],
                gridcolor='rgba(255, 255, 255, 0.08)',
                linecolor='rgba(255, 255, 255, 0.1)',
                angle=90
            ),
            angularaxis=dict(
                gridcolor='rgba(255, 255, 255, 0.08)',
                linecolor='rgba(255, 255, 255, 0.1)'
            )
        ),
        showlegend=True,
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=-0.25,
            xanchor="center",
            x=0.5,
            font=dict(size=12, color='#94a3b8')
        ),
        margin=dict(l=40, r=40, t=30, b=40),
        height=380
    )
    return fig


def create_viability_gauge(avg_score):
    """Draws an ultra-modern glowing gauge meter."""
    if avg_score >= 65:
        bar_color = "#10b981"
    elif avg_score >= 45:
        bar_color = "#f59e0b"
    else:
        bar_color = "#f43f5e"

    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=avg_score,
        domain={'x': [0, 1], 'y': [0, 1]},
        title={'text': "Strategic Viability Index", 'font': {'size': 16, 'color': '#94a3b8'}},
        number={'suffix': "/100", 'font': {'size': 32, 'color': '#f8fafc', 'family': 'Plus Jakarta Sans'}},
        gauge={
            'axis': {'range': [0, 100], 'tickwidth': 1, 'tickcolor': "rgba(255,255,255,0.3)"},
            'bar': {'color': bar_color, 'thickness': 0.32},
            'bgcolor': "rgba(255,255,255,0.02)",
            'borderwidth': 1,
            'bordercolor': "rgba(255,255,255,0.08)",
            'steps': [
                {'range': [0, 45], 'color': "rgba(244, 63, 94, 0.15)"},
                {'range': [45, 65], 'color': "rgba(245, 158, 11, 0.15)"},
                {'range': [65, 100], 'color': "rgba(16, 185, 129, 0.15)"}
            ],
            'threshold': {
                'line': {'color': "#ffffff", 'width': 3},
                'thickness': 0.8,
                'value': avg_score
            }
        }
    ))

    fig.update_layout(
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(color='#e2e8f0', family='Plus Jakarta Sans, sans-serif'),
        height=280,
        margin=dict(l=30, r=30, t=50, b=20)
    )
    return fig


def create_net_impact_chart(scores_dict):
    """Draws a sleek diverging bar chart showing net impact from neutral 50."""
    categories = ['Revenue', 'Cost Efficiency', 'Brand', 'Morale', 'Market Share']
    deviations = [
        scores_dict.get("revenue_score", 50) - 50,
        scores_dict.get("cost_efficiency_score", 50) - 50,
        scores_dict.get("brand_score", 50) - 50,
        scores_dict.get("morale_score", 50) - 50,
        scores_dict.get("market_share_score", 50) - 50
    ]

    colors = ['#10b981' if d >= 0 else '#f43f5e' for d in deviations]

    fig = go.Figure(go.Bar(
        x=deviations,
        y=categories,
        orientation='h',
        marker=dict(
            color=colors,
            line=dict(color='rgba(255,255,255,0.15)', width=1),
            opacity=0.9
        ),
        text=[f"{'+' if d > 0 else ''}{d}" for d in deviations],
        textposition='outside',
        textfont=dict(family='Plus Jakarta Sans', size=12, color='#e2e8f0'),
        hovertemplate="<b>%{y}</b><br>Net Shift: %{x} pts<extra></extra>"
    ))

    fig.update_layout(
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font=dict(color='#94a3b8', family='Plus Jakarta Sans, sans-serif'),
        title=dict(text="Net Deviation from Neutral Baseline (± 50)", font=dict(color='#f8fafc', size=15)),
        xaxis=dict(
            range=[-55, 55],
            zeroline=True,
            zerolinewidth=2,
            zerolinecolor='rgba(255,255,255,0.4)',
            gridcolor='rgba(255, 255, 255, 0.06)',
            title="Net Score Shift"
        ),
        yaxis=dict(autorange="reversed", gridcolor='rgba(255,255,255,0.06)'),
        margin=dict(l=30, r=40, t=50, b=30),
        height=320
    )
    return fig


def main():
    # --- HERO HEADER ---
    st.markdown('<div class="hero-title">Executive AI Boardroom</div>', unsafe_allow_html=True)
    st.markdown('<div class="hero-subtitle">Autonomous C-Suite strategic impact simulation powered by multi-perspective LLM reasoning.</div>', unsafe_allow_html=True)

    # --- SIDEBAR ---
    with st.sidebar:
        st.markdown("### ⚡ System Status")
        default_key = os.getenv("GEMINI_API_KEY", "")
        
        if default_key:
            st.markdown('<span class="badge badge-emerald">● Gemini API Connected</span>', unsafe_allow_html=True)
        else:
            st.markdown('<span class="badge badge-amber">○ API Key Required</span>', unsafe_allow_html=True)
            
        st.markdown("")
        api_key = st.text_input("Gemini API Key", value=default_key, type="password", help="Your Google Gemini API Key")

        st.markdown("---")
        st.markdown("### 👔 The Executive Council")
        
        st.markdown("""
        <div style="display: flex; flex-direction: column; gap: 10px; font-size: 0.9rem;">
            <div style="display: flex; align-items: center; gap: 10px;">
                <span style="font-size: 1.2rem;">👑</span>
                <div><b>Chief Executive Officer</b><br><span style="color:#64748b; font-size: 0.8rem;">Long-term Vision & Strategy</span></div>
            </div>
            <div style="display: flex; align-items: center; gap: 10px;">
                <span style="font-size: 1.2rem;">💰</span>
                <div><b>Chief Financial Officer</b><br><span style="color:#64748b; font-size: 0.8rem;">ROI & Cost Efficiency</span></div>
            </div>
            <div style="display: flex; align-items: center; gap: 10px;">
                <span style="font-size: 1.2rem;">📢</span>
                <div><b>Chief Marketing Officer</b><br><span style="color:#64748b; font-size: 0.8rem;">Brand Equity & Customer Trust</span></div>
            </div>
            <div style="display: flex; align-items: center; gap: 10px;">
                <span style="font-size: 1.2rem;">⚖️</span>
                <div><b>Consensus Synthesizer</b><br><span style="color:#64748b; font-size: 0.8rem;">Calculates Aggregate Viability</span></div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("---")
        st.caption("Powered by CrewAI • Gemini 2.5 • Plotly")

    # --- PROMPT INPUT & PRESETS ---
    st.markdown("##### 🎯 Strategic Proposal")
    
    # Preset quick-selection buttons
    st.caption("⚡ Quick Presets:")
    col_p1, col_p2, col_p3, col_p4 = st.columns(4)
    with col_p1:
        if st.button("💼 4-Day Workweek"):
            st.session_state["proposal_input"] = "Switching to a 4-day workweek with no salary reductions"
    with col_p2:
        if st.button("🤖 AI Customer Support"):
            st.session_state["proposal_input"] = "Replacing Tier-1 customer support entirely with AI chatbots"
    with col_p3:
        if st.button("🏢 Mandatory RTO"):
            st.session_state["proposal_input"] = "Enforcing mandatory 5-days-a-week return to office"
    with col_p4:
        if st.button("🚀 Enterprise Pivot"):
            st.session_state["proposal_input"] = "Pivoting from B2C consumers to enterprise B2B contracts only"

    current_val = st.session_state.get("proposal_input", "")
    topic = st.text_input(
        "Enter any business decision to analyze:",
        value=current_val,
        placeholder="e.g. Acquiring our largest rival for $50M, or Raising prices by 30% across all tiers",
        label_visibility="collapsed"
    )

    btn_col, _ = st.columns([1, 3])
    with btn_col:
        run_analysis = st.button("🚀 Convene Board & Simulate", type="primary", use_container_width=True)

    # --- SIMULATION EXECUTION ---
    if run_analysis:
        if not api_key:
            st.error("⚠️ Please provide a Gemini API Key in the sidebar.")
            return

        if not topic.strip():
            st.warning("⚠️ Please enter a strategic proposal.")
            return

        os.environ["GEMINI_API_KEY"] = api_key

        with st.spinner("🧠 The Executive Board is deliberating across finance, strategy, and market impact..."):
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

                scores = {
                    "Revenue": data.get("revenue_score", 50),
                    "Cost Efficiency": data.get("cost_efficiency_score", 50),
                    "Brand Reputation": data.get("brand_score", 50),
                    "Employee Morale": data.get("morale_score", 50),
                    "Market Share": data.get("market_share_score", 50)
                }

                avg_viability = round(sum(scores.values()) / len(scores), 1)
                best_metric = max(scores, key=scores.get)
                worst_metric = min(scores, key=scores.get)
                risk = data.get("risk_level", "Medium")
                recommendation = data.get("recommendation", "Proceed with Caution")

                # Recommendation badge color
                if avg_viability >= 65:
                    rec_badge = f'<span class="badge badge-emerald">● Verdict: {recommendation}</span>'
                elif avg_viability >= 45:
                    rec_badge = f'<span class="badge badge-amber">● Verdict: {recommendation}</span>'
                else:
                    rec_badge = f'<span class="badge badge-rose">● Verdict: {recommendation}</span>'

                risk_badge = "badge-rose" if risk.lower() == "high" else ("badge-amber" if risk.lower() == "medium" else "badge-emerald")

                st.markdown("---")
                
                # --- HEADER OF REPORT ---
                st.markdown(f"""
                <div style="display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; margin-bottom: 20px;">
                    <div>
                        <h3 style="margin: 0; font-weight: 700; color: #f8fafc;">Simulation Report: <span style="color: #38bdf8;">"{topic}"</span></h3>
                        <span style="color: #64748b; font-size: 0.85rem;">Deliberated by Autonomous C-Suite Board</span>
                    </div>
                    <div style="display: flex; gap: 10px; margin-top: 10px;">
                        {rec_badge}
                        <span class="badge {risk_badge}">Risk: {risk}</span>
                    </div>
                </div>
                """, unsafe_allow_html=True)

                # --- 1. MODERN KPI SCORECARD ---
                k1, k2, k3, k4 = st.columns(4)
                
                delta_class = "delta-pos" if avg_viability >= 50 else "delta-neg"
                diff_sign = "+" if avg_viability >= 50 else ""
                
                with k1:
                    st.markdown(f"""
                    <div class="kpi-box">
                        <div class="kpi-label">🎯 Viability Index</div>
                        <div class="kpi-value">{avg_viability}<span style="font-size: 1rem; color: #64748b;">/100</span></div>
                        <div class="kpi-delta {delta_class}">{diff_sign}{avg_viability - 50:.1f} pts vs neutral</div>
                    </div>
                    """, unsafe_allow_html=True)

                with k2:
                    st.markdown(f"""
                    <div class="kpi-box">
                        <div class="kpi-label">🛡️ Risk Severity</div>
                        <div class="kpi-value">{risk}</div>
                        <div class="kpi-delta delta-neu">Departmental variance</div>
                    </div>
                    """, unsafe_allow_html=True)

                with k3:
                    st.markdown(f"""
                    <div class="kpi-box">
                        <div class="kpi-label">🚀 Top Opportunity</div>
                        <div class="kpi-value" style="font-size: 1.4rem;">{best_metric}</div>
                        <div class="kpi-delta delta-pos">+{scores[best_metric] - 50} pts net impact</div>
                    </div>
                    """, unsafe_allow_html=True)

                with k4:
                    st.markdown(f"""
                    <div class="kpi-box">
                        <div class="kpi-label">⚠️ Key Vulnerability</div>
                        <div class="kpi-value" style="font-size: 1.4rem;">{worst_metric}</div>
                        <div class="kpi-delta delta-neg">{scores[worst_metric] - 50:+} pts net impact</div>
                    </div>
                    """, unsafe_allow_html=True)

                st.markdown("<br>", unsafe_allow_html=True)

                # --- 2. TABS: VISUALS, PERSONAS, EXPORT ---
                t_viz, t_exec, t_exp = st.tabs([
                    "📊 Strategic Analytics & Charts", 
                    "👔 Executive Board Perspectives", 
                    "📄 Full Report & Export"
                ])

                with t_viz:
                    col_v1, col_v2 = st.columns([1, 1])
                    with col_v1:
                        st.markdown("##### 🕸️ 360° Multi-Departmental Polygon")
                        st.caption("Gains extend past the dashed 50-point boundary. Contractions indicate risk.")
                        fig_radar = create_radar_chart(data)
                        st.plotly_chart(fig_radar, use_container_width=True)

                    with col_v2:
                        st.markdown("##### ⏱️ Viability Gauge")
                        st.caption("Consensus aggregate health score across all 5 operational pillars.")
                        fig_gauge = create_viability_gauge(avg_viability)
                        st.plotly_chart(fig_gauge, use_container_width=True)

                    st.markdown("---")
                    st.markdown("##### ⚖️ Net Shift by Department")
                    fig_bars = create_net_impact_chart(data)
                    st.plotly_chart(fig_bars, use_container_width=True)

                with t_exec:
                    st.markdown("##### 🎙️ Executive Board Transcripts")
                    c1, c2, c3 = st.columns(3)
                    
                    with c1:
                        st.markdown(f"""
                        <div class="persona-card persona-ceo">
                            <div class="persona-header">
                                <div class="persona-avatar">👑</div>
                                <div>
                                    <div class="persona-title">CEO</div>
                                    <div class="persona-subtitle">Vision & Strategy</div>
                                </div>
                            </div>
                            <div class="persona-body">{data.get("ceo_summary", "No commentary provided.")}</div>
                        </div>
                        """, unsafe_allow_html=True)

                    with c2:
                        st.markdown(f"""
                        <div class="persona-card persona-cfo">
                            <div class="persona-header">
                                <div class="persona-avatar">💰</div>
                                <div>
                                    <div class="persona-title">CFO</div>
                                    <div class="persona-subtitle">Financials & ROI</div>
                                </div>
                            </div>
                            <div class="persona-body">{data.get("cfo_summary", "No commentary provided.")}</div>
                        </div>
                        """, unsafe_allow_html=True)

                    with c3:
                        st.markdown(f"""
                        <div class="persona-card persona-cmo">
                            <div class="persona-header">
                                <div class="persona-avatar">📢</div>
                                <div>
                                    <div class="persona-title">CMO</div>
                                    <div class="persona-subtitle">Brand & Customer Equity</div>
                                </div>
                            </div>
                            <div class="persona-body">{data.get("cmo_summary", "No commentary provided.")}</div>
                        </div>
                        """, unsafe_allow_html=True)

                with t_exp:
                    st.markdown("##### 📄 Exportable Executive Dossier")
                    report_md = f"""# Executive Strategy Impact Report
**Proposal Analyzed:** {topic}
**Overall Viability:** {avg_viability}/100
**Risk Assessment:** {risk}
**Board Verdict:** {recommendation}

## Departmental Scores (0-100)
- Revenue Impact: {scores['Revenue']}/100
- Cost Efficiency: {scores['Cost Efficiency']}/100
- Brand Reputation: {scores['Brand Reputation']}/100
- Employee Morale: {scores['Employee Morale']}/100
- Market Share: {scores['Market Share']}/100

## Executive Board Transcripts
### 👑 Chief Executive Officer (CEO)
{data.get("ceo_summary", "")}

### 💰 Chief Financial Officer (CFO)
{data.get("cfo_summary", "")}

### 📢 Chief Marketing Officer (CMO)
{data.get("cmo_summary", "")}
"""
                    st.text_area("Markdown Dossier", report_md, height=200)
                    st.download_button(
                        label="📥 Download Executive Report (.md)",
                        data=report_md,
                        file_name=f"executive_impact_report.md",
                        mime="text/markdown"
                    )

            except Exception as e:
                st.error(f"❌ Deliberation error: {str(e)}")


if __name__ == "__main__":
    main()
