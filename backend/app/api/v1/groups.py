"""Device group API endpoints."""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.core import get_db
from app.models import DeviceGroup, Device
from app.schemas import (
    DeviceGroupCreate, DeviceGroupUpdate, DeviceGroupResponse, DeviceGroupListResponse
)

router = APIRouter(prefix="/groups", tags=["groups"])


@router.post("", response_model=DeviceGroupResponse, status_code=201)
async def create_group(
    group_data: DeviceGroupCreate,
    db: AsyncSession = Depends(get_db)
) -> DeviceGroup:
    """Create a new device group."""
    # Check if group with same name exists
    stmt = select(DeviceGroup).where(DeviceGroup.name == group_data.name)
    result = await db.execute(stmt)
    if result.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="Group with this name already exists")
    
    group = DeviceGroup(**group_data.model_dump())
    db.add(group)
    await db.commit()
    await db.refresh(group)
    
    # Add device count
    response = DeviceGroupResponse.model_validate(group)
    response.device_count = 0
    return response


@router.get("", response_model=DeviceGroupListResponse)
async def list_groups(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    db: AsyncSession = Depends(get_db)
) -> dict:
    """List device groups."""
    # Get total count
    count_stmt = select(func.count(DeviceGroup.id))
    total_result = await db.execute(count_stmt)
    total = total_result.scalar()
    
    # Get groups
    query = select(DeviceGroup).order_by(DeviceGroup.name).offset(skip).limit(limit)
    result = await db.execute(query)
    groups = result.scalars().all()
    
    # Get device count for each group
    items = []
    for group in groups:
        count_stmt = select(func.count(Device.id)).where(Device.group_id == group.id)
        count_result = await db.execute(count_stmt)
        device_count = count_result.scalar()
        
        item = DeviceGroupResponse.model_validate(group)
        item.device_count = device_count
        items.append(item)
    
    return {"total": total, "items": items}


@router.get("/{group_id}", response_model=DeviceGroupResponse)
async def get_group(
    group_id: int,
    db: AsyncSession = Depends(get_db)
) -> DeviceGroup:
    """Get group by ID."""
    stmt = select(DeviceGroup).where(DeviceGroup.id == group_id)
    result = await db.execute(stmt)
    group = result.scalar_one_or_none()
    
    if not group:
        raise HTTPException(status_code=404, detail="Group not found")
    
    # Get device count
    count_stmt = select(func.count(Device.id)).where(Device.group_id == group.id)
    count_result = await db.execute(count_stmt)
    device_count = count_result.scalar()
    
    response = DeviceGroupResponse.model_validate(group)
    response.device_count = device_count
    return response


@router.put("/{group_id}", response_model=DeviceGroupResponse)
async def update_group(
    group_id: int,
    group_data: DeviceGroupUpdate,
    db: AsyncSession = Depends(get_db)
) -> DeviceGroup:
    """Update a device group."""
    stmt = select(DeviceGroup).where(DeviceGroup.id == group_id)
    result = await db.execute(stmt)
    group = result.scalar_one_or_none()
    
    if not group:
        raise HTTPException(status_code=404, detail="Group not found")
    
    # Check name uniqueness if name is being changed
    if group_data.name and group_data.name != group.name:
        stmt = select(DeviceGroup).where(DeviceGroup.name == group_data.name)
        result = await db.execute(stmt)
        if result.scalar_one_or_none():
            raise HTTPException(status_code=400, detail="Group with this name already exists")
    
    # Update fields
    update_data = group_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(group, field, value)
    
    await db.commit()
    await db.refresh(group)
    
    # Get device count
    count_stmt = select(func.count(Device.id)).where(Device.group_id == group.id)
    count_result = await db.execute(count_stmt)
    device_count = count_result.scalar()
    
    response = DeviceGroupResponse.model_validate(group)
    response.device_count = device_count
    return response


@router.delete("/{group_id}", status_code=204)
async def delete_group(
    group_id: int,
    db: AsyncSession = Depends(get_db)
) -> None:
    """Delete a device group."""
    stmt = select(DeviceGroup).where(DeviceGroup.id == group_id)
    result = await db.execute(stmt)
    group = result.scalar_one_or_none()
    
    if not group:
        raise HTTPException(status_code=404, detail="Group not found")
    
    # Check if group has devices
    count_stmt = select(func.count(Device.id)).where(Device.group_id == group_id)
    count_result = await db.execute(count_stmt)
    device_count = count_result.scalar()
    
    if device_count > 0:
        raise HTTPException(
            status_code=400, 
            detail=f"Cannot delete group with {device_count} devices. Remove devices first."
        )
    
    await db.delete(group)
    await db.commit()