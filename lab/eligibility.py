from datetime import datetime

from .types import CustomerFile, Eligibility, Permission


def evaluate_training(file: CustomerFile, permission: Permission | None, now: datetime) -> Eligibility:
    if now.utcoffset() is None:
        raise ValueError("The evaluation time needs a timezone")
    if permission is None:
        return Eligibility(False, "missing_permission")
    expiry = permission.expires_at
    if expiry is not None and expiry.utcoffset() is None:
        raise ValueError("The expiry time needs a timezone")
    if permission.customer_id != file.customer_id:
        return Eligibility(False, "customer_mismatch")
    if permission.file_id != file.file_id:
        return Eligibility(False, "file_mismatch")
    if permission.training_allowed is False:
        return Eligibility(False, "restricted")
    if permission.training_allowed is not True:
        return Eligibility(False, "unknown_permission")
    if not isinstance(permission.authorization_ref, str) or not permission.authorization_ref.strip():
        return Eligibility(False, "missing_authorization")
    if expiry is None:
        return Eligibility(False, "missing_expiry")
    if expiry <= now:
        return Eligibility(False, "expired")
    return Eligibility(True, "approved")
