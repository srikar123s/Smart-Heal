from typing import Literal
from pydantic import BaseModel, ConfigDict, Field, StringConstraints, model_validator
from typing import Annotated

Text = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=2000)]


class PredictionRequest(BaseModel):
    model_config = ConfigDict(extra='forbid')
    symptoms: Text


class DiseaseScore(BaseModel):
    disease: str
    score: float = Field(ge=0, le=1)
    confidence: str  # Retains the legacy percentage response property.


class PredictionResponse(BaseModel):
    top_3_diseases: list[DiseaseScore]
    limited_input: bool
    truncated: bool


class ChatMessage(BaseModel):
    model_config = ConfigDict(extra='forbid')
    role: Literal['user', 'assistant']
    content: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=6000)]


class ChatRequest(BaseModel):
    model_config = ConfigDict(extra='forbid')
    message: Text
    history: list[ChatMessage] = Field(default_factory=list, max_length=10)

    @model_validator(mode='after')
    def limit_context(self):
        if sum(len(item.content) for item in self.history) > 20000:
            raise ValueError('Conversation history is too long; clear the chat and try again.')
        return self


class ChatResponse(BaseModel):
    response: str
