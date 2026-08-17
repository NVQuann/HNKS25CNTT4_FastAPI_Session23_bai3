from fastapi import APIRouter, Depends, HTTPException, status

from data.resources import resources
from dependencies.auth import get_current_user
from dependencies.permissions import get_current_admin
from models.schemas import ResourceCreate, ResourceResponse

router = APIRouter(prefix="/resources",tags=["Resources"],)

@router.get("",response_model=list[ResourceResponse],)
def get_resources(current_user: dict = Depends(get_current_user),):
    if current_user["role"] == "admin":
        return resources
    published_resources = [resource for resource in resources if resource["is_published"] is True]
    return published_resources
@router.get("/{resource_id}",response_model=ResourceResponse,)
def get_resource(resource_id: int,current_user: dict = Depends(get_current_user),):
    resource = next(
        (
            item
            for item in resources
            if item["id"] == resource_id
        ),
        None,
    )

    if resource is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Tài nguyên không tồn tại",
        )

    if (
        current_user["role"] == "user"
        and resource["is_published"] is False
    ):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Tài nguyên không tồn tại",
        )

    return resource


@router.post("",response_model=ResourceResponse,status_code=status.HTTP_201_CREATED,)
def create_resource(resource_data: ResourceCreate,current_user: dict = Depends(get_current_admin),):
    new_id = 1

    if resources:
        new_id = max(
            resource["id"]
            for resource in resources
        ) + 1

    new_resource = {
        "id": new_id,
        "title": resource_data.title,
        "description": resource_data.description,
        "url": resource_data.url,
        "is_published": False,
        "created_by": current_user["username"],
    }

    resources.append(new_resource)

    return new_resource


@router.patch("/{resource_id}/publish",response_model=ResourceResponse,)
def publish_resource(resource_id: int,current_user: dict = Depends(get_current_admin),):
    resource = next(
        (
            item
            for item in resources
            if item["id"] == resource_id
        ),
        None,
    )

    if resource is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Tài nguyên không tồn tại",
        )

    resource["is_published"] = True

    return resource


@router.delete("/{resource_id}",)
def delete_resource(resource_id: int,current_user: dict = Depends(get_current_admin),):
    resource = next(
        (
            item
            for item in resources
            if item["id"] == resource_id
        ),
        None,
    )

    if resource is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Tài nguyên không tồn tại",
        )

    resources.remove(resource)

    return {
        "message": "Xóa tài nguyên thành công",
        "resource_id": resource_id,
    }