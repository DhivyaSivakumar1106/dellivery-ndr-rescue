# 🚚 Dellivery NDR Rescue AI

### AI-Powered Non-Delivery Report (NDR) Recovery System

Dellivery NDR Rescue AI is a prototype designed to help delivery operations recover failed deliveries through automated customer conversations, intent classification, and recovery workflows.

Instead of manually handling every failed delivery, the system identifies customer intent and guides them through suitable recovery actions.

## 🎯 Key Features

- AI-based customer intent classification.
- Delivery reattempt confirmation.
- Delivery address correction.
- Cash on Delivery (COD) to prepaid conversion workflow.
- Delivery redirection.
- Return to Origin (RTO) handling.
- STOP keyword and opt-out handling.
- No-reply handling.
- Human support handover.
- Operations dashboard.
- TMS client integration prototype with dry-run execution.

## 🏗️ System Architecture

```mermaid
flowchart TD
    A[Customer] --> B[FastAPI Backend]
    B --> C[NDR Agent]
    C --> D[Intent Classification]
    D --> E{Action Decision}

    E --> F[Delivery Reattempt]
    E --> G[Address Correction]
    E --> H[COD to Prepaid]
    E --> I[Delivery Redirect]
    E --> J[RTO Handling]
    E --> K[STOP / Opt-out]
    E --> L[No-reply Handling]
    E --> M[Close Politely]

    F --> N[Confirmation Workflow]
    G --> N
    H --> N
    I --> N
    J --> N

    N --> O[NDR Executor]
    O --> P[TMS Client]
    P --> Q[TMS API Integration - Dry Run]

    K --> R[Human Takeover]
    L --> R

    B --> S[Operations Dashboard]
    S --> T[NDR Records]
```

## ⚙️ Technology Stack

- Python
- FastAPI
- Uvicorn
- Pydantic
- HTTPX
- Requests
- HTML
- Git and GitHub

## 🔌 API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Home endpoint |
| GET | `/health` | Health check |
| POST | `/execute` | Execute an NDR action |
| GET | `/ndr` | Retrieve NDR records |
| POST | `/chat` | Customer conversation |
| GET | `/dashboard` | Operations dashboard |
| POST | `/takeover/{ndr_id}` | Human takeover |

## 🧪 Agent Evaluation

The agent was evaluated using 300 test conversations.

| Metric | Result |
|---|---:|
| Total conversations | 300 |
| Correct predictions | 300 |
| Classification accuracy | 100% |

**Note:** This result represents the agent evaluation dataset, not production performance.

## 🚀 Installation and Setup

### 1. Clone the repository

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd dellivery-ndr-rescue
```

### 2. Create a virtual environment

```bash
python3 -m venv venv
```

### 3. Activate the environment

```bash
source venv/bin/activate
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Run the application

```bash
uvicorn app.main:app --reload
```

### 6. Open API documentation

Visit:

`http://127.0.0.1:8000/docs`

Dashboard:

`http://127.0.0.1:8000/dashboard`

## 🔒 Current Implementation Notes

- TMS execution currently uses dry-run mode.
- Live TMS write-back is not enabled or verified.
- Some conversation states and takeover records are maintained in memory.
- This project is a prototype and requires further integration and testing before production deployment.

## 💡 Project Objective

To reduce manual NDR handling and improve delivery recovery by using automated intent recognition, customer confirmation workflows, and human support escalation.

---

**Built with Python and FastAPI.**

## Environment Configuration

Copy `.env.example` to `.env` and configure your TMS API key if available. Never commit secrets.

## Test Logins

No authentication or login system is currently implemented. The dashboard is accessible without credentials.

## Feature Status

| Feature | Status |
|---|---|
| NDR analysis | Implemented |
| Delivery reattempt | Prototype |
| Address correction | Prototype |
| COD to prepaid | Prototype |
| RTO handling | Prototype |
| Human escalation | Prototype |
| Dashboard | Implemented |
| Live TMS write-back | Not enabled |
| Real-time notifications | Not implemented |

## AI Usage Log

- ChatGPT assisted with debugging, development guidance, and documentation.
- AI assistance was used to review implementation approaches.
- The developer implemented and tested the application.
