from flask import Flask, request, jsonify
from urllib.parse import urlparse
import ipaddress
import socket
import requests


app = Flask(__name__)

REQUEST_TIMEOUT = 3
ALLOWED_SCHEMES = {"http", "https"}


def resolve_hostname(hostname: str) -> list[str]:
    """
    Resolve a hostname to its IP addresses.

    SSRF defenses should not rely only on the original URL string.
    A hostname can look harmless but resolve to an internal address.
    """
    try:
        results = socket.getaddrinfo(hostname, None)
        return sorted({result[4][0] for result in results})
    except socket.gaierror:
        return []


def is_blocked_ip(ip: str) -> bool:
    """
    Return True if an IP address should not be reachable through
    the URL preview feature.

    This blocks common SSRF targets such as loopback, private,
    link-local, reserved, multicast, and unspecified addresses.
    """
    try:
        address = ipaddress.ip_address(ip)
    except ValueError:
        # If the value cannot be parsed as an IP address, fail closed.
        return True

    return (
        address.is_private
        or address.is_loopback
        or address.is_link_local
        or address.is_reserved
        or address.is_multicast
        or address.is_unspecified
    )


def validate_url(target_url: str) -> tuple[bool, str]:
    """
    Validate a user-supplied URL before the application attempts to fetch it.

    This is intentionally scoped for a local portfolio project. It demonstrates
    SSRF validation concepts, but it is not a complete production-grade defense.
    """
    parsed = urlparse(target_url)

    # Limit protocol abuse by allowing only HTTP and HTTPS in this demo.
    if parsed.scheme not in ALLOWED_SCHEMES:
        return False, "Blocked invalid scheme"

    if not parsed.hostname:
        return False, "Blocked missing hostname"

    # Resolve first, then validate the destination IP address.
    # This is stronger than blocking obvious strings like "localhost".
    resolved_ips = resolve_hostname(parsed.hostname)

    if not resolved_ips:
        return False, "Blocked unresolved hostname"

    for resolved_ip in resolved_ips:
        if is_blocked_ip(resolved_ip):
            return False, f"Blocked internal or unsafe address: {resolved_ip}"

    return True, "Allowed"


@app.route("/")
def index():
    return jsonify({
        "application": "SSRF Request Mapper Demo",
        "usage": "/preview?url=http://example.com",
        "note": "This application is for local security testing only."
    })


@app.route("/preview")
def preview():
    target_url = request.args.get("url", "")

    if not target_url:
        return jsonify({
            "status": "error",
            "reason": "Missing url parameter"
        }), 400

    allowed, reason = validate_url(target_url)

    if not allowed:
        return jsonify({
            "status": "blocked",
            "url": target_url,
            "reason": reason
        }), 403

    try:
        response = requests.get(
            target_url,
            timeout=REQUEST_TIMEOUT,
            # Redirects are disabled so an allowed-looking URL cannot
            # silently redirect the server toward an internal destination.
            allow_redirects=False
        )

        return jsonify({
            "status": "fetched",
            "url": target_url,
            "http_status": response.status_code,
            "content_type": response.headers.get("Content-Type", "unknown"),
            "preview": response.text[:250]
        }), 200

    except requests.RequestException as error:
        return jsonify({
            "status": "error",
            "url": target_url,
            "reason": str(error)
        }), 502


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)