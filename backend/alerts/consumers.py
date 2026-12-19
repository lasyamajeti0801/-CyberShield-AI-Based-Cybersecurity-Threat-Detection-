"""Django Channels WebSocket consumer and broadcast helper for real-time security alerts."""
import json
from asgiref.sync import async_to_sync
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.layers import get_channel_layer

ALERT_GROUP_NAME = "cybershield_alerts"


class AlertConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        await self.channel_layer.group_add(ALERT_GROUP_NAME, self.channel_name)
        await self.accept()
        await self.send(
            text_data=json.dumps({"type": "connection_established", "channel": ALERT_GROUP_NAME})
        )

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(ALERT_GROUP_NAME, self.channel_name)

    async def alert_message(self, event):
        await self.send(text_data=json.dumps(event["payload"]))


def broadcast_alert(alert_data: dict) -> None:
    """Broadcast a newly created or updated alert to connected WebSocket clients."""
    channel_layer = get_channel_layer()
    if channel_layer is None:
        return
    try:
        async_to_sync(channel_layer.group_send)(
            ALERT_GROUP_NAME,
            {"type": "alert_message", "payload": {"type": "security_alert", "alert": alert_data}},
        )
    except Exception:
        # Never block API responses if no WebSocket broker is active
        pass
