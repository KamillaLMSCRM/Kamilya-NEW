"""The equipment check reports what actually reached the trial prefix.

Trial segments are objects, not rows, so readiness is derived from the store.
These tests keep that derivation honest without a database.
"""

from __future__ import annotations

import uuid

import pytest

from app.core.storage import StorageUnavailableError
from app.modules.media import service

TENANT = uuid.uuid4()
PREPARATION = uuid.uuid4()


class FakeStorage:
    def __init__(self, keys: set[str]) -> None:
        self.keys = keys

    def exists(self, key: str) -> bool:
        return key in self.keys


class BrokenStorage:
    def exists(self, key: str) -> bool:
        raise StorageUnavailableError("media store is down")


def _prep_key(role: str) -> str:
    return f"prep/{TENANT}/{PREPARATION}/{role}/000000"


def test_readiness_waits_for_both_cameras() -> None:
    result = service.preparation_readiness(
        FakeStorage({_prep_key("front")}),
        tenant_id=TENANT,
        preparation_id=PREPARATION,
    )

    assert result["ready"] is False
    assert {item["role"]: item["delivered"] for item in result["roles"]} == {
        "front": True,
        "side": False,
    }


def test_readiness_is_true_once_both_cameras_delivered() -> None:
    result = service.preparation_readiness(
        FakeStorage({_prep_key("front"), _prep_key("side")}),
        tenant_id=TENANT,
        preparation_id=PREPARATION,
    )

    assert result["ready"] is True


def test_single_camera_policy_needs_only_the_front_camera() -> None:
    result = service.preparation_readiness(
        FakeStorage({_prep_key("front")}),
        tenant_id=TENANT,
        preparation_id=PREPARATION,
        roles=("front",),
    )

    assert result["ready"] is True


def test_storage_failure_is_reported_as_an_unavailable_store() -> None:
    with pytest.raises(service.MediaError) as error:
        service.preparation_readiness(
            BrokenStorage(),
            tenant_id=TENANT,
            preparation_id=PREPARATION,
        )

    assert error.value.code == "proctoring_storage_unavailable"
    assert error.value.status_code == 503
