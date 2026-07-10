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
    layout="wide"
)

# Load env variables
load_dotenv()

def create_radar_chart(data):
    categories = ['Revenue', 'Cost Efficiency', 'Brand', 'Morale', 'Market Share']
    
    # 50 is neutral, so we can plot it relative to 100
    scores = [
        data.get("revenue_score", 50),
        data.get("cost_efficiency_score", 50),
        data.get("brand_score", 50),
        data.get("morale_score", 50),
        data.get("market_share_score", 50)
    ]
    
    # Close the loop for radar chart
    categories.append(categories[0])
    scores.append(scores[0])

    fig = go.Figure(data=go.Scatterpolar(
      r=scores,
      theta=categories,
      fill='toself',
      line_color='#00b4d8'
    ))

    fig.update_layout(
      polar=dict(
        radialaxis=dict(
          visible=True,
          range=[0, 100]
        )),
      showlegend=False,
      margin=dict(l=40, r=40, t=20, b=20)
    )
    
    return fig

def main():
    st.title("📈 Executive Strategy Dashboard")
    st.markdown("Simulate a C-Suite executive team to analyze the impact of any business proposal.")
    
    # Sidebar configuration
    with st.sidebar:
        st.header("⚙️ Configuration")
        
        default_key = os.getenv("GEMINI_API_KEY", "")
        api_key = st.text_input("Gemini API Key", value=default_key, type="password")
        
        st.markdown("---")
        st.header("👔 The C-Suite")
        st.markdown("**1. CEO** - Vision & Strategy")
        st.markdown("**2. CFO** - Financials & ROI")
        st.markdown("**3. CMO** - Brand & Market")
        st.markdown("**4. CSO** - Consensus Synthesizer")
    
    # Main Input Area
    st.markdown("### Enter a Business Proposal")
    topic = st.text_input("What decision should the board analyze?", placeholder="e.g. Switching to a 4-day workweek")
    
    if st.button("🚀 Analyze Impact", type="primary"):
        if not api_key:
            st.error("Please provide a Gemini API Key in the sidebar.")
            return
            
        if not topic:
            st.warning("Please enter a proposal.")
            return
            
        # Set the API key explicitly for this run
        os.environ["GEMINI_API_KEY"] = api_key
        
        # Instantiate Agent
        board = create_executive_board()
        
        # Instantiate Task
        t_board = create_board_task(board, topic)
        
        crew = Crew(
            agents=[board],
            tasks=[t_board],
            process=Process.sequential,
            verbose=True
        )
        
        st.markdown("---")
        
        with st.spinner("The C-Suite is deliberating in the boardroom..."):
            try:
                # Execute the crew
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
                except Exception as e:
                    data = {
                        "ceo_summary": "Could not parse JSON. Raw output: " + str(result),
                        "cfo_summary": "N/A",
                        "cmo_summary": "N/A",
                        "revenue_score": 50,
                        "cost_efficiency_score": 50,
                        "brand_score": 50,
                        "morale_score": 50,
                        "market_share_score": 50
                    }
                    st.warning("JSON parsing failed, falling back to raw output.")
                
                # Layout for dashboard
                col1, col2 = st.columns([1, 1])
                
                with col1:
                    st.subheader("Radar Chart: Proposal Impact")
                    st.caption("Values > 50 represent positive impact, < 50 negative impact.")
                    fig = create_radar_chart(data)
                    st.plotly_chart(fig, use_container_width=True)
                
                with col2:
                    st.subheader("Executive Summaries")
                    with st.expander("👑 CEO's Perspective", expanded=True):
                        st.write(data.get("ceo_summary", ""))
                    with st.expander("💰 CFO's Perspective", expanded=True):
                        st.write(data.get("cfo_summary", ""))
                    with st.expander("📢 CMO's Perspective", expanded=True):
                        st.write(data.get("cmo_summary", ""))
                
            except Exception as e:
                st.error(f"An error occurred: {str(e)}")

if __name__ == "__main__":
    main()
