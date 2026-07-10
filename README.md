# Executive Strategy Dashboard 📈

Welcome to the **Executive Strategy Dashboard**, an advanced Multi-Agent Business Simulator. This project leverages the power of autonomous AI agents working collaboratively to analyze the impact of any proposed business decision or strategy.

By acting as a virtual C-Suite (CEO, CFO, CMO), the system evaluates proposals holistically and generates an interactive, graphical impact report.

---

## 🏗️ Architecture & Logic

The system is built on a streamlined, single-agent, structured-output architecture designed to maximize efficiency and minimize API rate limits while delivering multi-faceted insights.

### 1. The Agent (`agents.py`)
Instead of utilizing multiple disparate agents that consume heavy API quotas, we have engineered a highly sophisticated, unified agent: **The Executive Board**.
- **Role:** Think and evaluate from the combined perspectives of a visionary CEO, a meticulous CFO, and a creative CMO.
- **Logic:** This agent is prompted with a complex backstory that forces it to evaluate business decisions holistically, generating a consensus view without needing to delegate sub-tasks to other agents.

### 2. The Task & Structured Output (`tasks.py`)
The true power of this system lies in how we constrain the LLM's output using **Pydantic**.
- **Task Definition:** The agent is given the user's business proposal and instructed to assign impact scores (0 to 100) across five key metrics: *Revenue, Cost Efficiency, Brand, Morale, and Market Share*. (50 represents a neutral impact).
- **Pydantic Schema:** We define a `FinalImpactAnalysis` Pydantic model. CrewAI uses this to force the LLM to output perfectly formatted JSON containing both the numerical scores and the written summaries for the CEO, CFO, and CMO.

### 3. The Dashboard & Visualization (`app.py`)
The frontend provides a real-time, interactive user experience:
- **Streamlit:** Serves as the web framework, managing state, API key inputs, and loading indicators.
- **CrewAI Orchestration:** The user's input kicks off a sequential CrewAI process that calls the Google Gemini API.
- **Plotly Integration:** Once the JSON is parsed, we use Plotly's `Scatterpolar` (Radar Chart) to visually graph the impact scores. This provides an immediate, intuitive read on whether a decision is largely positive or negative for the company.

---

## 🛠️ Tech Stack

This project is built entirely in Python using modern AI frameworks and visualization libraries:

- **[CrewAI](https://www.crewai.com/):** The core framework used to orchestrate the AI agents, tasks, and processes.
- **[Google Gemini API](https://ai.google.dev/):** The underlying Large Language Model (specifically `gemini-2.5-flash`) handling the deep reasoning and data generation.
- **[Streamlit](https://streamlit.io/):** The rapid web-app framework used to build the beautiful, interactive dashboard UI.
- **[Plotly](https://plotly.com/python/):** A graphing library used to render the interactive, dynamic Radar Charts.
- **[Pydantic](https://docs.pydantic.dev/):** Used for data validation and ensuring the LLM returns strictly typed, structured JSON output.

---

## 🚀 Getting Started

### Prerequisites
- Python 3.9+
- A Google Gemini API Key

### Installation

1. **Clone or download this repository** to your local machine.
2. **Set up a virtual environment** (recommended):
   ```bash
   python -m venv venv
   # On Windows:
   .\venv\Scripts\activate
   # On macOS/Linux:
   source venv/bin/activate
   ```
3. **Install the dependencies:**
   ```bash
   pip install -r requirements.txt
   ```
4. **Set up your environment variables:**
   - Copy the `.env.example` file to `.env`.
   - Open `.env` and add your Gemini API key:
     ```env
     GEMINI_API_KEY=your_actual_api_key_here
     ```

## 💻 Running the Application

To launch the dashboard, run the following command in your terminal:

```bash
streamlit run app.py
```

This will start a local web server and open the application in your default web browser (typically at `http://localhost:8501`). 

### Usage Instructions
1. **API Key:** Enter your Gemini API Key in the sidebar (if it wasn't already loaded from the `.env` file).
2. **Proposal:** Type in a business decision you want the board to analyze (e.g., "Switching to a 4-day workweek", "Mandatory Return to Office", or "Launching a premium subscription tier").
3. **Analyze:** Click the **Analyze Impact** button.
4. **Results:** Wait a few seconds for the LLM to process. You will be presented with a beautiful Radar Chart mapping out the impact, and expandable text sections detailing the specific perspectives of the CEO, CFO, and CMO.
