<div align="center">

# 🔬 AI Research Agent

### 🚀 An Evidence-Grounded Multi-Agent Research & Analysis System

<p>
  <img src="https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white&style=for-the-badge" alt="Python" />
  <img src="https://img.shields.io/badge/LangGraph-Orchestration-1C3C3C?style=for-the-badge" alt="LangGraph" />
  <img src="https://img.shields.io/badge/Google-Gemini-8E75B2?logo=googlegemini&logoColor=white&style=for-the-badge" alt="Gemini" />
  <img src="https://img.shields.io/badge/Tavily-Web%20Search-00A67E?style=for-the-badge" alt="Tavily" />
  <img src="https://img.shields.io/badge/Streamlit-Frontend-FF4B4B?logo=streamlit&logoColor=white&style=for-the-badge" alt="Streamlit" />
</p>

**🧠 Plan → 🔎 Research → 🔍 Analyze → ✅ Verify → 🔁 Refine → 📝 Report**

<p>
  <a href="#-features">✨ Features</a> •
  <a href="#️-architecture">🏗️ Architecture</a> •
  <a href="#️-getting-started">⚙️ Getting Started</a> •
  <a href="#-usage">🚀 Usage</a> •
  <a href="#-evaluation-and-observability">📊 Evaluation and Observability</a> •
  <a href="#️-limitations">⚠️ Limitations</a> •
  <a href="#️-roadmap">🗺️ Roadmap</a>
</p>

</div>

---

## 📌 Overview

AI Research Agent turns complex questions into structured, source-referenced reports. Rather than relying on a single LLM call, it coordinates specialized stages that plan, research, analyze, verify and write. A bounded feedback loop triggers targeted follow-up research when evidence gaps are found.

---

## ✨ Features

<table>
<tr>
<td width="50%">

### 🧠 Query planning

Decomposes a research question into focused search tasks.

</td>
<td width="50%">

### ⚡ Parallel research

Runs independent search tasks asynchronously.

</td>
</tr>
<tr>
<td width="50%">

### 📚 Evidence synthesis

Consolidates retrieved information into structured context.

</td>
<td width="50%">

### 🔍 Claim verification

Checks whether important findings are supported by the collected evidence.

</td>
</tr>
<tr>
<td width="50%">

### 🔁 Targeted retries

Revisits weak or incomplete findings within a fixed retry limit.

</td>
<td width="50%">

### 📝 Report generation

Produces organized reports with source references.

</td>
</tr>
<tr>
<td width="50%">

### 📊 Quality evaluation

Combines programmatic checks with optional LLM-based judging.

</td>
<td width="50%">

### 💰 Cost and observability

Tracks available token usage, estimated cost and latency.

</td>
</tr>
</table>

## 🏗️ Architecture

[LangGraph](https://github.com/langchain-ai/langgraph) coordinates the workflow as a graph, with conditional transitions controlling how information moves between stages.

```mermaid
flowchart TD
    A[User query] --> B[Streamlit interface]
    B --> C[Planner]
    C --> D[Parallel research: Tavily]
    D --> E[Synthesizer]
    E --> F[Analyst]
    F --> G[Fact checker]
    G -->|Evidence gaps| H[Targeted retry]
    H --> D
    G -->|Verified or retry limit reached| I[Writer]
    I --> J[Programmatic evaluation]
    J --> K[LLM-as-judge]
    K --> L[Report, sources and metrics]
```

| Component    | Responsibility                                              |
|--------------|-------------------------------------------------------------|
| 🧠 Planner | Breaks the question into focused research queries           |
| 🌐 Research | Retrieves relevant web information through Tavily           |
| 📚 Synthesizer | Consolidates the retrieved evidence                         |
| 🔍 Analyst | Analyzes findings and identifies key insights               |
| Fact checker | Assesses whether claims have sufficient evidence            |
| ✍️ Writer | Generates the final structured report                       |
| 📊 Evaluator | Assesses the quality of the generated report                |

## 🛠️ Technology Stack

<p align="center">
  <img src="https://skillicons.dev/icons?i=python,git,github" alt="Python, Git and GitHub" />
</p>

| Technology    | Purpose                                    |
|---------------|--------------------------------------------|
| Python 3.11   | Core application                           |
| LangGraph     | Workflow orchestration                     |
| LangChain     | LLM and tool integration                   |
| Google Gemini | Reasoning, analysis and report generation  |
| Tavily        | Web search                                 |
| Streamlit     | User interface                             |
| asyncio       | Concurrent task execution                  |
| Pydantic      | Structured data validation                 |

## 📂 Project Structure

```text
AI-Research-Agent/
├── app.py               # Streamlit application
├── graph_agent.py       # LangGraph workflow orchestration
├── async_research.py    # Asynchronous research utilities
├── agent.py             # Agent implementation
├── tools.py             # Research and tool integrations
├── cost_tracker.py      # LLM usage and cost tracking
├── observability.py     # Execution monitoring
├── claim_evaluator.py   # Claim and evidence evaluation
├── evaluate_agent.py    # Agent evaluation utilities
├── benchmark.py         # Benchmarking experiments
├── search_test.py       # Search functionality tests
├── requirements.txt     # Python dependencies
├── .env.example         # Environment configuration template
├── .gitignore
└── README.md
```

## ⚙️ Getting Started

### Prerequisites

- Python 3.11
- Git
- A Google Gemini API key
- A Tavily API key

### Installation

1. Clone the repository:

   ```bash
   git clone https://github.com/anurag22114/AI-Research-Agent.git
   cd AI-Research-Agent
   ```

2. Create and activate a virtual environment:

   ```bash
   # Windows
   py -3.11 -m venv .venv
   .venv\Scripts\activate

   # macOS / Linux
   python3.11 -m venv .venv
   source .venv/bin/activate
   ```

3. Install dependencies:

   ```bash
   python -m pip install --upgrade pip
   pip install -r requirements.txt
   ```

4. Create a `.env` file in the project root, using `.env.example` as a reference:

   ```dotenv
   GOOGLE_API_KEY=your_google_api_key
   TAVILY_API_KEY=your_tavily_api_key
   MODEL_NAME=your_configured_gemini_model
   ```

   > **Note:** Never commit real API credentials to version control.

## 🚀 Usage

Start the application:

```bash
streamlit run app.py
```

Open the URL shown in the terminal (usually `http://localhost:8501`), enter a research question and start the workflow. When it completes, review the report, its sources and the evaluation and cost metrics.

Example queries:

- *Analyze the evolution of agentic AI systems and their applications in enterprise automation.*
- *Compare Retrieval-Augmented Generation and long-context language models for enterprise knowledge systems.*
- *Evaluate the impact of AI agents on software development workflows and engineering productivity.*

## 📊 Evaluation and Observability

| Area                    | What is covered                                                        |
|-------------------------|------------------------------------------------------------------------|
| Programmatic evaluation | Report structure, source availability, completeness, validation rules  |
| LLM-as-judge            | Relevance, completeness, evidence grounding, clarity, overall quality  |
| Usage tracking          | Token usage, estimated API cost, latency, per-call usage               |

> **Note:** Evaluation scores are assessment signals, not proof of factual correctness. Validate them against manually reviewed examples before treating them as performance metrics.

## 🛡️ Reliability and Security

- Retries are bounded to prevent indefinite research loops.
- External API errors should be handled explicitly, and quota exhaustion should not trigger repeated retries.
- Credentials belong in environment variables. Keep `.env`, virtual environments and logs out of version control.
- Retrieved web content should be treated as untrusted input.

## ⚠️ Limitations

- Research quality depends on the availability and reliability of web sources.
- LLM-generated analysis may contain incorrect or unsupported statements.
- Claim verification does not guarantee factual accuracy.
- Model and search APIs may impose quotas and rate limits.
- Additional LLM calls increase execution time and cost.
- Cost estimates depend on available usage metadata and configured pricing.

## 🗺️ Roadmap

- [ ] FastAPI backend for REST access
- [ ] Docker packaging
- [ ] Cloud deployment
- [ ] Automated tests for graph nodes and transitions
- [ ] Manually reviewed research benchmark
- [ ] Improved workflow tracing
- [ ] Live progress updates
- [ ] Persistent research history
- [ ] Downloadable reports
- [ ] Authentication and API access control

## 🤝 Contributing

Contributions are welcome. Fork the repository, create a feature branch, test your changes and submit a pull request with a clear description.

## 👨‍💻 Author

<div align="center">

<a href="https://github.com/anurag22114"><img src="https://github.com/anurag22114.png" width="120" alt="Anurag" /></a>

### Anurag

**AI Engineering · Machine Learning · Generative AI · Multi-Agent Systems**

<a href="https://github.com/anurag22114"><img src="https://img.shields.io/badge/GitHub-anurag22114-181717?style=for-the-badge&logo=github" alt="GitHub profile" /></a>

⭐ **If you find this project useful, consider giving it a star!**

</div>
