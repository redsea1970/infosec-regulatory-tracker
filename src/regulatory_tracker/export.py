"""Export registry data to JSON and Markdown."""

import json
from pathlib import Path
from typing import Any

from regulatory_tracker.repository import RegulatoryRepository


def collect_registry(repository: RegulatoryRepository) -> list[dict[str, Any]]:
    """Collect all registry data in a serializable structure."""
    result = []

    for document in repository.list_documents():
        item = dict(document)
        item["revisions"] = []

        for revision in repository.list_revisions(document["id"]):
            revision_item = dict(revision)
            revision_item["requirements"] = [
                dict(requirement)
                for requirement in repository.list_requirements(revision["id"])
            ]
            item["revisions"].append(revision_item)

        result.append(item)

    return result


def export_json(repository: RegulatoryRepository, output: Path) -> None:
    """Export the complete registry as UTF-8 JSON."""
    data = collect_registry(repository)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(
        json.dumps(data, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


def export_markdown(repository: RegulatoryRepository, output: Path) -> None:
    """Export the registry as a readable Markdown report."""
    documents = collect_registry(repository)
    lines = [
        "# Реестр нормативных документов по информационной безопасности",
        "",
        "> Отчёт сформирован из локальной базы данных. "
        "Актуальность нормативных редакций требует отдельной проверки.",
        "",
    ]

    if not documents:
        lines.append("Документы отсутствуют.")
    else:
        for document in documents:
            lines.extend([
                f"## {document['title']}",
                "",
                f"- **Издатель:** {document['issuer']}",
                f"- **Тип:** {document['document_type']}",
                f"- **Регистрационный номер:** "
                f"{document['registration_number'] or 'не указан'}",
                f"- **Статус:** {document['status']}",
                "",
            ])

            for revision in document["revisions"]:
                lines.extend([
                    f"### {revision['designation']}",
                    "",
                    f"- Дата опубликования: {revision['published_at'] or 'не указана'}",
                    f"- Дата вступления в силу: "
                    f"{revision['effective_from'] or 'не указана'}",
                    "",
                ])

                for requirement in revision["requirements"]:
                    lines.append(
                        f"- **{requirement['code']}** "
                        f"({requirement['topic']}): {requirement['text']}"
                    )

                if not revision["requirements"]:
                    lines.append("Требования не зарегистрированы.")

                lines.append("")

    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text("\n".join(lines), encoding="utf-8")