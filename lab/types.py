from dataclasses import dataclass
from datetime import datetime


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


@dataclass(frozen=True)
class CustomerFile:
    file_id: str
    customer_id: str
    content: str


@dataclass(frozen=True)
class Permission:
    file_id: str
    customer_id: str
    training_allowed: bool | None
    expires_at: datetime | None
    authorization_ref: str | None


@dataclass(frozen=True)
class Eligibility:
    allowed: bool
    reason: str


@dataclass(frozen=True)
class ModelVersion:
    version: str
    source_file_ids: list[str]
    training_run_id: str
    approved: bool


@dataclass(frozen=True)
class Job:
    job_id: str
    request_id: str
    customer_id: str
    model_version: str
    worker_id: str | None
    status: str
