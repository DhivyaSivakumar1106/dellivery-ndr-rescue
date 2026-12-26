import uuid


class NDRExecutor:

    def __init__(self, tms_client, dry_run=True):
        self.tms = tms_client
        self.dry_run = dry_run

    def execute(self, action, awb, details, confirmed=False):

        if not confirmed:
            return {
                "status": "pending_confirmation",
                "message": "Customer confirmation required."
            }

        idempotency_key = f"ndr-{awb}-{action}"

        if self.dry_run:
            return {
                "status": "dry_run",
                "action": action,
                "awb": awb,
                "message": "TMS write skipped. Dry-run mode enabled."
            }

        if action == "reattempt":
            result = self.tms.schedule_reattempt(
                awb,
                details["date"],
                details["slot"],
                "Customer confirmed reattempt",
                idempotency_key
            )

        elif action == "address_update":

            pincode = details["pincode"]
            validation = self.tms.validate_pincode(pincode)

            if not validation.get("valid") or not validation.get("serviceable"):
                return {
                    "status": "rejected",
                    "message": "Invalid or non-serviceable pincode."
                }

            result = self.tms.update_address(
                awb,
                details["line1"],
                details["landmark"],
                details["city"],
                pincode,
                idempotency_key
            )

        elif action == "prepaid":
            result = self.tms.switch_to_prepaid(
                awb, idempotency_key
            )

        elif action == "rto":
            result = self.tms.confirm_rto(
                awb,
                "Customer requested cancellation",
                idempotency_key
            )

        elif action == "opt_out":
            result = self.tms.opt_out(
                awb, idempotency_key
            )

        else:
            return {
                "status": "unsupported",
                "message": "Unsupported action."
            }

        return {
            "status": "success",
            "action": action,
            "result": result
        }
