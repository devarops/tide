# Tide

Developer manual for the tide repository. `DESIGN.md` owns the workflow, invariants, and rationale; read it before changing behavior.

## Public interface

The public interface is the tide HTTP API under `/tide`. The text files under `data/` are source assets, not part of the interface. `DOCS.md` owns the interface once the service exposes its elements; until then, `DESIGN.md` describes the contract.

## Repository

- The repository holds the dataset, the acceptance harness, the FastAPI app in `tide/api.py`, and the unit tests in `tests/`.
- `data/tide-ensenada-2027.txt` is the only dataset; the filename carries the year and the header is in Spanish.
- The series is continuous, one row per minute in UTC, with no duplicate timestamps.
- It covers 2027-10-31 00:01 through 2027-12-02 00:00 UTC, which is 2027-10-30 17:01 through 2027-12-01 16:00 in America/Tijuana.
- Heights are in meters above NBMI.

## Verification

- Build the production base, then the development image: `docker build -t evaristor/tide:latest .` and `docker compose --profile develop build develop`.
- Start the development container as `tide_dev` with `docker compose --profile develop run --name tide_dev --rm --detach develop sleep infinity`.
- Run the unit suite with `docker exec tide_dev make tests`; it ignores the `*_acceptance_*.py` files.
- Run the acceptance gate with `docker exec tide_dev make verify`, which calls `qed verify specs`.
- The development image carries qed, pytest, and httpx on top of the production image.

## Working

- For a data change, check the header and that consecutive rows stay one minute apart.
- `DESIGN.md` follows `~/.config/opencode/documentation-contract.md`; keep its status table and blocks in that format.
