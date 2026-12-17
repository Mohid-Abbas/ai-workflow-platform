from datetime import UTC, datetime
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.api.auth import CurrentUser
from app.core.database import Database
from app.models import Execution, Workflow
from app.services.sync_service import destination_for, dispatch

router = APIRouter()


class WorkflowBase(BaseModel):
    name: str
    config: dict


class WorkflowCreate(WorkflowBase):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")
    name: str = Field(min_length=1, max_length=200)

    @field_validator("config")
    @classmethod
    def validate_config(cls, config: dict) -> dict:
        if "target" in config and not isinstance(config["target"], str):
            raise ValueError("target must be a destination name")
        if "payload" in config and not isinstance(config["payload"], dict):
            raise ValueError("payload must be an object")
        return config


class WorkflowRead(WorkflowBase):
    model_config = ConfigDict(from_attributes=True)
    id: int
    owner_id: int


def owned_workflow(
    workflow_id: int, db: Database, current_user: CurrentUser
) -> Workflow:
    workflow = (
        db.query(Workflow).filter_by(id=workflow_id, owner_id=current_user.id).first()
    )
    if workflow is None:
        raise HTTPException(404, "Workflow not found")
    return workflow


OwnedWorkflow = Annotated[Workflow, Depends(owned_workflow)]


@router.post("/", response_model=WorkflowRead)
def create_workflow(workflow: WorkflowCreate, db: Database, current_user: CurrentUser):
    record = Workflow(**workflow.model_dump(), owner_id=current_user.id)
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


@router.get("/", response_model=list[WorkflowRead])
def read_workflows(
    db: Database,
    current_user: CurrentUser,
    skip: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1, le=100)] = 100,
):
    return (
        db.query(Workflow)
        .filter_by(owner_id=current_user.id)
        .order_by(Workflow.id)
        .offset(skip)
        .limit(limit)
        .all()
    )


@router.get("/{workflow_id}", response_model=WorkflowRead)
def read_workflow(workflow: OwnedWorkflow):
    return workflow


@router.put("/{workflow_id}", response_model=WorkflowRead)
def update_workflow(workflow: OwnedWorkflow, data: WorkflowCreate, db: Database):
    workflow.name = data.name
    workflow.config = data.config
    db.commit()
    db.refresh(workflow)
    return workflow


@router.delete("/{workflow_id}", status_code=204)
def delete_workflow(workflow: OwnedWorkflow, db: Database):
    db.delete(workflow)
    db.commit()


@router.post("/{workflow_id}/execute")
def execute_workflow(workflow: OwnedWorkflow, db: Database):
    target = workflow.config.get("target")
    payload = workflow.config.get("payload", {})
    if not isinstance(target, str) or not isinstance(payload, dict):
        raise HTTPException(
            422, "Execution requires config.target and an optional object payload"
        )
    url = destination_for(workflow.owner.email, target)

    execution = Execution(workflow_id=workflow.id, status="running")
    db.add(execution)
    db.flush()
    execution_id = execution.id
    db.commit()

    code = dispatch(url, payload)
    delivered = code is not None and 200 <= code < 300
    execution.status = "success" if delivered else "failed"
    execution.completed_at = datetime.now(UTC)
    execution.logs = {"http_status": code}
    db.commit()
    if not delivered:
        raise HTTPException(
            502, {"message": "n8n delivery failed", "execution_id": execution_id}
        )
    return {"message": "n8n accepted the request", "execution_id": execution_id}
