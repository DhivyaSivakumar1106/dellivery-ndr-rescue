# Dellivery NDR Rescue AI – System Architecture

## 1. Overview

Dellivery NDR Rescue AI is a delivery recovery prototype designed to handle Non-Delivery Reports (NDRs) through automated customer interactions and recovery workflows.

## 2. Architecture

```text
          Customer
              |
              v
      FastAPI Application
              |
              v
       NDR Agent
              |
       Intent Detection
              |
     +--------+---------+
     |        |         |
     v        v         v
 Reattempt  Address   COD to
 Scheduling Correction Prepaid
     |        |         |
     +--------+---------+
              |
              v
      Customer Confirmation
              |
              v
       NDR Executor
              |
       Dry-run TMS Client
              |
              v
       Operations Dashboard
              |
       Human Support Escalation
```

## 3. Main Components

- **FastAPI:** Provides API endpoints and application routing.
- **NDR Agent:** Identifies customer intent and selects recovery actions.
- **TMS Client:** Handles the prototype integration layer for delivery management.
- **NDR Executor:** Processes confirmed actions in dry-run mode.
- **Operations Dashboard:** Displays NDR records and operational information.
- **Human Takeover:** Transfers selected conversations to human support.

## 4. Recovery Workflows

- Delivery reattempt scheduling.
- Address correction.
- COD to prepaid conversion.
- RTO handling.
- STOP opt-out.
- No-reply escalation.
- Human support takeover.

## 5. Safety and Limitations

- Customer confirmation is required before applicable recovery actions.
- STOP requests are respected within the running application.
- Conversation states are currently maintained in memory.
- TMS execution is currently in dry-run mode.
- Live TMS write-back and persistent storage are not enabled.

## 6. Technology Stack

- Python
- FastAPI
- Uvicorn
- HTML/CSS/JavaScript
- REST APIs
