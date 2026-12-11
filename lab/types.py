from dataclasses import dataclass


@dataclass(frozen=True)
class Principal:
    customer_id: str


@dataclass(frozen=True)
class Request:
    request_id: str
    customer_id: str
    file_id: str
    prompt: str


@dataclass(frozen=True)
class Result:
    result_id: str
    request_id: str
    customer_id: str
    model_version: str
    output: str
