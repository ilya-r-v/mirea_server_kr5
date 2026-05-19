from fastapi import APIRouter, Depends, HTTPException
from typing import Optional
from app.schemas import TaskCreate, TaskOut, TaskStatusUpdate, UserOut
from app.dependencies import get_current_user, get_storage
from app.storage import TaskStorage

router = APIRouter(prefix="/tasks", tags=["tasks"])


@router.post("", response_model=TaskOut, status_code=201)
def create_task(
    task_in: TaskCreate,
    current_user: UserOut = Depends(get_current_user),
    storage: TaskStorage = Depends(get_storage),
):
    task = TaskOut(
        id=0,
        title=task_in.title,
        description=task_in.description,
        status=task_in.status,
        priority=task_in.priority,
        owner_id=current_user.id,
    )
    return storage.add(task)


@router.get("", response_model=list[TaskOut])
def list_tasks(
    status: Optional[str] = None,
    min_priority: Optional[int] = None,
    current_user: UserOut = Depends(get_current_user),
    storage: TaskStorage = Depends(get_storage),
):
    return storage.get_by_owner(current_user.id, status=status, min_priority=min_priority)


@router.get("/{task_id}", response_model=TaskOut)
def get_task(
    task_id: int,
    current_user: UserOut = Depends(get_current_user),
    storage: TaskStorage = Depends(get_storage),
):
    task = storage.get_by_id(task_id)
    if not task or task.owner_id != current_user.id:
        raise HTTPException(status_code=404, detail="Task not found")
    return task


@router.patch("/{task_id}/status", response_model=TaskOut)
def update_task_status(
    task_id: int,
    body: TaskStatusUpdate,
    current_user: UserOut = Depends(get_current_user),
    storage: TaskStorage = Depends(get_storage),
):
    task = storage.get_by_id(task_id)
    if not task or task.owner_id != current_user.id:
        raise HTTPException(status_code=404, detail="Task not found")
    updated = storage.update_status(task_id, body.status)
    return updated


@router.delete("/{task_id}", status_code=204)
def delete_task(
    task_id: int,
    current_user: UserOut = Depends(get_current_user),
    storage: TaskStorage = Depends(get_storage),
):
    task = storage.get_by_id(task_id)
    if not task or task.owner_id != current_user.id:
        raise HTTPException(status_code=404, detail="Task not found")
    storage.delete(task_id)