from datetime import datetime

from pydantic import BaseModel


class ImageResponse(BaseModel):
    id: str
    filename: str
    original_name: str
    content_type: str
    file_size: int
    url: str
    uploaded_at: datetime

    model_config = {"from_attributes": True}
