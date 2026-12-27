"""Check the raw files and build data/processed/events.csv."""

from pathlib import Path

from grid_collapse.data import events, load, validate

DATA_DIR = Path(__file__).resolve().parents[1] / "data"
DATED_FROM = "2021-01-01"  # NERC reports give collapse dates from here on


def main() -> None:
    nerc_events = load.load_nerc_events(DATA_DIR / "raw")
    nerc_counts = load.load_nerc_counts(DATA_DIR / "raw")
    media = load.load_media_reports(DATA_DIR / "raw")

    validate.validate_nerc_events(nerc_events)
    validate.validate_nerc_counts(nerc_counts)
    validate.validate_media_reports(media)

    single = events.find_single_source_events(nerc_events, media)
    if single:
        raise SystemExit(f"Events with only one publisher: {single}")
    table = events.build_events(nerc_events, nerc_counts, media)
    mismatches = events.find_count_mismatches(table, nerc_counts, DATED_FROM)
    if len(mismatches):
        raise SystemExit(f"Dates do not match NERC counts:\n{mismatches}")

    output = DATA_DIR / "processed" / "events.csv"
    table.to_csv(output, index=False, date_format="%Y-%m-%d", lineterminator="\n")
    print(f"NERC counts, all periods: {nerc_counts['count'].sum()} collapses")
    print(f"Dated events: {len(table)}, of which NERC counts {table['in_nerc'].sum()}")
    print(f"Saved {output.relative_to(DATA_DIR.parent)}")


if __name__ == "__main__":
    main()
