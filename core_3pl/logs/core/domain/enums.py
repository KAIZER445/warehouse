from django.db import models


class EventSource(models.TextChoices):
    CORE = 'CORE'
    STORE = 'STORE'

class EventType(models.TextChoices):
    ADD = 'ADD'
    SUBTRACT = 'SUBTRACT'