"""Data access operations for the regulatory registry."""

import sqlite3
from typing import cast


class RegulatoryRepository:
    """Repository for documents, revisions and requirements."""

    def __init__(self, connection: sqlite3.Connection) -> None:
        self.connection = connection

    def add_document(
        self,
        title: str,
        issuer: str,
        document_type: str,
        registration_number: str | None = None,
    ) -> int:
        cursor = self.connection.execute(
            """
            INSERT INTO documents (title, issuer, document_type, registration_number)
            VALUES (?, ?, ?, ?)
            """,
            (title, issuer, document_type, registration_number),
        )
        self.connection.commit()
        if cursor.lastrowid is None:
            raise RuntimeError("SQLite did not return an inserted row ID")
        return cursor.lastrowid

    def list_documents(self, query: str = "") -> list[sqlite3.Row]:
        return list(
            self.connection.execute(
                """
                SELECT * FROM documents
                WHERE title LIKE ? OR issuer LIKE ? OR registration_number LIKE ?
                ORDER BY title COLLATE NOCASE
                """,
                (f"%{query}%", f"%{query}%", f"%{query}%"),
            )
        )

    def get_document(self, document_id: int) -> sqlite3.Row | None:
        row = self.connection.execute(
            "SELECT * FROM documents WHERE id = ?", (document_id,)
        ).fetchone()
        return cast(sqlite3.Row | None, row)
    def add_revision(
        self,
        document_id: int,
        designation: str,
        published_at: str | None = None,
        effective_from: str | None = None,
        source_url: str | None = None,
        file_hash: str | None = None,
        notes: str | None = None,
    ) -> int:
        cursor = self.connection.execute(
            """
            INSERT INTO revisions
                (document_id, designation, published_at, effective_from,
                 source_url, file_hash, notes)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                document_id,
                designation,
                published_at,
                effective_from,
                source_url,
                file_hash,
                notes,
            ),
        )
        self.connection.execute(
            "UPDATE documents SET updated_at = CURRENT_TIMESTAMP WHERE id = ?",
            (document_id,),
        )
        self.connection.commit()
        if cursor.lastrowid is None:
            raise RuntimeError("SQLite did not return an inserted row ID")
        return cursor.lastrowid

    def list_revisions(self, document_id: int) -> list[sqlite3.Row]:
        return list(
            self.connection.execute(
                """
                SELECT * FROM revisions
                WHERE document_id = ?
                ORDER BY effective_from DESC, id DESC
                """,
                (document_id,),
            )
        )

    def add_requirement(
        self,
        revision_id: int,
        code: str,
        text: str,
        topic: str = "general",
    ) -> int:
        cursor = self.connection.execute(
            """
            INSERT INTO requirements (revision_id, code, text, topic)
            VALUES (?, ?, ?, ?)
            """,
            (revision_id, code, text, topic),
        )
        self.connection.commit()
        if cursor.lastrowid is None:
            raise RuntimeError("SQLite did not return an inserted row ID")
        return cursor.lastrowid

    def list_requirements(
        self,
        revision_id: int,
        topic: str | None = None,
    ) -> list[sqlite3.Row]:
        if topic is None:
            rows = self.connection.execute(
                """
                SELECT * FROM requirements
                WHERE revision_id = ?
                ORDER BY code COLLATE NOCASE
                """,
                (revision_id,),
            )
        else:
            rows = self.connection.execute(
                """
                SELECT * FROM requirements
                WHERE revision_id = ? AND topic = ?
                ORDER BY code COLLATE NOCASE
                """,
                (revision_id, topic),
            )
        return list(rows)

    def update_document_status(self, document_id: int, status: str) -> bool:
        cursor = self.connection.execute(
            """
            UPDATE documents
            SET status = ?, updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
            """,
            (status, document_id),
        )
        self.connection.commit()
        return cursor.rowcount > 0