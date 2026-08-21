# Manual Test Findings

## Test environment

The API was started with Node.js on `http://localhost:3001`. The server initially failed because `server.js` referenced `express` without importing it. I added the missing import so the provided starter application could be executed; the five intentionally injected challenge issues remain unchanged.

## Endpoint checks

| Endpoint | Result | Observation |
|---|---:|---|
| `GET /api/quotes/unpaginated` | 200 | Returned all 1,000 quotes. The response used `Transfer-Encoding: chunked` and did not expose a `Content-Length` header. |
| `GET /api/quotes?page=1&limit=20` | 200 | Returned 20 quotes and `total: 1000`. The endpoint reported `totalPages: 51`, although 1,000 records at 20 per page require 50 pages. |
| `POST /api/favorites` with `{"quoteId":1}` | 200 | Added the favorite successfully, but the route performs a synchronous 50 ms busy wait before responding. |
| `POST /api/favorites` with an invalid or missing `quoteId` | 200 | The route accepts invalid input because it has no validation and can store an undefined or null identifier. |

## Load-test configuration

The Artillery test creates 50 virtual users across a 30-second phase and distributes them across the three required scenarios: unpaginated quotes, paginated quotes, and adding a favorite. The favorites scenario generates a valid random quote ID from 1 through 1,000 for each request so the baseline measures endpoint behavior rather than malformed test data.

## Known issues intentionally left for analysis

1. **Missing CORS middleware:** browser-based frontend requests from another origin can fail even though direct `curl` requests succeed.
2. **Chunked unpaginated response:** the endpoint explicitly forces chunked transfer for a large payload, adding framing and streaming overhead under load.
3. **Pagination off-by-one:** the `totalPages` calculation adds one when the total is evenly divisible by the limit, so the API advertises a non-existent extra page.
4. **Synchronous blocking:** the 50 ms busy loop blocks Node.js's event loop and increases latency for unrelated requests during concurrent traffic.
5. **Missing input validation:** `/api/favorites` accepts missing, null, non-numeric, and out-of-range quote IDs.
