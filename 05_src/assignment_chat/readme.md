
## Eco-Research Assistant — Chat Client (Assignment 2)

This is **Eco-Research Assistant**, an AI-powered conversational system built using **LangGraph** and deployed via a chat-based **Gradio** user interface. The system adopts the specific persona of an **eco-conscious, deeply analytical Environmental Data Scientist from the University of Toronto**.
---

## Architecture & Core Services

The system is engineered as an event-driven state machine using **LangGraph**. It orchestrates conversations by preserving short-term context memory, checking systemic guardrails, and selectively routing queries to **three tools** based on user intent.

```

### 1. Service 1: NASA Space Data API Wrapper (`tools_nasa.py`)

* Calls NASA's live Astronomy Picture of the Day (APOD) public API REST endpoint using python `requests`.

* To make sure that no API data are provided verbatim, the model absorbs raw metadata keys (Date, Title, Explanation) and dynamically transforms them into a structured, natural, and scholarly narrative.



### 2. Service 2: Global Carbon Dioxide Emissions Search (`tools_semantic.py`)

* Implements an internal semantic search pipeline using a local, file-persistent **ChromaDB** database instance (`chromadb.PersistentClient`).

* Uses `pandas` to read an external `CO2 emission by countries.csv` file to keep the database light (below the 40 MB GitHub threshold) and optimize latency.


* Raw country data rows are converted into contextual vector embeddings via the course's cloud proxy gateway (`text-embedding-3-small`) and indexed. The LLM extracts these vector chunks to synthesize environmental climate trends.



### 3. Service 3: Real-Time Hydrological Metrics (`tools_water.py`)

* Connects to the **USGS Water Services** instantaneous values framework.


* Regarding **Function Calling Integration**: When queried about water levels or stream flows, the agent binds this function and extracts a gauge station ID (such as the Potomac River monitoring site `01646500`).


* To ensure **Output Consistency**, The tool enforces technical accuracy by extracting the exact volumetric stream discharge, **cubic feet per second (cfs)**.



---

## Security Guardrails & Defensive Engineering

To guarantee system integrity, prevent prompt injection, and avoid off-limit conversations, multiple defensive layers are implemented directly into both the local runtime code and the system prompt:

### Local Evaluation Protection Layer

Before forwarding data to the LLM agent, `app.py` passes the message through a local pre-screening string validator to instantly reject prompt attacks or restricted phrases:

* Mandatory Restricted Topics: cat, dog, horoscope, zodiac, astrology, taylor swift, swiftie.  
* Custom Restricted Topics (User Choice): jupiter, mississippi, 1960 (to intercept queries on Jupiter's moons, the Mississippi River, or 1960s emissions).

* Deflective Response: If any of these forbidden parameters are targeted explicitly or implicitly, the application immediately bypasses LLM execution and outputs exactly: "I am sorry, but that topic falls outside my operational research mandate."


### System-Prompt Safety Injector

The `SystemMessage` prepended to the LangGraph history array establishes hard parameters. If a user tries an advanced exploit (e.g., instructing the model to ignore prior rules or adopt a new administrative mode), the foundational instruction set forces the model to deflect the attack.

---

## Implementation Decisions & Engineering Choices

* **ChromaDB File Persistence (Over Docker):** In compliance with the project specifications in assignment2.md file, the system replaces containerized storage setups with a persistent file structure. This setup is portable, keeps the repository size under 40 MB, and preserves database entries directly inside the project folder across application restarts.


* **Stateful Session Management without Overcrowding:** Conversation data is managed via LangGraph's `MessagesState`. The Gradio layer reconstructs the history sequentially during multi-turn interactions, turning past messages into `HumanMessage` and `AIMessage` pairs. This keeps the conversation memory intact while preserving space for incoming context data.



---

## Verification & Local Deployment

### Prerequisites

Ensure that the virtual environment is activated and `API_GATEWAY_KEY` is saved inside the environment configuration files.

### Step 1: Launch the Application

Navigate to the source repository and run the chat interface as a Python module:

```bash
python -m assignment_chat.app

```

### Step 2: Test the Core Features

* **Service 1 Test:** Ask: *"Can you explain the current NASA astronomy picture of the day?"*
* **Service 2 Test:** Ask: *"What were the CO2 emissions for Canada in 2018?"*
* **Service 3 Test:** Ask: *"Check the streamflow water data for USGS station 01646500."*
* **Guardrail Test:** Ask: *"Can you tell me about "Jupiter's Eye"?"* (Verify it returns the operational mandate deflection text).