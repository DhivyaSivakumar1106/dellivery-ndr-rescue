import re

from fastapi import FastAPI
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

from app.services.tms_client import TMSClient
from app.services.ndr_executor import NDRExecutor
from app.agents.ndr_agent import NDRAgent


app = FastAPI(
    title="Dellivery NDR Rescue AI",
    description="AI-powered failed delivery recovery system",
    version="1.0.0"
)


class ExecuteRequest(BaseModel):
    action: str
    awb: str
    details: dict = Field(default_factory=dict)
    confirmed: bool = False


class ChatRequest(BaseModel):
    ndr_id: str
    awb: str
    message: str


pending_actions = {}
human_takeovers = {}
opted_out_customers = set()
no_reply_counts = {}


YES_WORDS = [
    "yes", "yes please", "confirm",
    "ஆம்", "சரி", "हाँ", "हां", "haan"
]

NO_WORDS = [
    "no", "no thanks", "cancel",
    "வேண்டாம்", "नहीं", "nahi"
]


@app.get("/")
def home():
    return {
        "message": "Welcome to Dellivery NDR Rescue AI",
        "status": "running"
    }


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.post("/execute")
def execute_action(request: ExecuteRequest):
    tms = TMSClient()

    try:
        executor = NDRExecutor(tms, dry_run=True)

        return executor.execute(
            request.action,
            request.awb,
            request.details,
            request.confirmed
        )
    finally:
        tms.close()


@app.get("/ndr")
def get_ndr_records():
    tms = TMSClient()

    try:
        records = tms.get_ndr_events(status="open")

        return {
            "total": len(records),
            "ndr_records": records
        }
    finally:
        tms.close()


@app.post("/chat")
def chat(request: ChatRequest):
    tms = TMSClient()

    try:
        agent = NDRAgent(tms)

        key = request.ndr_id
        message = request.message.lower().strip()

        # Respect customer opt-out
        if key in opted_out_customers:
            return {
                "status": "opted_out",
                "reply": ""
            }

        # 1. Human takeover safety
        if key in human_takeovers:
            return {
                "reply": (
                    "Your conversation has been transferred to our "
                    "human support team. They will assist you shortly."
                ),
                "status": "assigned_to_human"
            }

        # 2. Handle existing pending actions
        if key in pending_actions:
            pending = pending_actions[key]

            # Collect pincode
            if pending.get("stage") == "collect_pincode":
                match = re.search(r"\b\d{6}\b", request.message)

                if not match:
                    return {
                        "reply": "Please provide your 6-digit pincode."
                    }

                pending_actions[key] = {
                    "stage": "collect_address",
                    "pincode": match.group()
                }

                return {
                    "reply": (
                        "Please share house number and street, "
                        "landmark, city."
                    )
                }

            # Collect complete address
            if pending.get("stage") == "collect_address":
                parts = [
                    part.strip()
                    for part in request.message.split(",")
                ]

                if len(parts) < 3 or any(not part for part in parts[:3]):
                    return {
                        "reply": (
                            "Please send your address in this format: "
                            "House number and street, landmark, city."
                        )
                    }

                pending_actions[key] = {
                    "action": "address_update",
                    "details": {
                        "line1": parts[0],
                        "landmark": parts[1],
                        "city": ",".join(parts[2:]),
                        "pincode": pending["pincode"]
                    }
                }

                return {
                    "reply": (
                        "Please confirm your updated address. "
                        "Reply YES or NO."
                    )
                }

            # Confirm action
            if message in YES_WORDS:
                pending = pending_actions.pop(key)

                result = agent.execute_confirmed_action(
                    pending["action"],
                    request.awb,
                    pending["details"],
                    confirmed=True
                )

                return {
                    "reply": "Your request has been processed.",
                    "execution": result
                }

            # Cancel action
            if message in NO_WORDS:
                pending_actions.pop(key)

                return {
                    "reply": "Okay, your request has been cancelled.",
                    "status": "cancelled"
                }

            return {
                "reply": "Please reply YES to confirm or NO to cancel."
            }

        # 3. Process new customer message
        result = agent.process_message(
            request.ndr_id,
            request.awb,
            request.message
        )

        action = result.get("action")

        # 4. Reattempt confirmation
        if action == "reattempt":
            pending_actions[key] = {
                "action": "reattempt",
                "details": {
                    "date": result["date"],
                    "slot": result["slot"]
                }
            }

            return {
                "reply": result.get(
                    "reply",
                    "Please confirm your reattempt request. Reply YES or NO."
                )
            }

        # 5. Address collection
        elif action == "address_update":
            pincode = result.get("pincode")

            if not pincode:
                pending_actions[key] = {
                    "stage": "collect_pincode"
                }

                return {
                    "reply": "Please provide your 6-digit pincode."
                }

            pending_actions[key] = {
                "stage": "collect_address",
                "pincode": pincode
            }

            return {
                "reply": (
                    "Please share house number and street, "
                    "landmark, city."
                )
            }

        # 6. Prepaid conversion
        elif action == "prepaid":
            pending_actions[key] = {
                "action": "prepaid",
                "details": {}
            }

            return {
                "reply": (
                    "Would you like to switch your COD order "
                    "to prepaid? Reply YES or NO."
                )
            }

        # 7. RTO confirmation
        elif action == "rto":
            pending_actions[key] = {
                "action": "rto",
                "details": {}
            }

            return {
                "reply": (
                    "Please confirm that you want to cancel "
                    "this delivery. Reply YES or NO."
                )
            }

        # 8. Opt-out
        elif action == "opt_out":
            result = agent.execute_confirmed_action(
                "opt_out",
                request.awb,
                {},
                confirmed=True
            )

            opted_out_customers.add(key)
            pending_actions.pop(key, None)

            return {
                "reply": (
                    "Your opt-out request has been received. "
                    "We will stop further messages."
                ),
                "execution": result
            }

        # 9. No-reply reminder and human handover
        elif action == "no_reply":
            count = no_reply_counts.get(key, 0) + 1
            no_reply_counts[key] = count

            if count >= 2:
                human_takeovers[key] = {
                    "status": "assigned_to_human"
                }
                pending_actions.pop(key, None)

                return {
                    "status": "assigned_to_human",
                    "reply": "We are transferring your case to human support."
                }

            return {
                "status": "reminder_sent",
                "reply": "This is a reminder. Please let us know your preferred delivery time."
            }

        # 9. Other agent responses
        return result

    finally:
        tms.close()


@app.get("/dashboard")
def dashboard():
    return FileResponse("app/templates/dashboard.html")


@app.post("/takeover/{ndr_id}")
def takeover_ndr(ndr_id: str):
    human_takeovers[ndr_id] = {
        "status": "assigned_to_human"
    }

    pending_actions.pop(ndr_id, None)

    return {
        "ndr_id": ndr_id,
        "status": "assigned_to_human",
        "message": "Conversation assigned to human support."
    }
