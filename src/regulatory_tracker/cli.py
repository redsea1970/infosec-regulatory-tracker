"""Command-line interface."""

import argparse
import json
from pathlib import Path

from regulatory_tracker.database import connect, initialize_database
from regulatory_tracker.export import export_json, export_markdown
from regulatory_tracker.repository import RegulatoryRepository
from regulatory_tracker.service import RegulatoryService

DEFAULT_DATABASE = Path("data/regulatory_tracker.db")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="regulatory-tracker",
        description="Offline information security regulatory registry",
    )
    parser.add_argument("--db", type=Path, default=DEFAULT_DATABASE)
    commands = parser.add_subparsers(dest="command", required=True)

    commands.add_parser("init", help="Initialize the registry database")

    add = commands.add_parser("add-document", help="Register a document")
    add.add_argument("--title", required=True)
    add.add_argument("--issuer", required=True)
    add.add_argument("--type", dest="document_type", required=True)
    add.add_argument("--number")

    listing = commands.add_parser("list", help="List registered documents")
    listing.add_argument("--search", default="")

    show = commands.add_parser("show", help="Show document and revision history")
    show.add_argument("document_id", type=int)

    revision = commands.add_parser("add-revision", help="Register a document revision")
    revision.add_argument("document_id", type=int)
    revision.add_argument("--designation", required=True)
    revision.add_argument("--published")
    revision.add_argument("--effective")
    revision.add_argument("--source")
    revision.add_argument("--notes")

    requirement = commands.add_parser(
        "add-requirement", help="Add a requirement to a revision"
    )
    requirement.add_argument("revision_id", type=int)
    requirement.add_argument("--code", required=True)
    requirement.add_argument("--text", required=True)
    requirement.add_argument("--topic", default="general")

    status = commands.add_parser("set-status", help="Change document status")
    status.add_argument("document_id", type=int)
    status.add_argument("status", choices=["active", "archived", "draft"])

    export = commands.add_parser("export", help="Export registry data")
    export.add_argument("--format", choices=["json", "markdown"], required=True)
    export.add_argument("--output", type=Path, required=True)

    file_hash = commands.add_parser("hash", help="Calculate a file SHA-256 hash")
    file_hash.add_argument("file", type=Path)

    return parser


def main() -> None:
    args = build_parser().parse_args()

    if args.command == "init":
        initialize_database(args.db)
        print(f"Registry initialized: {args.db}")
        return

    if args.command == "hash":
        print(RegulatoryService.calculate_file_hash(args.file))
        return

    with connect(args.db) as connection:
        repository = RegulatoryRepository(connection)
        service = RegulatoryService(repository)

        if args.command == "export":
            exporter = export_json if args.format == "json" else export_markdown
            exporter(repository, args.output)
            print(f"Registry exported: {args.output}")
            return

        if args.command == "add-document":
            document_id = service.register_document(
                args.title, args.issuer, args.document_type, args.number
            )
            print(f"Document registered: ID {document_id}")

        elif args.command == "list":
            documents = repository.list_documents(args.search)
            if not documents:
                print("No documents found.")
            for document in documents:
                print(
                    f"[{document['id']}] {document['title']} | "
                    f"{document['issuer']} | {document['status']}"
                )

        elif args.command == "show":
            selected_document = repository.get_document(args.document_id)
            if selected_document is None:
                raise SystemExit(f"Document {args.document_id} not found")
            print(json.dumps(dict(selected_document), ensure_ascii=False, indent=2))
            revisions = repository.list_revisions(args.document_id)
            for revision in revisions:
                print(
                    f"\nRevision [{revision['id']}]: {revision['designation']} "
                    f"| effective: {revision['effective_from'] or 'not specified'}"
                )
                for item in repository.list_requirements(revision["id"]):
                    print(f"  {item['code']} [{item['topic']}]: {item['text']}")

        elif args.command == "add-revision":
            revision_id = service.register_revision(
                args.document_id,
                args.designation,
                args.published,
                args.effective,
                args.source,
                args.notes,
            )
            print(f"Revision registered: ID {revision_id}")

        elif args.command == "add-requirement":
            requirement_id = service.register_requirement(
                args.revision_id, args.code, args.text, args.topic
            )
            print(f"Requirement registered: ID {requirement_id}")

        elif args.command == "set-status":
            service.change_document_status(args.document_id, args.status)
            print(f"Document status updated: {args.status}")


if __name__ == "__main__":
    main()