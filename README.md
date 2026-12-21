# 🔬 AI Research Agent

### 🚀 An Evidence-Grounded Multi-Agent Research & Analysis System

\<p align="center">   \<img src="[https://img.shields.io/badge/Python-3.11-3776AB?style=for-the-badge&logo=python&logoColor=white](https://img.shields.io/badge/Python-3.11-3776AB?style=for-the-badge\&logo=python\&logoColor=white)" />   \<img src="[https://img.shields.io/badge/LangGraph-Agent%20Orchestration-1C3C3C?style=for-the-badge](https://img.shields.io/badge/LangGraph-Agent%20Orchestration-1C3C3C?style=for-the-badge)" />   \<img src="[https://img.shields.io/badge/Google-Gemini-8E75B2?style=for-the-badge&logo=googlegemini&logoColor=white](https://img.shields.io/badge/Google-Gemini-8E75B2?style=for-the-badge\&logo=googlegemini\&logoColor=white)" />   \<img src="[https://img.shields.io/badge/Tavily-Web%20Search-00A67E?style=for-the-badge](https://img.shields.io/badge/Tavily-Web%20Search-00A67E?style=for-the-badge)" />   \<img src="[https://img.shields.io/badge/Streamlit-Frontend-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white](https://img.shields.io/badge/Streamlit-Frontend-FF4B4B?style=for-the-badge\&logo=streamlit\&logoColor=white)" /> \</p>

\<p align="center">   \<strong>Plan → Research → Analyze → Verify → Refine → Report\</strong> \</p>

\<p align="center">   An intelligent research application that transforms complex questions into structured, evidence-backed reports through coordinated AI agents, parallel web research, claim verification, and quality evaluation. \</p>

\<p align="center">   \<a href="#-overview">Overview\</a> •   \<a href="#-key-features">Features\</a> •   \<a href="#-architecture">Architecture\</a> •   \<a href="#-installation--setup">Installation\</a> •   \<a href="#-usage">Usage\</a> •   \<a href="#-roadmap">Roadmap\</a> \</p>

---

## 📌 Overview

**AI Research Agent** is a multi-agent research system designed to automate complex information-gathering and analysis workflows.

Instead of depending on a single LLM call to generate an answer, the system coordinates multiple specialized stages, each responsible for a specific part of the research process.

The workflow decomposes a research question into focused tasks, retrieves information from the web, synthesizes evidence, analyzes findings, evaluates claim support, and generates a structured report.

A bounded feedback loop enables additional targeted research when important evidence gaps are identified.

The application also incorporates quality evaluation, observability, and LLM usage-cost tracking to make the research process more inspectable.

### 🎯 Project Objectives

- 🧠 Break complex questions into manageable research tasks.
- 🔎 Retrieve relevant information from multiple web sources.
- ⚡ Execute independent research operations asynchronously.
- 📚 Synthesize evidence into meaningful findings.
- ✅ Evaluate whether important claims have supporting evidence.
- 🔁 Revisit weak findings through controlled research retries.
- 📊 Assess report quality and monitor execution metrics.
- 💰 Track available token usage and estimated model costs.

---

## ✨ Key Features

\<table>
\<tr>
\<td width="50%">

### 🧠 Intelligent Planning

Decomposes complex research questions into focused search tasks.

\</td>
\<td width="50%">

### ⚡ Parallel Research

Uses asynchronous execution to retrieve information from independent search tasks.

\</td>
\</tr>
\<tr>
\<td width="50%">

### 📚 Evidence Synthesis

Combines retrieved information into structured research context.

\</td>
\<td width="50%">

### 🔍 Claim Verification

Evaluates whether important findings are adequately supported by collected evidence.

\</td>
\</tr>
\<tr>
\<td width="50%">

### 🔁 Targeted Retries

Revisits weak or incomplete findings through a bounded research loop.

\</td>
\<td width="50%">

### 📝 Report Generation

Produces organized research reports with relevant source references.

\</td>
\</tr>
\<tr>
\<td width="50%">

### 📊 Quality Evaluation

Combines programmatic checks and LLM-based judging where configured.

\</td>
\<td width="50%">

### 💰 Cost & Observability

Tracks available token usage, estimated costs, and execution latency.

\</td>
\</tr>
\</table>

---

## 🏗️ Architecture

The system uses **LangGraph** to coordinate research operations through a graph-based workflow.

Each stage has a defined responsibility, and conditional transitions control how information moves through the system.

### 🔄 Multi-Agent Workflow

```mermaid
flowchart TD
    A["👤 User Research Query"] --> B["🖥️ Streamlit Interface"]
    B --> C["🔗 LangGraph Workflow"]

    C --> D["🧠 Planner Agent"]
    D --> E["📋 Research Query Decomposition"]

    E --> F["⚡ Parallel Research"]
    F --> G["🌐 Tavily Search"]

    G --> H["📚 Evidence Synthesis"]
    H --> I["🔍 Analyst Agent"]

    I --> J["✅ Fact Checker"]

    J -->|"Evidence Gaps"| K["🔁 Targeted Research Retry"]
    K --> F

    J -->|"Verification Complete / Retry Limit"| L["✍️ Writer Agent"]

    L --> M["📄 Structured Research Report"]

    M --> N["📊 Programmatic Evaluation"]
    N --> O["🤖 LLM-as-Judge"]

    O --> P["📈 Final Results"]
    P --> Q["📚 Sources & Quality Metrics"]
    P --> R["💰 Cost & Observability"]
```

### 🧩 Agent Responsibilities

| Component          | Responsibility                                                 |
| ------------------ | -------------------------------------------------------------- |
| 🧠 Planner         | Breaks down the user's question into focused research queries. |
| 🌐 Research        | Retrieves relevant web information through Tavily.             |
| 📚 Synthesizer     | Consolidates the retrieved evidence.                           |
| 🔍 Analyst         | Analyzes findings and identifies key insights.                 |
| ✅ Fact Checker     | Evaluates whether claims have sufficient evidence.             |
| 🔁 Retry Mechanism | Performs additional targeted research when required.           |
| ✍️ Writer          | Generates the final structured report.                         |
| 📊 Evaluator       | Assesses the generated output.                                 |

### 🔁 End-to-End Execution

1. **Input:** User submits a research question.
2. **Planning:** The Planner creates focused research tasks.
3. **Retrieval:** Tavily retrieves information from the web.
4. **Synthesis:** Evidence is consolidated into research context.
5. **Analysis:** The Analyst interprets the available findings.
6. **Verification:** The Fact Checker evaluates claim support.
7. **Refinement:** Weak findings trigger additional research within the retry limit.
8. **Generation:** The Writer produces the final report.
9. **Evaluation:** Programmatic and LLM-based evaluation mechanisms assess the output.
10. **Monitoring:** Available usage, cost, and execution metrics are presented.

---

## 🛠️ Technology Stack

\<p align="center">
&#x20; \<img src="[https://skillicons.dev/icons?i=python,git,github,docker,fastapi](https://skillicons.dev/icons?i=python,git,github,docker,fastapi)" alt="Technology icons" />
\</p>

| Technology           | Purpose                                    |
| -------------------- | ------------------------------------------ |
| 🐍 Python 3.11       | Core application development               |
| 🔗 LangGraph         | Multi-agent workflow orchestration         |
| 🦜 LangChain         | LLM and tool integration                   |
| ✨ Google Gemini      | Reasoning, analysis, and report generation |
| 🌐 Tavily Search     | Web information retrieval                  |
| 🎨 Streamlit         | Interactive user interface                 |
| ⚡ asyncio            | Asynchronous task execution                |
| 📦 Pydantic          | Structured data validation, where used     |
| 📊 Custom Evaluation | Research output assessment                 |
| 💰 Cost Tracker      | LLM usage and estimated cost monitoring    |

---

## 📂 Project Structure

```text
AI_Agents/
│
├── 📄 app.py                  # Streamlit application and UI
├── 📄 graph_agent.py          # LangGraph workflow orchestration
├── 📄 async_research.py       # Asynchronous research utilities
│
├── 📄 agent.py                # Agent-related implementation
├── 📄 tools.py                # Research and tool integration
│
├── 📄 cost_tracker.py         # LLM usage and cost tracking
├── 📄 observability.py        # Execution monitoring
│
├── 📄 claim_evaluator.py      # Claim/evidence evaluation
├── 📄 evaluate_agent.py       # Agent evaluation utilities
├── 📄 benchmark.py            # Benchmarking experiments
│
├── 📄 search_test.py          # Search functionality testing
│
├── 📄 requirements.txt        # Python dependencies
├── 📄 .env.example            # Environment configuration template
├── 📄 .gitignore              # Git exclusion rules
└── 📄 README.md               # Project documentation
```

---

## ⚙️ Installation & Setup

Follow these steps to run the project locally.

### 📋 Prerequisites

Make sure you have:

- Python 3.11 or higher compatible with the project.
- Git installed.
- Google Gemini API key.
- Tavily API key.
- Internet connectivity.

### 1️⃣ Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/AI-Research-Agent.git

cd AI-Research-Agent
```

### 2️⃣ Create a Virtual Environment

**Windows**

```bash
py -3.11 -m venv .venv

.venv\Scripts\activate
```

**macOS / Linux**

```bash
python3.11 -m venv .venv

source .venv/bin/activate
```

### 3️⃣ Install Dependencies

```bash
python -m pip install --upgrade pip

pip install -r requirements.txt
```

### 4️⃣ Configure Environment Variables

Create a `.env` file in the project root using `.env.example` as a reference.

```dotenv
GOOGLE_API_KEY=your_google_api_key
TAVILY_API_KEY=your_tavily_api_key
MODEL_NAME=your_configured_gemini_model
```

> ⚠️ **Security Note:** Never commit actual API credentials to GitHub. Keep your `.env` file private and use placeholders in `.env.example`.

### 5️⃣ Launch the Application

```bash
streamlit run app.py
```

Open the local URL displayed in your terminal, usually:

```text
http://localhost:8501
```

---

## 🚀 Usage

Once the application is running:

1. Open the Streamlit interface.
2. Enter a research question.
3. Start the research workflow.
4. Allow the specialized agents to complete their tasks.
5. Review the final research report.
6. Inspect sources and supporting evidence.
7. Review available evaluation and cost metrics.

### 💡 Example Research Queries

**Example 1 — AI Agents**

```text
Analyze the evolution of agentic AI systems
and their applications in enterprise automation.
```

**Example 2 — RAG vs Long Context**

```text
Compare Retrieval-Augmented Generation and
long-context language models for enterprise knowledge systems.
```

**Example 3 — AI in Software Engineering**

```text
Evaluate the impact of AI agents on software
development workflows and engineering productivity.
```

---

## 📊 Evaluation & Observability

The project incorporates evaluation and monitoring capabilities to make the research workflow more inspectable.

### 🧪 Programmatic Evaluation

Deterministic checks assess properties defined by the implementation, such as:

- Required report structure.
- Source reference availability.
- Output completeness.
- Configured validation conditions.

### 🤖 LLM-as-Judge

An LLM-based evaluator can assess qualitative aspects such as:

- Relevance.
- Completeness.
- Evidence grounding.
- Clarity.
- Overall response quality.

### 💰 Usage & Cost Tracking

The custom cost tracker is designed to monitor:

- Available token usage.
- Estimated model API costs.
- Execution latency.
- Usage associated with model calls.

> **Note:** LLM-based evaluation is not a guarantee of factual correctness. Evaluation scores should be validated against manually reviewed examples before being used as definitive performance metrics.

---

## 🛡️ Reliability & Security

### Reliability Considerations

- 🔁 Bounded retries help prevent indefinite research loops.
- ⚡ Independent research operations can execute concurrently.
- 🚨 External API errors should be handled explicitly.
- 📉 Quota exhaustion should not trigger unnecessary repeated retries.
- 📊 Usage monitoring helps identify operational bottlenecks.

### Security Practices

- Store API credentials in environment variables.
- Exclude `.env` from version control.
- Exclude virtual environments and generated logs.
- Never expose secrets in source code or documentation.
- Treat retrieved web content as untrusted external input.

---

## ⚠️ Current Limitations

1. Research quality depends on the availability and reliability of external web sources.
2. LLM-generated analysis may contain incorrect or unsupported information.
3. Claim verification does not guarantee complete factual accuracy.
4. Model and search APIs may impose usage quotas and rate limits.
5. Additional LLM calls can increase execution time and cost.
6. Estimated costs depend on available usage metadata and configured pricing.
7. Evaluation scores are assessment signals, not proof of correctness.

---

## 🗺️ Roadmap

The project can evolve into a more production-oriented research platform.

- [ ] 🚀 Add FastAPI backend for REST-based research access.
- [ ] 🐳 Add Docker-based packaging.
- [ ] ☁️ Deploy the application to a cloud platform.
- [ ] 🧪 Add automated tests for graph nodes and transitions.
- [ ] 📚 Develop a manually reviewed research benchmark.
- [ ] 🔍 Improve workflow tracing and observability.
- [ ] ⚡ Add live workflow progress updates.
- [ ] 💾 Introduce persistent research history.
- [ ] 📄 Add downloadable report generation.
- [ ] 🔐 Introduce authentication and API access control.

---

## 🤝 Contributing

Contributions, suggestions, and improvements are welcome!

1. Fork the repository.
2. Create a feature branch.
3. Implement your changes.
4. Test the implementation.
5. Submit a pull request with a clear description.

---

## 👨‍💻 Author

### Anurag

**AI Engineering | Machine Learning | Generative AI | Multi-Agent Systems**

- 💻 GitHub: [Your GitHub Profile](https://github.com/YOUR_USERNAME)

---

\<p align="center">
&#x20; \<strong>⭐ If you find this project interesting, consider giving it a star!\</strong>
\</p>

\<p align="center">
&#x20; Built with ❤️ using Python, LangGraph, Google Gemini, Tavily, and Streamlit.
\</p>
