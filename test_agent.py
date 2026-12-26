from app.services.tms_client import TMSClient
from app.agents.ndr_agent import NDRAgent

tms = TMSClient()
agent = NDRAgent(tms)

try:
    # Fetch one existing sandbox NDR
    events = tms.get_ndr_events(status="open")

    if not events:
        print("No open NDR events found.")
    else:
        event = events[0]
        print("Test NDR ID:", event.get("ndr_id"))
        print("Test AWB:", event.get("awb"))

        # Only test the agent's response for now.
        # Do not trigger a TMS write yet.
        print("\nAgent response:")
        print(agent.process_message(
            event.get("ndr_id"),
            event.get("awb"),
            "I want delivery tomorrow"
        ))

finally:
    tms.close()
