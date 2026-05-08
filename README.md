# SSRF Request Mapper

A small offensive security and secure coding project that demonstrates how Server-Side Request Forgery works in a controlled local environment.

The project includes:

- A deliberately vulnerable-style Flask URL preview feature.
- A Python mapper that sends controlled SSRF test cases.
- A generated Markdown report showing what the server allowed or blocked.
- A mitigation write-up explaining why URL string filtering is not enough.

---

## Project Goal

I built this project to demonstrate that SSRF is not just about a user fetching a URL.

The real risk is that a vulnerable server-side feature may be abused to make requests from the server’s network position. That means the important question is:

```text
What can the server reach?
```

This project maps that behavior safely using a local Flask application and controlled test payloads.

## Repository Structure

```text
ssrf-request-mapper/
├── vulnerable_app/
│   ├── app.py
│   └── requirements.txt
├── mapper/
│   ├── ssrf_mapper.py
│   └── payloads.yml
├── reports/
│   └── ssrf-test-report.md
├── screenshots/
├── README.md
└── mitigations.md
```

## What the Application Does

The Flask application exposes a URL preview endpoint:

```text
http://127.0.0.1:5000/preview?url=http://example.com
```

The application parses the supplied URL, resolves the hostname, checks the resolved IP address, and blocks unsafe destinations such as:

- Loopback addresses
- Private IP ranges
- Link-local addresses
- Reserved addresses
- Multicast addresses
- Unsupported URL schemes

Redirects are disabled so an allowed-looking URL cannot silently redirect the server toward an internal destination.

## What the Mapper Does

The mapper reads test cases from:

```text
mapper/payloads.yml
```

It sends each test case to the Flask preview endpoint and records:

- Test name
- Payload category
- Test URL
- Expected result
- Observed result
- HTTP status code
- Reason or response preview
- Whether the result matched expectation

It then generates a Markdown report:

```text
reports/ssrf-test-report.md
```

## Example Test Case

```yaml
- name: "Loopback IPv4"
  category: "Loopback"
  url: "http://127.0.0.1:8000/admin"
  expected_result: "blocked"
  notes: "Tests whether the application blocks loopback destinations."
```

## Example Output

```text
Test:
http://127.0.0.1:8000/admin

Result:
Blocked

Reason:
Blocked internal or unsafe address: 127.0.0.1
```

## Setup

From the project root:

```powershell
python -m pip install -r .\vulnerable_app\requirements.txt
```

## Run the Flask Application

In the first terminal:

```powershell
python .\vulnerable_app\app.py
```

The application runs locally on:

```text
http://127.0.0.1:5000
```

## Run the Mapper

In a second terminal:

```powershell
python .\mapper\ssrf_mapper.py
```

The generated report will be written to:

```text
reports/ssrf-test-report.md
```

## Security Lessons

This project demonstrates why naive SSRF filtering is weak.

Weak approach:

```text
Block obvious strings such as localhost or 127.0.0.1.
```

Better approach:

```text
Parse the URL, resolve the hostname, inspect the resolved IP address, enforce an allowlist, and limit redirects.
```

## Cloud Metadata Awareness

This project does not query real cloud metadata services.

I included a metadata-style link-local address, `169.254.169.254`, as a blocked local test case because cloud metadata SSRF is one of the ways this vulnerability class becomes severe in real environments.

The goal was to demonstrate awareness of the risk safely without interacting with real cloud infrastructure.

## Scope

This project was completed only against my own local application and test services.

It does not:

- Test third-party applications.
- Query real cloud metadata services.
- Implement enterprise-grade egress filtering.
- Cover every URL parser edge case.
- Replace a full web security scanner.

## Skills Demonstrated

- Python HTTP request automation with `requests`
- Flask application development
- URL parsing and hostname resolution
- Private, loopback, link-local, and reserved IP range validation
- SSRF payload design in a legal local environment
- Secure input validation and allowlist-based defense
- Markdown report generation