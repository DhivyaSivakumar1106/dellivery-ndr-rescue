import os
import time
import uuid
import httpx

from dotenv import load_dotenv

load_dotenv()

BASE_URL = "https://d2fx6o52qv8n2b.cloudfront.net"
API_KEY = os.getenv("TMS_API_KEY")

class TMSClient:
    def __init__(self):
        headers = {
            "Content-Type": "application/json"
        }

        if API_KEY:
            headers["Authorization"] = f"Bearer {API_KEY}"

        self.client = httpx.Client(
            base_url=BASE_URL,
            headers=headers,
            timeout=20
        )

    def request(self, method, path, params=None, json=None, idempotency_key=None):
        if not API_KEY:
            raise RuntimeError("TMS_API_KEY is required for live TMS requests")
        headers = {}

        if method.upper() == "POST":
            headers["Idempotency-Key"] = idempotency_key or str(uuid.uuid4())

        for attempt in range(5):
            response = self.client.request(
                method,
                path,
                params=params,
                json=json,
                headers=headers
            )

            if response.status_code == 429:
                wait = int(response.headers.get("Retry-After", "2"))
                time.sleep(wait)
                continue

            if response.status_code >= 500:
                time.sleep(2 ** attempt)
                continue

            response.raise_for_status()
            return response.json() if response.content else {}

        raise RuntimeError(f"TMS request failed: {method} {path}")

    def get_ndr_events(self, status="open"):
        page = 1
        events = []

        while page is not None:
            result = self.request(
                "GET",
                "/v1/ndr",
                params={"status": status, "page": page, "per_page": 50}
            )

            events.extend(result.get("data", []))
            page = result.get("next_page")

        return events

    def get_shipment(self, awb):
        return self.request("GET", f"/v1/shipments/{awb}")

    def validate_pincode(self, pincode):
        return self.request("GET", f"/v1/pincodes/{pincode}")

    def schedule_reattempt(self, awb, date, slot, note, idempotency_key):
        return self.request(
            "POST",
            f"/v1/shipments/{awb}/reattempt",
            json={"date": date, "slot": slot, "note": note},
            idempotency_key=idempotency_key
        )

    def update_address(self, awb, line1, landmark, city, pincode, idempotency_key):
        return self.request(
            "POST",
            f"/v1/shipments/{awb}/address",
            json={
                "line1": line1,
                "landmark": landmark,
                "city": city,
                "pincode": pincode
            },
            idempotency_key=idempotency_key
        )

    def switch_to_prepaid(self, awb, idempotency_key):
        return self.request(
            "POST",
            f"/v1/shipments/{awb}/payment-mode",
            json={"mode": "prepaid"},
            idempotency_key=idempotency_key
        )

    def confirm_rto(self, awb, reason, idempotency_key):
        return self.request(
            "POST",
            f"/v1/shipments/{awb}/rto",
            json={"reason": reason},
            idempotency_key=idempotency_key
        )

    def opt_out(self, awb, idempotency_key):
        return self.request(
            "POST",
            f"/v1/shipments/{awb}/opt-out",
            json={},
            idempotency_key=idempotency_key
        )

    def close(self):
        self.client.close()
