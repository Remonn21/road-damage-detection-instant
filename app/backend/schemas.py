from pydantic import BaseModel


class Detection(BaseModel):
    label: str
    confidence: float
    box: tuple[float, float, float, float]


class PredictResponse(BaseModel):
    width: int
    height: int
    inference_ms: float
    detections: list[Detection]


class HealthResponse(BaseModel):
    status: str
    model: str
    classes: list[str]
    default_confidence: float
    min_confidence: float
    scores: dict[str, float]
