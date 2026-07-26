import uuid
from datetime import datetime, timezone

from app.schemas.approval import ApprovalDecisionRequest
from app.schemas.log import LogRead


def test_log_read_maps_log_metadata_attribute_to_metadata_field() -> None:
    class _FakeLogRow:
        id = uuid.uuid4()
        level = "info"
        message = "Run started."
        log_metadata = {"agent_type": "research"}
        created_at = datetime.now(timezone.utc)

    log = LogRead.model_validate(_FakeLogRow(), from_attributes=True)
    assert log.metadata == {"agent_type": "research"}


def test_approval_decision_request_accepts_valid_values() -> None:
    assert ApprovalDecisionRequest(decision="approved").decision.value == "approved"
    assert ApprovalDecisionRequest(decision="rejected").decision.value == "rejected"
