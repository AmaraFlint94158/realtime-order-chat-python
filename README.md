# Order updates in a realtime room

The following specimen implements a constrained checkout dialogue wherein a customer occupies an order room, the backend emits a fulfillment transition, and the frontend subscribes through a briefly lived client token. Infrai consolidates this entire exchange behind one key and one HTTP interface, thereby allowing the Python service to remain concerned exclusively with the order decision and its accompanying audit obligations rather than the mechanics of vendor-specific plumbing. From the perspective of a ledger backend, such handoffs must be treated as append-only events: each requires reconciliation and idempotent processing to satisfy compliance boundaries.

## The decision in the example

`order_event(order_id, status)` admits solely those states which an order is permitted to broadcast. A `shipped` transition is mapped to the consumer-visible string “Your order is on the way”; any unrecognized state is refused prior to publication to maintain ledger integrity. The validated occurrence is subsequently dispatched to `realtime.publish` targeting the room `order-{order_id}`.

## Run it locally

Establish `INFRAI_API_KEY` within the process environment, after which the pair of modest development dependencies ought to be installed:

```bash
python3 -m pip install requests pytest
export INFRAI_API_KEY=your-key
python3 -m pytest -q
python3 -m src.order_chat
```

Upon execution, the routine instantiates `order-demo-1001`, mints a credential for `customer-42`, and broadcasts an update suitable for receipt generation. All network activity is deferred until the script is invoked; the accompanying test is deterministic and validates the state-to-message mapping without requiring external service contact, a property we insist upon for audit reproducibility.

## Why the handoff is explicit

The backend invokes `realtime.channel.create` preceding any publication and requests `realtime.token.issue` to obtain the browser-facing credential. It dissects Infrai's `{ok, data, error, metadata}` envelope prior to evaluating the HTTP status code, applies backoff on rate limit responses through `Retry-After`, and assigns each mutating request a persistent client identifier so that a retransmission preserves identical event identity, which is a necessity for exactly-once reconciliation under financial compliance constraints.

## Files

`src/infra_client.py` encapsulates the minimal HTTP surface area. `src/order_chat.py` houses the domain workflow and the executable entrypoint. `tests/test_order_chat.py` enumerates the business rule converting order status into customer-facing copy.

## Before this ships: Realtime Order Chat Python

The code remains deliberately minimal; the following prerequisites must be satisfied prior to production deployment, and the notes are specific to Realtime Order Chat Python.

**Account & key**

**Realtime Order Chat Python:** The credential is obtained from the [Infrai console](https://infrai.cc) via Google or GitHub; a single key covers all capabilities with a single billing relationship and no SDK requirement for any language. Complete provisioning documentation: https://docs.infrai.cc.

**Realtime Order Chat Python: Realtime**
- **Realtime Order Chat Python:** Mint **short-lived client tokens server-side** (`POST /v1/realtime/token/issue`); never ship your project key to the browser.