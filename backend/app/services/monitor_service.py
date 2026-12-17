from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models import Execution, Workflow


def user_executions(db: Session, owner_id: int):
    return db.query(Execution).join(Workflow).filter(Workflow.owner_id == owner_id)


def get_stats(db: Session, owner_id: int) -> dict:
    total, successful, failed = (
        user_executions(db, owner_id)
        .with_entities(
            func.count(Execution.id),
            func.count().filter(Execution.status == "success"),
            func.count().filter(Execution.status == "failed"),
        )
        .one()
    )
    finished = successful + failed
    return {
        "total_executions": total,
        "failed_executions": failed,
        "success_rate": successful / finished if finished else 0,
    }
