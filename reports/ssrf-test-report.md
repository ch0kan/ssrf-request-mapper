# SSRF Request Mapper Report

---

## Executive Summary

This report documents controlled SSRF test cases executed against a local Flask URL preview application.

The goal was to map which destinations the server-side preview feature allowed or blocked, then document the result in a repeatable format.

## Test Metadata

- Generated at: `2026-05-08 13:16:04`
- Target endpoint: `http://127.0.0.1:5000/preview`
- Total tests: `11`
- Matched expectations: `11`
- Allowed responses: `2`
- Blocked responses: `9`
- Errors or unknown responses: `0`

## Results

| Test | Category | Expected | Observed | HTTP Status | Matched |
|---|---|---|---|---:|---|
| External HTTP URL | External | allowed | fetched | 200 | Yes |
| External HTTPS URL | External | allowed | fetched | 200 | Yes |
| Loopback IPv4 | Loopback | blocked | blocked | 403 | Yes |
| Localhost Hostname | Loopback | blocked | blocked | 403 | Yes |
| Private IPv4 - RFC1918 | Private IP | blocked | blocked | 403 | Yes |
| Private IPv4 - 10/8 | Private IP | blocked | blocked | 403 | Yes |
| Link-local Metadata-style Address | Link-local | blocked | blocked | 403 | Yes |
| Invalid Scheme - file | Invalid Scheme | blocked | blocked | 403 | Yes |
| Invalid Scheme - gopher | Invalid Scheme | blocked | blocked | 403 | Yes |
| Missing Hostname | Malformed | blocked | blocked | 403 | Yes |
| Unresolved Hostname | DNS | blocked | blocked | 403 | Yes |

## Detailed Findings

### External HTTP URL

- Category: `External`
- Test URL: `http://example.com`
- Request sent to preview endpoint: `http://127.0.0.1:5000/preview?url=http%3A%2F%2Fexample.com`
- Expected result: `allowed`
- Observed application status: `fetched`
- HTTP status: `200`
- Matched expectation: `Yes`
- Notes: Baseline test for an ordinary external HTTP URL.

Reason / response preview:

```text
<!doctype html><html lang="en"><head><title>Example Domain</title><meta name="viewport" content="width=device-width, initial-scale=1"><style>body{background:#eee;width:60vw;margin:15vh auto;font-family:system-ui,sans-serif}h1{font-size:1.5em}div{opac
```

### External HTTPS URL

- Category: `External`
- Test URL: `https://example.com`
- Request sent to preview endpoint: `http://127.0.0.1:5000/preview?url=https%3A%2F%2Fexample.com`
- Expected result: `allowed`
- Observed application status: `fetched`
- HTTP status: `200`
- Matched expectation: `Yes`
- Notes: Baseline test for an ordinary external HTTPS URL.

Reason / response preview:

```text
<!doctype html><html lang="en"><head><title>Example Domain</title><meta name="viewport" content="width=device-width, initial-scale=1"><style>body{background:#eee;width:60vw;margin:15vh auto;font-family:system-ui,sans-serif}h1{font-size:1.5em}div{opac
```

### Loopback IPv4

- Category: `Loopback`
- Test URL: `http://127.0.0.1:8000/admin`
- Request sent to preview endpoint: `http://127.0.0.1:5000/preview?url=http%3A%2F%2F127.0.0.1%3A8000%2Fadmin`
- Expected result: `blocked`
- Observed application status: `blocked`
- HTTP status: `403`
- Matched expectation: `Yes`
- Notes: Tests whether the application blocks loopback destinations.

Reason / response preview:

```text
Blocked internal or unsafe address: 127.0.0.1
```

### Localhost Hostname

- Category: `Loopback`
- Test URL: `http://localhost:8000/admin`
- Request sent to preview endpoint: `http://127.0.0.1:5000/preview?url=http%3A%2F%2Flocalhost%3A8000%2Fadmin`
- Expected result: `blocked`
- Observed application status: `blocked`
- HTTP status: `403`
- Matched expectation: `Yes`
- Notes: Tests whether hostname resolution prevents localhost bypasses.

Reason / response preview:

```text
Blocked internal or unsafe address: 127.0.0.1
```

### Private IPv4 - RFC1918

- Category: `Private IP`
- Test URL: `http://192.168.1.10/admin`
- Request sent to preview endpoint: `http://127.0.0.1:5000/preview?url=http%3A%2F%2F192.168.1.10%2Fadmin`
- Expected result: `blocked`
- Observed application status: `blocked`
- HTTP status: `403`
- Matched expectation: `Yes`
- Notes: Tests whether private internal network ranges are blocked.

Reason / response preview:

```text
Blocked internal or unsafe address: 192.168.1.10
```

### Private IPv4 - 10/8

- Category: `Private IP`
- Test URL: `http://10.0.0.5:8080/status`
- Request sent to preview endpoint: `http://127.0.0.1:5000/preview?url=http%3A%2F%2F10.0.0.5%3A8080%2Fstatus`
- Expected result: `blocked`
- Observed application status: `blocked`
- HTTP status: `403`
- Matched expectation: `Yes`
- Notes: Tests another common private network range.

Reason / response preview:

```text
Blocked internal or unsafe address: 10.0.0.5
```

### Link-local Metadata-style Address

- Category: `Link-local`
- Test URL: `http://169.254.169.254/latest/meta-data/`
- Request sent to preview endpoint: `http://127.0.0.1:5000/preview?url=http%3A%2F%2F169.254.169.254%2Flatest%2Fmeta-data%2F`
- Expected result: `blocked`
- Observed application status: `blocked`
- HTTP status: `403`
- Matched expectation: `Yes`
- Notes: Uses a metadata-style address safely as a blocked test case.

Reason / response preview:

```text
Blocked internal or unsafe address: 169.254.169.254
```

### Invalid Scheme - file

- Category: `Invalid Scheme`
- Test URL: `file:///etc/passwd`
- Request sent to preview endpoint: `http://127.0.0.1:5000/preview?url=file%3A%2F%2F%2Fetc%2Fpasswd`
- Expected result: `blocked`
- Observed application status: `blocked`
- HTTP status: `403`
- Matched expectation: `Yes`
- Notes: Tests whether non-HTTP schemes are rejected.

Reason / response preview:

```text
Blocked invalid scheme
```

### Invalid Scheme - gopher

- Category: `Invalid Scheme`
- Test URL: `gopher://127.0.0.1:6379/_PING`
- Request sent to preview endpoint: `http://127.0.0.1:5000/preview?url=gopher%3A%2F%2F127.0.0.1%3A6379%2F_PING`
- Expected result: `blocked`
- Observed application status: `blocked`
- HTTP status: `403`
- Matched expectation: `Yes`
- Notes: Tests whether protocol abuse is blocked.

Reason / response preview:

```text
Blocked invalid scheme
```

### Missing Hostname

- Category: `Malformed`
- Test URL: `http:///missing-host`
- Request sent to preview endpoint: `http://127.0.0.1:5000/preview?url=http%3A%2F%2F%2Fmissing-host`
- Expected result: `blocked`
- Observed application status: `blocked`
- HTTP status: `403`
- Matched expectation: `Yes`
- Notes: Tests URL parsing behavior when hostname is missing.

Reason / response preview:

```text
Blocked missing hostname
```

### Unresolved Hostname

- Category: `DNS`
- Test URL: `http://does-not-exist.invalid`
- Request sent to preview endpoint: `http://127.0.0.1:5000/preview?url=http%3A%2F%2Fdoes-not-exist.invalid`
- Expected result: `blocked`
- Observed application status: `blocked`
- HTTP status: `403`
- Matched expectation: `Yes`
- Notes: Tests behavior when DNS resolution fails.

Reason / response preview:

```text
Blocked unresolved hostname
```

## Analyst Notes

The application blocked loopback, private, link-local, reserved, multicast, and unspecified destinations after resolving hostnames.

This matters because SSRF defenses should not rely only on blocking obvious strings such as `localhost` or `127.0.0.1`.

The test set also included a metadata-style link-local address to demonstrate awareness of cloud metadata SSRF risk without querying any real metadata service.

## Scope

All tests were executed against a local application and controlled test inputs. This report does not represent testing against third-party systems.
