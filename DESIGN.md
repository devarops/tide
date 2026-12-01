# Design: tide

`DESIGN.md` is the system's workflow for programmers. It is the target before implementation and the description of what was built after. It owns the mechanism and ordering; `DOCS.md` owns the caller's view, and `specs/*.spec.toml` owns the observable criteria.

## Status

| Block | Status | Evidence |
| --- | --- | --- |
| Request path and canonical form | planned | no artifact yet |
| Local clock and complete days | planned | no artifact yet |
| Archive and availability | planned | no artifact yet |
| Package response | planned | no artifact yet |
| Failure contract | planned | no artifact yet |
| Serving and verification | planned | no artifact yet |

## Request path and canonical form

A request names a station and a local slice. The station is the `station` query parameter, defaults to `ensenada`, and today accepts only that value. The slice is a day, an hour, or a minute, and the path depth selects it.

- `GET /tide/{year}/{month}/{day}/` returns the day.
- `GET /tide/{year}/{month}/{day}/{hour}/` returns the hour.
- `GET /tide/{year}/{month}/{day}/{hour}/{minute}` returns the point.

The canonical form writes the month and day without leading zeros, ends the day and the hour with a slash, ends the point without one, and omits the default station. The router accepts zero-padded numbers, either slash form, and an explicit `station=ensenada`, then answers with a 308 to the canonical URL and no body.

Why: one resource has one address, so caches, logs, and citations agree. A caller who writes `2027/11/06` or repeats the default station gets the data instead of a false 404.

## Local clock and complete days

All times are local wall-clock times in `America/Tijuana`, which matches `America/Los_Angeles` throughout the archive. A served day runs from 00:00 through 23:59 and holds 1440 rows; a served hour holds 60; a point holds one.

The archive contains the fall-back transition of 2027-11-07, when the hour from 01:00 through 01:59 occurs twice. The service keeps the first pass, with offset `-07:00`, and discards the second, with offset `-08:00`. The day's timestamps therefore move from 01:59 with offset -07:00 to 02:00 with offset -08:00.

A day is available only when all 1440 wall-clock minutes of its local day exist after that resolution. A partial day is not available, even when the archive holds most of it.

A spring-forward day would lack the 02:00 hour and could never meet the completeness rule. The archive contains no such day today. A file that adds one would reopen the rule.

Why: fixed lengths let a client index a day or an hour without reading timestamps, and a partial day would silently misrepresent coverage. The first pass is the earlier instant for a wall-clock label, so each label names one row.

## Archive and availability

The source of truth is the text files under `data/`, one per station and year. Each file carries a header with the station, coordinates, range, time zone, sampling interval, datum, and units, followed by one row per minute in UTC. The current file, `data/tide-ensenada-2027.txt`, holds 2027 padded by two days at each end.

At request time the service selects the file whose header covers the requested year, reads the rows, converts each instant to `America/Tijuana`, resolves the fall-back, and tests completeness. There is no build step and no database: a file that is added or extended becomes visible on the next request. There is no discovery route. A 404 states that the slice is not available now.

Why: the archive grows in downloads, not in deploys. Computing availability from the files keeps the API true to what exists and removes a second source of truth that could drift.

## Package response

Every 200 response is a Frictionless Data Package descriptor with one resource and inline data. The package carries its name, a title, the station, its coordinates, the datum `NBMI`, the time zone, the sampling interval in minutes, and the slice's temporal start and end. The package name, `tide-ensenada`, never includes the time range.

The resource names the slice (`tide-2027-11-06`, `tide-2027-11-06-11`, `tide-2027-11-06-11-00`) and declares the `tabular-data-resource` profile and the `json` format. Its Table Schema holds two fields:

- `datetime`: type `datetime`, format `%Y-%m-%dT%H:%M:%S%z`.
- `sea_level`: type `number`, unit `m`, described as the height in meters above NBMI.

The schema's primary key is `datetime`. The data is an array of objects with those two fields, one per minute, in local order.

The package states interpretation only: station, coordinates, datum, units, time zone, sampling, and coverage. It does not name the source, a license, or a usage caveat.

Why: the package travels with the numbers, so a saved response still says what the heights mean. One shape serves all three depths, and the schema rejects a timestamp without its offset.

## Failure contract

A malformed path or query value returns 422: month 13, hour 24, minute 60, or a non-numeric segment. A well-formed slice that is not a complete day returns 404, and so does a station other than `ensenada`. Every error body is `{"error": "<message>"}` in a JSON response.

A 200 carries a long-lived immutable cache directive; a 404 is not cached, because a later file can make the slice available.

Why: the status separates a caller's mistake from the archive's current state, and the cache rule follows the archive's append-only growth.

## Serving and verification

The service is a FastAPI application served by uvicorn in the team's container pattern: a production `Dockerfile`, a `Dockerfile.dev`, a compose service, and Make targets for tests and verification. The pytest suite under `tests/` covers the routes, the clock rules, the package shape, and the failure contract. The observable criteria live in `specs/*.spec.toml`, `DOCS.md` lists the public interface, and `AGENTS.md` carries the developer setup.

The API is the only public interface. There is no HTML front end and no client in this repository.

Why: FastAPI gives typed routing, redirects, and an OpenAPI document that publishes the contract, and the container and spec conventions are the ones the other repositories already use.

## Decisions and rejected alternatives

- **One package per response.** Every depth returns the same shape, so a client parses one document. Rejected: a bare tabular resource, which needs a second document for the station and datum; and one package for the whole series, which cannot describe a dynamic slice.
- **Fixed wall-clock lengths.** A day is 1440 rows and an hour is 60, always. Rejected: a 25-hour day that returns all 1500 minutes, which makes every client handle a variable shape once a year.
- **The first pass of a repeated hour.** A wall-clock label names one row. Rejected: returning both passes, which breaks the label, and dropping the day, which loses data.
- **Complete days only.** A partial day returns 404. Rejected: partial responses, which misstate coverage, and null padding, which invents rows.
- **Availability at request time.** The files are the only state. Rejected: a database index or a generated manifest, which adds a build step and a state that can lag the archive.
- **No discovery route.** A 404 states the current fact. Rejected: a coverage document, which is another answer to keep true as the archive grows.
- **Interpretation-only metadata.** The package says what the numbers mean and nothing about their origin or terms. Rejected: source, license, and caveat fields, which the team left out of this contract.
- **Station as a query parameter with a default.** The readable path stays short and a second station fits without a new URL shape. Rejected: a station path segment, which lengthens every URL, and a subdomain, which adds deployment per station.
- **Canonical redirects.** A variant heals to the canonical URL. Rejected: strict 404s for variants, which report missing data for a formatting difference.
- **A strict datetime pattern.** The schema enforces the offset. Rejected: the `any` format, which would accept a timestamp without one.
- **FastAPI in a container.** The contract, the OpenAPI document, and the tests follow the team's existing pattern. Rejected: a static build with a router, which splits one contract across a pipeline and a service.
