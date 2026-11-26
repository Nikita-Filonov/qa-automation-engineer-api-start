from pydantic import BaseModel, ConfigDict, Field


class CreateOperationRequest(BaseModel):
    model_config = ConfigDict(allow_inf_nan=False)

    transaction_date: str = Field(alias="transactionDate")
    description: str
    category: str
    debit: float | None
    credit: float | None


class Operation(CreateOperationRequest):
    id: int
