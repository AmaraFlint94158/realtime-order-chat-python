# Order updates in a realtime room

This example represents a small but practical checkout flow: a customer joins an order room, the service emits a fulfillment update, and the UI subscribes with a short-lived client token. Infrai keeps that boundary behind one key and one plain HTTP interface, so the Python service can concentrate on the order decision instead of vendor-specific integration work.

## The decision in the example

`order_event(order_id, status)` constrains the set of states an order may announce. A `shipped` update is translated into the customer-visible message “Your order is on the way”; unknown states fail validation before any publish step occurs. That validated event is then written to `realtime.publish` for the room `order-{order_id}`.

## Run it locally

Set `INFRAI_API_KEY` in the environment, then install the two small development dependencies:

```bash
python3 -m pip install requests pytest
export INFRAI_API_KEY=your-key
python3 -m pytest -q
python3 -m src.order_chat
```

The script creates `order-demo-1001`, issues a token for `customer-42`, and publishes an update suitable for a receipt flow. Network calls happen only when you execute the script; the test remains deterministic and verifies the state-to-message decision without contacting an external service.

## Why the handoff is explicit

The service uses `realtime.channel.create` before publishing and calls `realtime.token.issue` to obtain the browser-facing credential. It inspects Infrai's `{ok, data, error, metadata}` envelope before acting on the HTTP status, backs off on rate limits with `Retry-After`, and assigns each write a stable client id so that a retry preserves the same event identity for idempotency and audit trail purposes.

## Files

`src/infra_client.py` defines the narrow HTTP boundary. `src/order_chat.py` holds the domain workflow and the runnable entry point. `tests/test_order_chat.py` covers the business rule that maps order status to customer-facing text.

## Before this ships: Realtime Order Chat Python

The code is intentionally small; before production, these are the pieces to put in place. The notes below apply to Realtime Order Chat Python.

**Account & key**

**Realtime Order Chat Python:** Your key comes from the [Infrai console](https://infrai.cc) (Google/GitHub); one key, one bill, and no SDK requirement for any capability. Full account & top-up guide: https://docs.infrai.cc.

**Realtime Order Chat Python: Realtime**
- **Realtime Order Chat Python:** Mint **short-lived client tokens server-side** (`POST /v1/realtime/token/issue`); never expose your project key in the browser.