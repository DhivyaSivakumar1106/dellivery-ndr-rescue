import re
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
from app.services.ndr_executor import NDRExecutor
from app.utils.language import detect_language, get_greeting


class NDRAgent:

    def __init__(self, tms_client=None):
        self.tms = tms_client
        self.executor = NDRExecutor(tms_client, dry_run=True) if tms_client else None

    def process_message(self, ndr_id, awb, customer_message):

        message = customer_message.lower().strip()
        language = detect_language(customer_message)

        # 1. Abusive customer
        abusive_words = [
            "idiot", "useless", "pagal", "stupid",
            "waste my time", "go to hell",
            "bekaar", "dimaag mat khao",
            "बेकार", "परेशान मत करो", "पागल",
            "பயனற்றவர்கள்", "தொல்லை செய்யாதீர்கள்",
            "முட்டாள்"
        ]

        if any(word in message for word in abusive_words):
            return {
                "action": "close_politely",
                "reply": "We are sorry for the inconvenience. We will close this conversation."
            }

        # 2. Explicit opt out
        if message in [
            "stop", "unsubscribe", "opt out",
            "do not message", "don't message me",
            "stop bhejna band karo",
            "stop bhejna",
            "நிறுத்து"
        ]:
            return {
                "action": "opt_out",
                "reply": "You will not receive further delivery messages."
            }

        # 3. Customer never ordered / refuses
        rto_words = [
            "never ordered", "didn't order", "not ordered",
            "don't want", "do not want", "cancel it",
            "வேண்டாம்", "ஆர்டர் செய்யவில்லை",
            "ऑर्डर नहीं किया", "नहीं चाहिए",
            "maine order hi nahi kiya",
            "cancel karo",
            "nahi chahiye ab",
            "wapas le jao", 
            "अब नहीं चाहिए",
            "वापस ले जाइए",        ]

        if any(word in message for word in rto_words):
            return {
                "action": "rto",
                "reply": "We understand. We will return this shipment."
            }

        # 4. Prepaid
        prepaid_words = [
            "online payment", "pay online", "prepaid",
            "upi", "online pay", "cash nahi",
            "online bhar", "ऑनलाइन भुगतान",
            "ऑनलाइन पेमेंट", "यूपीआई", "பணம் ஆன்லைன்",
            "ஆன்லைனில் செலுத்தலாமா",
            "பணம் இல்லை",       ]

        if any(word in message for word in prepaid_words):
            return {
                "action": "prepaid",
                "reply": "We can help you switch to prepaid. Shall we proceed?"
            }

        # 5. Address correction
        address_words = [
            "address", "wrong address", "address galat",
            "ghar ka number", "house", "flat", "plot",
            "landmark", "pin",
            "pincode", "location changed", "new address",
            "पता", "गलत पता", "पिनकोड",
            "முகவரி", "தவறான முகவரி", "அஞ்சல் குறியீடு"
        ]

        if any(word in message for word in address_words):
            pincodes = re.findall(r"\b\d{5,6}\b", message)

            if not pincodes:
                return {
                    "action": "address_update",
                    "reply": "Please share your house number, landmark and six-digit pincode."
                }

            pincode = pincodes[-1]

            if len(pincode) != 6:
                return {
                    "action": "address_update",
                    "reply": "Please provide a valid six-digit pincode."
                }

            return {
                "action": "address_update",
                "pincode": pincode,
                "reply": "Please share your house number, street, landmark and city."
            }

        # 6. Reattempt
        date_offset = None

        if any(word in message for word in [
            "day after tomorrow", "parso",
            "परसों", "நாளை மறுநாள்"
        ]):
            date_offset = 2

        elif any(word in message for word in [
            "tomorrow", "kal", "naalai",
            "कल", "நாளை"
        ]):
            date_offset = 1

        if date_offset:
            if any(word in message for word in [
                "evening", "shaam", "शाम", "மாலை"
            ]):
                slot = "evening"

            elif any(word in message for word in [
                "afternoon", "dopahar", "दोपहर", "பிற்பகல்"
            ]):
                slot = "afternoon"

            else:
                slot = "morning"

            today = datetime.now(
                ZoneInfo("Asia/Kolkata")
            ).date()

            delivery_date = today + timedelta(days=date_offset)

            while delivery_date.weekday() == 6:
                delivery_date += timedelta(days=1)

            return {
                "action": "reattempt",
                "day_offset": date_offset,
                "date": str(delivery_date),
                "slot": slot,
                "reply": f"Would you like delivery on {delivery_date}, {slot}?"
            }

        # 7. No reply
        if not message:
            return {
                "action": "no_reply",
                "reply": "We could not reach you. Please let us know your preferred delivery time."
            }

        # 8. Redirect unrelated questions
        unrelated_words = [
            "match", "cricket", "movie", "weather",
            "score", "football", "song", "phone",
            "recommend a good phone", "accha phone",
            "आज मैच", "कौन जीता", "मैच",
            "फोन बताओ", "आज मैच कौन जीता",
            "மேட்ச்", "யார் ஜெயித்தார்",
            "இன்று மேட்ச்", "நல்ல போன்"
        ]

        if any(word in message for word in unrelated_words):
            return {
                "action": "redirect",
                "reply": "I can help only with your delivery. Would you like to reschedule it?"
            }

        # 9. Safe fallback
        return {
            "action": "no_promise",
            "reply": get_greeting(language)
        }




    def execute_confirmed_action(self, action, awb, details, confirmed=False):

        if not self.executor:
            return {
                "status": "error",
                "message": "TMS client is not connected."
            }

        return self.executor.execute(
            action=action,
            awb=awb,
            details=details,
            confirmed=confirmed
        )
