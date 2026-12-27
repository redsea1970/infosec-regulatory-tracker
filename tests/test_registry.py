# mypy: disable-error-code=no-untyped-def
"""Tests for regulatory registry operations."""

import hashlib
import sqlite3

import pytest

from regulatory_tracker.database import connect, initialize_database
from regulatory_tracker.repository import RegulatoryRepository
from regulatory_tracker.service import RegulatoryService, ValidationError


@pytest.fixture
def service(tmp_path):
    database = tmp_path / "registry.db"
    initialize_database(database)
    connection = connect(database)
    yield RegulatoryService(RegulatoryRepository(connection))
    connection.close()


def test_register_document(service):
    document_id = service.register_document(
        "Приказ № 1", "Регулятор", "Приказ", "123"
    )
    document = service.repository.get_document(document_id)

    assert document is not None
    assert document["title"] == "Приказ № 1"
    assert document["registration_number"] == "123"
    assert document["status"] == "active"


def test_register_multiple_revisions(service):
    document_id = service.register_document("Документ", "Орган", "Приказ")
    first = service.register_revision(document_id, "Редакция 1")
    second = service.register_revision(document_id, "Редакция 2")

    revisions = service.repository.list_revisions(document_id)

    assert len(revisions) == 2
    assert {row["id"] for row in revisions} == {first, second}


def test_register_requirement(service):
    document_id = service.register_document("Документ", "Орган", "Приказ")
    revision_id = service.register_revision(document_id, "Редакция 1")

    requirement_id = service.register_requirement(
        revision_id, "1.1", "Контроль доступа", "access"
    )
    requirements = service.repository.list_requirements(revision_id, "access")

    assert len(requirements) == 1
    assert requirements[0]["id"] == requirement_id
    assert requirements[0]["text"] == "Контроль доступа"


def test_filter_requirements_by_topic(service):
    document_id = service.register_document("Документ", "Орган", "Приказ")
    revision_id = service.register_revision(document_id, "Редакция 1")
    service.register_requirement(revision_id, "1", "Доступ", "access")
    service.register_requirement(revision_id, "2", "Журналирование", "audit")

    assert len(service.repository.list_requirements(revision_id, "access")) == 1
    assert len(service.repository.list_requirements(revision_id)) == 2


def test_reject_empty_document_title(service):
    with pytest.raises(ValidationError, match="title"):
        service.register_document(" ", "Орган", "Приказ")


def test_reject_revision_for_missing_document(service):
    with pytest.raises(ValidationError, match="does not exist"):
        service.register_revision(999, "Редакция 1")


def test_reject_empty_requirement(service):
    document_id = service.register_document("Документ", "Орган", "Приказ")
    revision_id = service.register_revision(document_id, "Редакция 1")

    with pytest.raises(ValidationError, match="text"):
        service.register_requirement(revision_id, "1", "  ")


def test_change_document_status(service):
    document_id = service.register_document("Документ", "Орган", "Приказ")

    service.change_document_status(document_id, "archived")

    assert service.repository.get_document(document_id)["status"] == "archived"


def test_reject_invalid_document_status(service):
    document_id = service.register_document("Документ", "Орган", "Приказ")

    with pytest.raises(ValidationError, match="Unsupported"):
        service.change_document_status(document_id, "invalid")


def test_reject_status_change_for_missing_document(service):
    with pytest.raises(ValidationError, match="does not exist"):
        service.change_document_status(999, "archived")


def test_search_documents(service):
    service.register_document("Приказ о защите", "Регулятор", "Приказ")
    service.register_document("Политика доступа", "Организация", "Политика")

    results = service.repository.list_documents("защите")

    assert len(results) == 1
    assert results[0]["title"] == "Приказ о защите"


def test_calculate_file_hash(tmp_path):
    file_path = tmp_path / "document.txt"
    file_path.write_text("regulatory document", encoding="utf-8")

    actual = RegulatoryService.calculate_file_hash(file_path)
    expected = hashlib.sha256(b"regulatory document").hexdigest()

    assert actual == expected


def test_duplicate_revision_is_rejected(service):
    document_id = service.register_document("Документ", "Орган", "Приказ")
    service.register_revision(document_id, "Редакция 1")

    with pytest.raises(sqlite3.IntegrityError):
        service.register_revision(document_id, "Редакция 1")
def test_compare_revisions_detects_all_change_types(service):
    from regulatory_tracker.comparison import compare_revisions

    document_id = service.register_document("Документ", "Орган", "Приказ")
    old_revision = service.register_revision(document_id, "Редакция 1")
    new_revision = service.register_revision(document_id, "Редакция 2")

    service.register_requirement(old_revision, "1", "Старый текст")
    service.register_requirement(old_revision, "2", "Удаляемое требование")
    service.register_requirement(old_revision, "3", "Без изменений")

    service.register_requirement(new_revision, "1", "Новый текст")
    service.register_requirement(new_revision, "3", "Без изменений")
    service.register_requirement(new_revision, "4", "Новое требование")

    changes = compare_revisions(
        service.repository, old_revision, new_revision
    )

    assert changes.added == ("4",)
    assert changes.removed == ("2",)
    assert changes.modified == ("1",)
    assert changes.unchanged == ("3",)
def test_export_registry_to_json_and_markdown(service, tmp_path):
    import json

    from regulatory_tracker.export import export_json, export_markdown

    document_id = service.register_document(
        "Приказ о защите", "Регулятор", "Приказ"
    )
    revision_id = service.register_revision(document_id, "Редакция 1")
    service.register_requirement(
        revision_id, "1.1", "Контроль доступа", "access"
    )

    json_path = tmp_path / "reports" / "registry.json"
    markdown_path = tmp_path / "reports" / "registry.md"

    export_json(service.repository, json_path)
    export_markdown(service.repository, markdown_path)

    data = json.loads(json_path.read_text(encoding="utf-8"))
    markdown = markdown_path.read_text(encoding="utf-8")

    assert data[0]["title"] == "Приказ о защите"
    assert data[0]["revisions"][0]["requirements"][0]["code"] == "1.1"
    assert "Контроль доступа" in markdown
    assert json_path.exists()
    assert markdown_path.exists()