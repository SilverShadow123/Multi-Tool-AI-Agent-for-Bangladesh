# 🇧🇩 Multi-Tool AI Agent for Bangladesh

An AI agent that answers data-specific and general-knowledge questions about Bangladesh using **LangChain**, **Ollama (gemma4:e4b)**, **SQLite**, and **DuckDuckGo**.

---

## 🏗️ Architecture

```
User Query
    │
    ▼
Main Agent (gemma4:e4b via Ollama)
    │
    ├─► HospitalsDBTool     → hospitals.db (SQLite)
    ├─► InstitutionsDBTool  → institutions.db (SQLite)
    ├─► RestaurantsDBTool   → restaurants.db (SQLite)
    └─► WebSearchTool       → DuckDuckGo
```

The agent uses a **ReAct (Reasoning + Acting)** loop. Given a question, it:
1. Reasons about which tool to use
2. Calls the tool
3. Reads the observation
4. Repeats until it has enough information
5. Returns a final answer

---

## 📁 Project Structure

```
Multi-Tool AI Agent for Bangladesh/
├── README.md                 # Project documentation
├── agent.py                  # Main agent entry point
├── setup_databases.py        # CSV → SQLite conversion
├── requirements.txt
├── data/
│   ├── institutions.csv
│   ├── hospitals.csv
│   └── restaurants.csv
├── db/
│   ├── institutions.db
│   ├── hospitals.db
│   └── restaurants.db
└── tools/
    ├── __init__.py
    ├── llm_singleton.py      # Shared LLM instance
    ├── institutions_tool.py  # InstitutionsDBTool
    ├── hospitals_tool.py     # HospitalsDBTool
    ├── restaurants_tool.py   # RestaurantsDBTool
    └── web_search_tool.py    # WebSearchTool (DuckDuckGo)
```

---

## 🚀 Quick Start

### 1. Prerequisites

- Python 3.10+
- [Ollama](https://ollama.ai) installed and running
- `gemma4:e4b` model pulled

```bash
ollama pull gemma4:e4b
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Download real datasets from HuggingFace

```python
from datasets import load_dataset
import pandas as pd

datasets_map = {
    "Mahadih534/Institutional-Information-of-Bangladesh": "data/institutions.csv",
    "Mahadih534/all-bangladeshi-hospitals":               "data/hospitals.csv",
    "Mahadih534/Bangladeshi-Restaurant-Data":             "data/restaurants.csv",
}

for hf_name, csv_path in datasets_map.items():
    ds = load_dataset(hf_name, split="train")
    pd.DataFrame(ds).to_csv(csv_path, index=False)
    print(f"✅ Saved {csv_path}")
```

### 4. Build the SQLite databases

```bash
python3 setup_databases.py
```

### 5. Run the agent

```bash
# Demo mode (runs 5 example queries)
python3 agent.py

# Interactive mode
python3 agent.py "List top 10 hospitals in Dhaka with bed capacity"
python3 agent.py "What is the healthcare policy of Bangladesh?"
```

---

## 🔍 Example Queries & Tool Routing

| Query | Tool Used | Example Answer |
|---|---|---|
| "List top 10 hospitals in Dhaka with bed capacity." | HospitalsDBTool | Returns hospital names + bed counts |
| "Which universities in Bangladesh offer medical degrees?" | InstitutionsDBTool | Returns list of institutions |
| "Find restaurants in Chattogram serving biryani." | RestaurantsDBTool | Returns restaurant names + addresses |
| "What is the healthcare policy of Bangladesh?" | WebSearchTool | Returns web-based info |
| "How many government institutions are in Rajshahi?" | InstitutionsDBTool | Returns count |

---

## 🛠️ How Each Tool Works

### DB Tools (Institutions / Hospitals / Restaurants)

Each tool follows a **Text-to-SQL** pattern:
1. Receives a natural-language question
2. Sends it to `gemma4:e4b` with the table schema as context
3. Gets back a SQL SELECT query
4. Executes it against the local SQLite database
5. Returns results as human-readable text

### WebSearchTool

Uses the `duckduckgo-search` Python library (no API key required) to fetch the top 4 results for general-knowledge queries.

---

## ⚙️ Configuration

Change the Ollama model or base URL in `tools/*.py` and `agent.py`:

```python
llm = ChatOllama(
    model="gemma4:e4b",        # change model here
    base_url="http://localhost:11434",  # default Ollama URL
    temperature=0,
)
```

---

## 📦 Dependencies

| Package | Purpose |
|---|---|
| `langchain` | Agent framework |
| `langchain-ollama` | Ollama LLM integration |
| `langchain-community` | Community tools |
| `duckduckgo-search` | Free web search (no API key) |
| `datasets` | HuggingFace dataset loader |
| `pandas` | CSV processing |

---

## 🗺️ Roadmap / Improvements

- [ ] Add LangGraph for more robust stateful agents
- [ ] Add conversation memory with `ConversationBufferMemory`
- [ ] Add a Streamlit / Gradio web UI
- [ ] Add LangSmith tracing for observability
- [ ] Cache SQL queries for repeated questions
- [ ] Download real HuggingFace datasets automatically on first run
