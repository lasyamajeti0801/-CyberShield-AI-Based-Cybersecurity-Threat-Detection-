"""ASGI WebSocket tests for AlertConsumer."""
from asgiref.sync import async_to_sync
from channels.testing import WebsocketCommunicator
from cybershield.asgi import application


def test_alert_websocket_connects_and_receives_greeting():
    async def _run():
        communicator = WebsocketCommunicator(application, "/ws/alerts/")
        connected, _ = await communicator.connect()
        assert connected is True
        msg = await communicator.receive_json_from()
        assert msg["type"] == "connection_established"
        assert msg["channel"] == "cybershield_alerts"
        await communicator.disconnect()

    async_to_sync(_run)()
