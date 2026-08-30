from typing import Dict

from .infra_client import InfraiClient


MESSAGES = {
    "paid": "Payment received",
    "packed": "Your order is packed",
    "shipped": "Your order is on the way",
    "delivered": "Your order has arrived",
}


def order_event(order_id: str, status: str) -> Dict[str, str]:
    if status not in MESSAGES:
        raise ValueError(f"unsupported order status: {status}")
    return {"order_id": order_id, "status": status, "message": MESSAGES[status]}


def send_order_update(client: InfraiClient, order_id: str, status: str, account_id: str, client_id: str) -> Dict[str, str]:
    channel = f"order-{order_id}"
    event = order_event(order_id, status)
    client.create_channel(channel)
    client.issue_token(client_id, channel)
    client.publish(channel, "order.updated", event, account_id)
    return event


def main() -> None:
    event = send_order_update(InfraiClient(), "demo-1001", "delivered", "shop-demo", "customer-42")
    print(f"Published: {event['message']} ({event['order_id']})")


if __name__ == "__main__":
    main()

