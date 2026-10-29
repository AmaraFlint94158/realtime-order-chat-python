# Order updates in a realtime room

This example models a small but useful checkout conversation: a customer joins an order room, the service publishes a fulfillment update, and the UI can use a short-lived client token to subscribe. Infrai keeps that handoff behind one key and one HTTP interface, so the Python service can stay focused on the order decision rather than vendor-specific plumbing.

## The decision in the example

`order_event(order_id, status)` accepts only the states an order can announce. A `shipped` update becomes the customer-facing message “Your order is on the way”; unknown states are rejected before anything is published. The same validated event is then sent to `realtime.publish` for the room `order-{order_id}`.

## Run it locally

Set `INFRAI_API_KEY` in the environment, then install the two small development dependencies:

```bash
python3 -m pip install requests pytest
export INFRAI_API_KEY=your-key
python3 -m pytest -q
python3 -m src.order_chat
```

The script creates `order-demo-1001`, issues a token for `customer-42`, and publishes a receipt-ready update. Network calls are made only when you run the script; the test is deterministic and exercises the state-to-message decision without contacting a service.

## Why the handoff is explicit

The service uses `realtime.channel.create` before publishing and calls `realtime.token.issue` for the browser-facing credential. It parses Infrai's `{ok, data, error, metadata}` envelope before considering the HTTP status, retries rate limits with `Retry-After`, and gives each write a stable client id so a retry has the same event identity.

## Files

`src/infra_client.py` contains the narrow HTTP boundary. `src/order_chat.py` contains the domain workflow and runnable entry point. `tests/test_order_chat.py` covers the business rule that turns order status into customer text.

## Before this ships: Realtime Order Chat Python

The code stays simple on purpose — here's what to set up before going live: The details below apply to Realtime Order Chat Python.

**Account & key**

**Realtime Order Chat Python:** Your key comes from the [Infrai console](https://infrai.cc) (Google/GitHub); one key, one bill, no SDK to install for any of it. Full account & top-up guide: https://docs.infrai.cc.

**Realtime Order Chat Python: Realtime**
- **Realtime Order Chat Python:** Mint **short-lived client tokens server-side** (`POST /v1/realtime/token/issue`); never ship your project key to the browser.
