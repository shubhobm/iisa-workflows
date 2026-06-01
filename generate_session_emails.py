#!/usr/bin/env python3
"""Generate IISA session acknowledgement email drafts from a CSV sheet.

Creates one text file per data row, named with the spreadsheet row number
(for example: 2.txt, 3.txt, ...).
"""

from __future__ import annotations

import argparse
import csv
from pathlib import Path


ORGANIZER_EMAIL_COL = "Email Address"
ORGANIZER_LAST_COL = "Session Organizer's Last name"
ORGANIZER_FIRST_COL = "Organizer's First Name"
SESSION_TITLE_COL = "Title of Session"
SPEAKER_EMAIL_COLS = [
    "Speaker 1: Email",
    "Speaker 2: Email",
    "Speaker 3: Email",
]


def clean(value: str | None) -> str:
    return (value or "").strip()


def build_email_text(
    organizer_first: str,
    organizer_last: str,
    organizer_email: str,
    speaker_emails: list[str],
    session_title: str,
) -> str:
    return (
        f"To: {organizer_email}\n"
        f"Subject: IISA-BHU-2026 Session Proposal Received - {session_title}\n\n"
        f"Dear Dr. {organizer_last},\n\n"
        "The International Indian Statistical Association (IISA) has received your "
        f"session proposal titled {session_title} for the IISA-BHU-2026 conference, "
        "to be held at the Banaras Hindu University, Varanasi, India on "
        "December 26-30, 2026 "
        "(https://www.intindstat.org/conference2026/index).\n\n"
        "We will convey our decision about this session proposal to you very soon.\n\n"
        "Sincerely,\n"
        "IISA-BHU-2026 Conference Committee\n\n"
        f"[Organizer Name: {organizer_first} {organizer_last}]\n"
        f"[Speaker Emails: {', '.join(speaker_emails)}]\n"
    )


def generate_emails(csv_path: Path, output_dir: Path) -> int:
    output_dir.mkdir(parents=True, exist_ok=True)
    created = 0

    with csv_path.open(newline="", encoding="utf-8-sig") as infile:
        reader = csv.DictReader(infile)

        # Spreadsheet row numbers: header is row 1, first record is row 2.
        for row_number, row in enumerate(reader, start=2):
            organizer_email = clean(row.get(ORGANIZER_EMAIL_COL))
            organizer_last = clean(row.get(ORGANIZER_LAST_COL))
            organizer_first = clean(row.get(ORGANIZER_FIRST_COL))
            session_title = clean(row.get(SESSION_TITLE_COL))
            speaker_emails = [
                email
                for email in (clean(row.get(col)) for col in SPEAKER_EMAIL_COLS)
                if email
            ]

            if not organizer_email or not organizer_last or not session_title:
                continue

            body = build_email_text(
                organizer_first=organizer_first,
                organizer_last=organizer_last,
                organizer_email=organizer_email,
                speaker_emails=speaker_emails,
                session_title=session_title,
            )
            out_file = output_dir / f"{row_number}.txt"
            out_file.write_text(body, encoding="utf-8")
            created += 1

    return created


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Generate session acknowledgement email drafts from a CSV file."
    )
    parser.add_argument(
        "csv_file",
        nargs="?",
        default="TestSheet_26_05_26 - Sheet1.csv",
        help="Path to the input CSV file (default: TestSheet_26_05_26 - Sheet1.csv)",
    )
    parser.add_argument(
        "-o",
        "--output-dir",
        default="email_drafts",
        help="Directory where row_number.txt files will be written (default: email_drafts)",
    )
    args = parser.parse_args()

    csv_path = Path(args.csv_file)
    output_dir = Path(args.output_dir)

    if not csv_path.exists():
        raise SystemExit(f"Input file not found: {csv_path}")

    count = generate_emails(csv_path=csv_path, output_dir=output_dir)
    print(f"Created {count} email draft file(s) in '{output_dir}'.")


if __name__ == "__main__":
    main()