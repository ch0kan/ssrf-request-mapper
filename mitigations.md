# SSRF Mitigation Notes

---

## Executive Summary

This project demonstrated that SSRF protection should not rely on simple string filtering.

My first instinct was to block obvious values such as `localhost` and `127.0.0.1`, but that approach is weak because attackers can represent destinations in different ways. A safer approach is to parse the URL, resolve the hostname, inspect the resolved destination, restrict allowed schemes, and prevent unsafe redirects.

## What I Tested

The mapper tested controlled URL inputs against a local Flask preview endpoint.

The test cases included:

- External HTTP and HTTPS URLs
- Loopback addresses
- `localhost`
- Private IPv4 ranges
- Link-local metadata-style addresses
- Invalid schemes such as `file://` and `gopher://`
- Malformed URLs
- Unresolved hostnames

## Weak Approach

A weak SSRF mitigation approach is to block obvious strings before making a request.

```text
Blocked strings:
- localhost
- 127.0.0.1
- 169.254.169.254
```

This is not enough because the original URL string is not always a reliable representation of the final destination.

Problems with this approach:

- Hostnames can resolve to internal IP addresses.
- URLs can use alternate encodings.
- Redirects can move a request from an allowed URL to a blocked destination.
- Private network targets may not contain obvious keywords.
- Blocking a few strings does not define what is actually allowed.

## Better Approach

The improved approach validates the request based on the parsed and resolved destination.

```text
Better validation flow:
1. Parse the URL.
2. Allow only expected schemes.
3. Require a valid hostname.
4. Resolve the hostname to IP addresses.
5. Inspect each resolved IP address.
6. Block unsafe destination ranges.
7. Disable or tightly control redirects.
```

This makes the decision based on where the server would actually connect.

## URL Scheme Restrictions

The application only allows:

```text
http
https
```

This reduces protocol abuse. Unsupported schemes such as `file://` and `gopher://` are blocked before any request is attempted.

## Hostname Resolution

The application resolves hostnames before making the request.

This matters because a hostname can look safe in the original URL but resolve to an internal address.

Example risk:

```text
http://safe-looking-name.test
```

If that name resolves to:

```text
127.0.0.1
```

then the server would be making a loopback request unless the resolved IP is checked.

## Blocked IP Ranges

The application blocks destinations that fall into unsafe categories.

| Category | Why It Is Blocked |
|---|---|
| Loopback | Prevents access to local-only services |
| Private | Prevents access to internal network ranges |
| Link-local | Prevents metadata-style and local network service access |
| Reserved | Avoids undefined or special-use ranges |
| Multicast | Not valid for this URL preview use case |
| Unspecified | Prevents ambiguous destination handling |

## Redirect Handling

Redirects are disabled in the demo application.

This is important because an attacker-controlled external URL could redirect the server to an internal address.

Example risk:

```text
Initial URL:
http://attacker-controlled.example/redirect

Final redirected URL:
http://127.0.0.1:8000/admin
```

If the application validates only the first URL and follows redirects automatically, the server may still reach the internal target.

## Allowlist Thinking

A stronger production design would use an allowlist instead of trying to block every dangerous destination.

Example allowlist policy:

```text
Allowed domains:
- api.example.com
- images.examplecdn.com
```

This is safer than allowing arbitrary user-supplied URLs and trying to detect every unsafe case.

## Cloud Metadata Awareness

This project did not query real cloud metadata endpoints.

I included `169.254.169.254` only as a blocked local test case because cloud metadata SSRF is a common real-world impact path. In cloud environments, SSRF can become severe if an application can access instance metadata services or retrieve temporary credentials.

## What This Project Does Not Solve

This project is a controlled demonstration, not a full SSRF defense library.

It does not solve:

- Every URL parser edge case.
- DNS rebinding.
- Complex redirect validation.
- Enterprise egress filtering.
- Full cloud metadata hardening.
- Non-HTTP protocols beyond simple scheme blocking.

## Lessons Learned

The main lesson was that SSRF mitigation is about validating the server-side destination, not the user’s original string.

What I learned:

- String blocking is easy to bypass.
- URL parsing must happen before validation.
- DNS resolution changes the security decision.
- Redirects need their own controls.
- Internal IP ranges should be blocked unless explicitly required.
- Allowlists are easier to reason about than large blocklists.
- A good report should explain both what was blocked and why.

## Final Takeaway

The key takeaway from this project was:

```text
Do not ask, "Does this URL look safe?"
Ask, "Where will the server actually connect?"
```