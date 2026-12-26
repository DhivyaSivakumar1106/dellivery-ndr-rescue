from app.services.tms_client import TMSClient

tms = TMSClient()

try:
    result = tms.request(
        "GET",
        "/v1/ndr",
        params={"status": "open", "page": 1, "per_page": 2}
    )

    print("TMS CONNECTION SUCCESSFUL!")
    print("Response type:", type(result).__name__)

    if isinstance(result, dict):
        print("Response fields:", list(result.keys()))

finally:
    tms.close()
