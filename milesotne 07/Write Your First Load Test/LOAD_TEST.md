# Movie Quote Vault Load-Test Report

## Executive summary

The test exercised the three required API workflows with **50 virtual users over 30 seconds**. All 50 virtual users completed successfully, producing 50 HTTP requests with no failed virtual users and no non-2xx responses in this run. The paginated quote endpoint was the fastest path, while the favorites endpoint exposed the expected event-loop blocking behavior from the injected 50 ms busy wait.

Because the test runs against a local Node.js process and sends one request per virtual user, the results are a baseline for comparing the endpoint implementations rather than a production-capacity claim.

## Test configuration

| Setting | Value |
|---|---:|
| Tool | Artillery 2.0.33 |
| Target | `http://localhost:3001` |
| Virtual users | 50 |
| Test phase | 30 seconds |
| Scenarios | Unpaginated GET, paginated GET, favorites POST |
| Requests sent | 50 |
| Responses in this run | 50 successful responses |
| Failed virtual users | 0 |

The request mix was scenario-weighted evenly. The observed distribution was 22 unpaginated requests, 18 paginated requests, and 10 favorites requests because each virtual user selects a scenario independently.

## Endpoint metrics

| Endpoint | Requests | Median | p95 | Approx. throughput | Error rate |
|---|---:|---:|---:|---:|---:|
| `GET /api/quotes/unpaginated` | 22 | 1 ms | 2 ms | 0.73 req/s | 0% |
| `GET /api/quotes?page=1&limit=20` | 18 | 1 ms | 2 ms | 0.60 req/s | 0% |
| `POST /api/favorites` | 10 | 50.9 ms | 50.9 ms | 0.33 req/s | 0% |
| **All endpoints** | **50** | **1 ms** | **50.9 ms** | **1.67 req/s** | **0%** |

Throughput is calculated as the number of requests observed for an endpoint divided by the 30-second test duration. Artillery's aggregate request rate was approximately 2 requests per second because the arrivals are scheduled over the phase and rounded by the local runner.

## Comparison

The paginated endpoint returned the same API-level success status as the unpaginated endpoint while transferring only 20 records instead of all 1,000. In this small local run, both GET paths had a 1 ms median and a 2 ms p95, so latency alone did not expose a meaningful difference. The payload-size difference was clear: the unpaginated route transferred approximately 3.14 MB across its 22 requests, and it forces chunked transfer encoding. The paginated route is therefore the safer scalable design even when a low-volume local test makes both routes appear fast.

The favorites endpoint had a median and p95 of 50.9 ms. That stable floor matches the synchronous 50 ms busy loop in the starter code. Since the loop blocks the event loop, concurrent quote requests can also experience elevated latency as traffic increases, even though this low-volume run did not produce errors.

## What p95 means and why it matters

**p95 is the response-time value at or below which 95% of measured requests completed.** The remaining 5% of requests were slower than that value. It is useful because an average can hide a small but important group of slow requests; p95 shows a user-facing tail of the latency distribution and is commonly used to assess consistency under load.

For this run, the overall p95 was 50.9 ms because the favorites requests were slower than both GET paths. The endpoint-level p95 values show that the paginated and unpaginated GET requests were consistently fast in the local baseline, while the blocking favorites route determined the overall tail.

## Hidden-error impact assessment

| Injected issue | Expected effect on performance or correctness | Evidence from this run |
|---|---|---|
| Missing CORS middleware | Browser clients on another origin can fail before measuring API performance. | Direct `curl` checks worked; browser-origin behavior requires a cross-origin frontend test. |
| Forced chunked transfer | Large responses are streamed without a declared content length, increasing transfer and buffering complexity. | The unpaginated response included `Transfer-Encoding: chunked`. |
| Pagination off-by-one | Clients may request and display an unnecessary empty page. | `totalPages` was 51 for 1,000 records at a limit of 20; the correct count is 50. |
| Synchronous 50 ms busy wait | Blocks every request sharing the Node.js event loop. | Favorites median and p95 were both about 50.9 ms. |
| No input validation | Invalid favorites can be stored and later resolve to an unknown quote. | A valid request succeeded, while the route contains no guard for malformed IDs. |

## Reproduction

From this directory, install the server dependencies, start the API, and run:

```bash
cd server
npm install
npm start
```

In a second terminal:

```bash
npx artillery run load-test.yml
```

The generated configuration is intentionally a measurement artifact. It does not repair the five injected challenge issues; it documents their observable effects as required by the assignment.
