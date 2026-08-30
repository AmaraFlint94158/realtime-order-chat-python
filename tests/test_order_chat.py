import pytest

from src.order_chat import order_event


def test_shipped_status_has_customer_message():
    assert order_event("1001", "shipped") == {
        "order_id": "1001",
        "status": "shipped",
        "message": "Your order is on the way",
    }


def test_unknown_status_is_rejected_before_publish():
    with pytest.raises(ValueError):
        order_event("1001", "lost")

