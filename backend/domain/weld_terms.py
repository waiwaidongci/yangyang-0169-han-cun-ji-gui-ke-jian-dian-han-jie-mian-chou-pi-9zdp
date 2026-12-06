from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, StringConstraints

Code = Annotated[str, StringConstraints(pattern=r"^[A-Z0-9-]{3,38}$")]
Proof = Annotated[str, StringConstraints(strip_whitespace=True,min_length=3,max_length=100)]
Distance = Annotated[float, Field(gt=0,le=1000,allow_inf_nan=False)]
Units = Annotated[int, Field(ge=1,le=500)]


class ZoneDimensions(BaseModel):
    model_config = ConfigDict(extra="forbid")
    stack_mm: Distance
    flank_mm: Distance
    overlap_mm: Distance
