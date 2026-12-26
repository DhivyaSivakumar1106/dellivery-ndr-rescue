# Dellivery NDR Rescue – Discovery Document

## 1. Problem Statement

Dellivery experiences failed first-attempt deliveries, particularly for COD shipments. The existing NDR desk relies on manual calls and spreadsheets and reaches only around 35% of customers. Delayed communication increases Return-to-Origin (RTO) costs and affects brand relationships.

The proposed solution is an AI-powered, multilingual NDR rescue agent that contacts customers, understands delivery issues, collects resolutions and updates the TMS.

## 2. Users

- Customers: Need convenient delivery rescheduling and address correction.
- NDR Operations Team: Need to monitor conversations and take over when required.
- Operations Head: Needs rescue metrics, RTO reduction and cost visibility.
- TMS Team: Needs reliable, duplicate-free shipment updates.

## 3. Current Process

1. Courier attempts delivery.
2. Courier records an NDR event.
3. NDR desk receives shipment information.
4. Staff manually call customers.
5. Customer reach rate is approximately 35%.
6. Unresolved shipments may be returned to origin.

## 4. Proposed Solution

- Poll the TMS for NDR events.
- Contact customers through a chat interface.
- Support English, Hindi, Hinglish and Tamil.
- Identify delivery failure reasons.
- Collect corrected addresses and validate pincodes.
- Schedule eligible reattempts.
- Offer prepaid payment links for COD issues.
- Update TMS with confirmed outcomes.
- Provide an operations dashboard with human takeover.

## 5. Success Metrics

- Contact customers within 30 minutes of an NDR event.
- Reduce pilot-brand RTO rate from 31% to below 24%.
- Achieve reattempt success above 70%.
- Keep median resolution time below 2 hours.
- Track cost per rescued shipment, targeting below ₹10.

## 6. Scope

### In Scope
- NDR event polling and pagination.
- Multilingual customer conversations.
- Delivery rescheduling.
- Address correction and pincode validation.
- Prepaid payment-link requests.
- TMS write-back with idempotency.
- One reminder for customers who do not reply.
- STOP opt-out handling.
- Operations dashboard and human takeover.
- Evaluation using 300 sample conversations.

### Out of Scope
- Actual courier dispatch management.
- Refunds, discounts or free-delivery promises.
- Repeated reminders or unsolicited promotional messages.
- Replacing the existing TMS.

## 7. Risks and Mitigation

- TMS failures: Retry with exponential backoff.
- Duplicate rescheduling: Use Idempotency-Key.
- Rate limits: Respect the 30 requests/minute limit.
- Invalid pincodes: Validate serviceability before address updates.
- Customer privacy: Mask personal information in AI prompts and logs.
- Customer opt-out: Stop messaging immediately and call opt-out endpoint.
- No response: Send only one reminder, then hand over to operations.
- Incorrect AI decisions: Require customer confirmation before TMS updates.
- Abusive messages: Close conversations politely.

## 8. Business Rules

- Reattempts are allowed today through three days ahead.
- Sundays are not valid delivery days.
- Available slots: Morning, afternoon and evening.
- Customer refusal must be respected.
- Never promise refunds, discounts or free delivery.
