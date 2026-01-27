from dataclasses import dataclass, field
from threading import Lock


@dataclass
class Metrics:
    lock: Lock = field(default_factory=Lock)
    events_ingested: int = 0
    outbox_created: int = 0

    def inc_events(self, n: int = 1) -> None:
        with self.lock:
            self.events_ingested += n

    def inc_outbox(self, n: int = 1) -> None:
        with self.lock:
            self.outbox_created += n

    def render(self) -> str:
        # very small Prometheus-ish format
        with self.lock:
            return (
                "# TYPE auditflow_events_ingested counter\n"
                f"auditflow_events_ingested {self.events_ingested}\n"
                "# TYPE auditflow_outbox_created counter\n"
                f"auditflow_outbox_created {self.outbox_created}\n"
            )


metrics = Metrics()
