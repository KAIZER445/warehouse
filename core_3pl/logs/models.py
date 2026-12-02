import uuid

from django.db import models
from inventory.models import Inventory

from core_3pl.logs.core.domain.enums import EventSource, EventType


class Logs(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    source = models.CharField(max_length=20, choices=EventSource.choices, editable=False)
    event_type = models.CharField(max_length=20, choices=EventType.choices, editable=False)
    book = models.ForeignKey(Inventory, on_delete=models.PROTECT, related_name="logs")
    quantity = models.PositiveIntegerField(editable=False)
    created_at = models.DateTimeField(editable=False)
