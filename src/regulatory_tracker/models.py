"""Domain models for regulatory documents and requirements."""

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Document:
    id: int
    title: str
    issuer: str
    document_type: str
    registration_number: str | None
    status: str
    created_at: str
    updated_at: str


@dataclass(frozen=True, slots=True)
class Revision:
    id: int
    document_id: int
    designation: str
    published_at: str | None
    effective_from: str | None
    source_url: str | None
    file_hash: str | None
    notes: str | None
    created_at: str


@dataclass(frozen=True, slots=True)
class Requirement:
    id: int
    revision_id: int
    code: str
    text: str
    topic: str
    status: str
    created_at: str