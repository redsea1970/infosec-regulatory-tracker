"""Business logic and input validation."""

import hashlib
from pathlib import Path

from regulatory_tracker.repository import RegulatoryRepository


class ValidationError(ValueError):
    """Raised when registry input is invalid."""


class RegulatoryService:
    """Validated operations for the regulatory registry."""

    DOCUMENT_STATUSES = {"active", "archived", "draft"}

    def __init__(self, repository: RegulatoryRepository) -> None:
        self.repository = repository

    @staticmethod
    def _required(value: str, field: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValidationError(f"{field} must not be empty")
        return cleaned

    def register_document(
        self,
        title: str,
        issuer: str,
        document_type: str,
        registration_number: str | None = None,
    ) -> int:
        return self.repository.add_document(
            self._required(title, "title"),
            self._required(issuer, "issuer"),
            self._required(document_type, "document_type"),
            registration_number.strip() if registration_number else None,
        )

    def register_revision(
        self,
        document_id: int,
        designation: str,
        published_at: str | None = None,
        effective_from: str | None = None,
        source_url: str | None = None,
        notes: str | None = None,
    ) -> int:
        if self.repository.get_document(document_id) is None:
            raise ValidationError(f"Document {document_id} does not exist")
        return self.repository.add_revision(
            document_id=document_id,
            designation=self._required(designation, "designation"),
            published_at=published_at,
            effective_from=effective_from,
            source_url=source_url,
            notes=notes,
        )

    def register_requirement(
        self,
        revision_id: int,
        code: str,
        text: str,
        topic: str = "general",
    ) -> int:
        self._required(code, "code")
        self._required(text, "text")
        return self.repository.add_requirement(
            revision_id,
            code.strip(),
            text.strip(),
            self._required(topic, "topic"),
        )

    def change_document_status(self, document_id: int, status: str) -> None:
        if status not in self.DOCUMENT_STATUSES:
            raise ValidationError(f"Unsupported document status: {status}")
        if not self.repository.update_document_status(document_id, status):
            raise ValidationError(f"Document {document_id} does not exist")

    @staticmethod
    def calculate_file_hash(file_path: Path) -> str:
        """Calculate SHA-256 without loading the entire file into memory."""
        digest = hashlib.sha256()
        with file_path.open("rb") as file:
            for chunk in iter(lambda: file.read(1024 * 1024), b""):
                digest.update(chunk)
        return digest.hexdigest()