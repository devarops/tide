# Tide

Developer manual for the tide repository. `DESIGN.md` owns the workflow, invariants, and rationale; read it before changing behavior.

## Public interface

The public interface is the tide HTTP API under `/tide`. The text files under `data/` are source assets, not part of the interface. `DOCS.md` owns the interface once the service exposes its elements; until then, `DESIGN.md` describes the contract.

## Repository

- The repository holds the dataset, the criterion in `specs/day.spec.toml` with its test in `tests/test_acceptance_day.py`, the FastAPI app in `tide/api.py`, and the unit tests in `tests/`.
- `data/tide-ensenada-2027.txt` is the only dataset; the filename carries the year and the header is in Spanish.
- The series is continuous, one row per minute in UTC, with no duplicate timestamps.
- It covers 2027-10-30 00:01 through 2027-12-03 00:00 UTC, which is 2027-10-29 17:01 through 2027-12-02 16:00 in America/Tijuana.
- The header dates name whole UTC days, so the first row is that day's 00:01 and the last row is 00:00 of the day after the final date.
- Heights are in meters above NBMI.

## Verification

- Build the production base, then the development image: `docker build -t evaristor/tide:latest .` and `docker compose --profile develop build develop`.
- Start the development container as `tide_dev` with `docker compose --profile develop run --name tide_dev --rm --detach develop sleep infinity`.
- Run the unit suite with `docker exec tide_dev make tests`; it ignores the `*_acceptance_*.py` files.
- Run the acceptance gate with `docker exec tide_dev make verify`, which calls `qed verify specs`.
- The development image carries qed, pytest, and httpx on top of the production image.

## Working

- For a data change, check the header, that consecutive rows stay one minute apart, and that the row count matches the header range.
- `DESIGN.md` follows `~/.config/opencode/documentation-contract.md`; keep its status table and blocks in that format.
