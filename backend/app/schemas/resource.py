"""Resource DTO (used by placeholder /resources route)."""

from pydantic import BaseModel, ConfigDict


class ResourceOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    resource_type: str
    name: str
    availability: str

    # TODO(module 2): add location, capacity, occupied_until when prep is built
