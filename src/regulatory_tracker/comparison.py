"""Comparison of requirements between document revisions."""

from dataclasses import dataclass

from regulatory_tracker.repository import RegulatoryRepository


@dataclass(frozen=True, slots=True)
class RevisionChanges:
    added: tuple[str, ...]
    removed: tuple[str, ...]
    modified: tuple[str, ...]
    unchanged: tuple[str, ...]


def compare_revisions(
    repository: RegulatoryRepository,
    old_revision_id: int,
    new_revision_id: int,
) -> RevisionChanges:
    """Compare requirements by their codes and text."""
    old_rows = repository.list_requirements(old_revision_id)
    new_rows = repository.list_requirements(new_revision_id)

    old_items = {row["code"]: row["text"] for row in old_rows}
    new_items = {row["code"]: row["text"] for row in new_rows}

    old_codes = set(old_items)
    new_codes = set(new_items)

    return RevisionChanges(
        added=tuple(sorted(new_codes - old_codes)),
        removed=tuple(sorted(old_codes - new_codes)),
        modified=tuple(sorted(
            code for code in old_codes & new_codes
            if old_items[code] != new_items[code]
        )),
        unchanged=tuple(sorted(
            code for code in old_codes & new_codes
            if old_items[code] == new_items[code]
        )),
    )