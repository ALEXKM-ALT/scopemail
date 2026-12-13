from django.apps import AppConfig


class TelemetryConfig(AppConfig):
    name: str = 'backend.apps.core.telemetry'
    label: str = 'scopemail_telemetry'
    verbose_name: str = 'scopemail Telemetry'

    def ready(self) -> None:
        import backend.apps.core.telemetry.signals  # noqa: F401 — register exception/task hooks
