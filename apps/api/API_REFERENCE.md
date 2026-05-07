# API Reference

This document describes the FastAPI backend in `apps/api` and the HTTP contract the frontend should use.

## Base URL

Local development:

```text
http://localhost:8000
```

API prefix for versioned endpoints:

```text
/api/v1
```

So the main frontend-ready API base URL is:

```text
http://localhost:8000/api/v1
```

## General Notes

- All request and response bodies are JSON.
- No authentication is required in the current implementation.
- The verification endpoint accepts either a NAFDAC registration number or a barcode value.
- Identifiers are trimmed and normalized to uppercase before lookup.
- A successful lookup can return either a verified drug record or an unverified result with `verified: false`.

## Endpoints

### GET /

Simple service status endpoint.

#### Response

```json
{
  "service": "Medicine Authentication API",
  "environment": "development",
  "status": "ok"
}
```

#### Usage

Use this for a quick smoke test that the process is running.

### GET /api/v1/health

Checks the API, database, and cache health.

#### Response model

```json
{
  "status": "ok",
  "message": "Medicine Auth API is operational",
  "environment": "development",
  "database": "healthy",
  "cache": "healthy"
}
```

#### Field meanings

- `status`: Overall API status.
- `message`: Human-readable health summary.
- `environment`: Current runtime environment.
- `database`: `healthy` or `unhealthy`.
- `cache`: `healthy`, `unhealthy`, or `not-configured`.

#### Example request

```bash
curl http://localhost:8000/api/v1/health
```

### POST /api/v1/verify

Verifies a medicine identifier against the synced NAFDAC registry.

The backend looks up the provided identifier against:

- `nafdac_number`
- `barcode`

#### Request body

```json
{
  "identifier": "REG-12345"
}
```

#### Request field

- `identifier` required string, minimum length 1, maximum length 64.

The backend trims whitespace and uppercases the value before lookup.

#### Successful response when verified

```json
{
  "verified": true,
  "nafdac_number": "REG-12345",
  "drug_name": "Paracetamol 500mg Tablets",
  "manufacturer": "Example Pharma Ltd",
  "status": "active",
  "expiry": "2027-12-31",
  "batch_number": "BATCH-001",
  "active_ingredient": "Paracetamol",
  "pack_size": "10 x 10 tablets",
  "source_url": "https://nafdac.gov.ng/..."
}
```

#### Successful response when not found

```json
{
  "verified": false,
  "nafdac_number": "REG-12345",
  "drug_name": null,
  "manufacturer": null,
  "status": null,
  "expiry": null,
  "batch_number": null,
  "active_ingredient": null,
  "pack_size": null,
  "source_url": null
}
```

#### Response fields

- `verified`: `true` when a matching registry record exists, otherwise `false`.
- `nafdac_number`: Normalized identifier that was looked up.
- `drug_name`: Drug name if found.
- `manufacturer`: Manufacturer name if found.
- `status`: Registry status, usually `active` for valid records.
- `expiry`: Expiry date in ISO 8601 date format, if available.
- `batch_number`: Batch or lot number, if available.
- `active_ingredient`: Active ingredient, if available.
- `pack_size`: Packaging size, if available.
- `source_url`: Original source page used during sync, if available.

#### Example request

```bash
curl -X POST http://localhost:8000/api/v1/verify \
  -H "Content-Type: application/json" \
  -d '{"identifier":"REG-12345"}'
```

## Error Handling

### 422 Unprocessable Entity

Returned when the request body is missing or malformed, or when `identifier` fails validation.

Example:

```json
{
  "detail": [
    {
      "loc": ["body", "identifier"],
      "msg": "Field required",
      "type": "missing"
    }
  ]
}
```

### 400 Bad Request

The verify route converts server-side `ValueError` exceptions into HTTP 400 responses. In normal frontend usage, this is most likely to occur if the identifier cannot be normalized or is otherwise rejected by the lookup pipeline.

Example:

```json
{
  "detail": "identifier is required"
}
```

### 500 Internal Server Error

Returned for unexpected server failures.

## Frontend Integration Notes

- Use `VITE_API_BASE_URL` in the frontend to point at the backend, for example `http://localhost:8000`.
- Build verification requests by POSTing `{ "identifier": "..." }` to `/api/v1/verify`.
- Treat `verified: false` as a valid API response, not an error state.
- Use `/api/v1/health` if you need to show backend connectivity or a maintenance banner.

## Example Frontend Flow

1. User scans a barcode or types a NAFDAC number.
2. Frontend sends `POST /api/v1/verify` with the identifier.
3. Backend returns `verified: true` with medicine details, or `verified: false` when no match is found.
4. Frontend renders a success, warning, or not-found state based on the response.