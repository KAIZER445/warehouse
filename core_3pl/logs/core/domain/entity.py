class Logs:
    def __init__(
        self,
        id=None,
        source=None,
        event_type=None,
        book=None,
        quantity=None,
        created_at=None,
    ):
        self.id = id
        self.source = source
        self.event_type = event_type
        self.book = book
        self.quantity = quantity
        self.created_at = created_at
