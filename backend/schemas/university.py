from pydantic import BaseModel, ConfigDict


class UniversityResponse(BaseModel):
    model_config = ConfigDict(
        from_attributes=True
    )

    id: int
    name: str
    code: str
    lms_type: str
    is_active: bool
