from django.apps import AppConfig


class LeaseConfig(AppConfig):
    name = "lease"

    def ready(self):
        import lease.signals  # noqa: F401
