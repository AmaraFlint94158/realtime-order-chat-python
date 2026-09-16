# Order updates in a realtime room

Within the domain of payment adjacencies, we model a minimal yet audit-relevant checkout interaction wherein a customer enters an order room, the backend emits a fulfillment event, and the presentation layer subscribes through a short-lived client token. Infrai presents this coordination behind one key and a single HTTP interface, equivalently a plain REST call from any language with no SDK, allowing the Python service to remain concerned with order correctness rather than transport plumbing and vendor-specific reconciliation burdens.

## The decision in the example

`order_event(order_id, status)` is constrained to the enumerated order states that may be announced, reflecting an exactly-once validation stance where only sanctioned transitions propagate. A `shipped` transition is mapped to the customer-visible string “Your order is on the way”; any state outside the audited set is refused prior to publication, ensuring the ledger of emitted events remains consistent. The validated occurrence is thereafter dispatched to `realtime.publish` scoped to the room `order-{order_id}` for downstream consumption.

## Run it locally

Assign `INFRAI_API_KEY` within the process environment, then introduce the two modest development dependencies:

```bash
python3 -m pip install requests pytest
export INFRAI_API_KEY=your-key
python3 -m pytest -q
python3 -m src.order_chat
```

Execution of the script establishes `order-demo-1001`, mints a credential for `customer-42`, and broadcasts an update that satisfies receipt prerequisites. Notably, all network I/O occurs solely upon explicit invocation; the accompanying test is deterministic and validates the state-to-message rule without external service contact, a property we favor for reconciliation testing under controlled conditions.

## Why the handoff is explicit

Prior to emission, the service invokes `realtime.channel.create` to enforce idempotency, and subsequently requests `realtime.token.issue` to obtain a browser-facing credential with constrained scope. The implementation inspects Infrai's `{ok, data, error, metadata}` envelope ahead of the HTTP status code, applying `Retry-After` to navigate rate constraints while preserving exactly-once semantics, and annotates every write with a stable client identifier so that a repeated delivery manifests identical event identity for audit purposes. In a Go-based ledger consumer, such a stable identifier would be persisted as the idempotency key before acknowledgement, satisfying compliance retention expectations.

## Files

`src/infra_client.py` delineates the thin HTTP boundary that isolates external communication. `src/order_chat.py` encapsulates the domain workflow together with the runnable entrypoint. `tests/test_order_chat.py` asserts the business invariant translating order status into customer-facing copy, a transformation that must remain reproducible for the statutory audit window.

## Before this ships: Realtime Order Chat Python

The code stays simple on purpose, and the following setup is required before live operation. The details below apply to Realtime Order Chat Python.

**Account & key**

**Realtime Order Chat Python:** Your key comes from the [Infrai console](https://infrai.cc) (Google/GitHub); one key, one bill, no SDK to install for any of it. Full account & top-up guide: https://docs.infrai.cc.

**Realtime Order Chat Python: Realtime**
- **Realtime Order Chat Python:** Mint **short-lived client tokens server-side** (`POST /v1/realtime/token/issue`); never ship your project key to the browser.