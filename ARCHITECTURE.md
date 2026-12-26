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

## 7. Data Model

The prototype uses the following logical entities:

- **NDR Record:** NDR ID, order ID, customer details, delivery status and failure reason.
- **Conversation:** Customer messages, detected intent and confirmation status.
- **Recovery Action:** Action type, execution status and associated NDR ID.
- **Human Takeover:** NDR ID, takeover status and escalation information.

These records are currently handled through application-level data structures. Persistent database storage is not implemented.

## 8. Design Trade-offs

- **FastAPI:** Selected for lightweight API development and automatic Swagger documentation.
- **Rule-based intent handling:** Provides predictable recovery decisions for supported customer phrases; it has limitations with unfamiliar language and complex messages.
- **Dry-run execution:** Prevents unintended live delivery-management changes during testing.
- **In-memory state:** Simplifies prototype development but does not preserve conversation state after application restart.
- **Human escalation:** Provides a fallback for cases that automated recovery cannot safely handle.
