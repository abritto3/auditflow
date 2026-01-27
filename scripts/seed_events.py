import random
import uuid

from sqlalchemy.orm import Session

from app.db.session import SessionLocal
from app.db.models import AuditEvent


ACTIONS = ["login", "logout", "update_profile", "change_role", "reset_password"]
ENTITY_TYPES = ["user", "org", "project"]


def main():
    db: Session = SessionLocal()
    try:
        for _ in range(200):
            actor = f"user_{random.randint(1, 20)}"
            action = random.choice(ACTIONS)
            et = random.choice(ENTITY_TYPES)
            eid = f"{et}_{random.randint(1, 50)}"
            event = AuditEvent(
                idempotency_key=str(uuid.uuid4()),
                actor_id=actor,
                action=action,
                entity_type=et,
                entity_id=eid,
                payload={"demo": True, "n": random.randint(1, 1000)},
                source_ip="127.0.0.1",
                user_agent="seed-script",
            )
            db.add(event)
        db.commit()
        print("Seeded 200 events")
    finally:
        db.close()


if __name__ == "__main__":
    main()
