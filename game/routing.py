from django.urls import re_path

from . import consumers

websocket_urlpatterns = [
    re_path(
        r"^ws/duel/(?P<room>[A-Za-z0-9_-]{1,30})/$",
        consumers.DuelConsumer.as_asgi(),
    )
]
