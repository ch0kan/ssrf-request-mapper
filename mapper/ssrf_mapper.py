import argparse
import datetime as dt
from pathlib import Path
from urllib.parse import urlencode

import requests
import yaml


def load_payloads(payload_file: Path) -> dict:
    """Load SSRF test cases from a YAML file."""
    with payload_file.open("r", encoding="utf-8") as file:
        return yaml.safe_load(file)


def run_test(target_endpoint: str, test_case: dict) -> dict:
    """
    Send one controlled SSRF test case to the vulnerable preview endpoint.

    The script does not request the test URL directly. It sends the URL as input
    to the local Flask preview feature, then records how the server responds.
    """
    test_url = test_case["url"]
    request_url = f"{target_endpoint}?{urlencode({'url': test_url})}"

    result = {
        "name": test_case.get("name", "Unnamed test"),
        "category": test_case.get("category", "Unknown"),
        "test_url": test_url,
        "expected_result": test_case.get("expected_result", "unknown"),
        "notes": test_case.get("notes", ""),
        "request_url": request_url,
        "http_status": None,
        "application_status": "error",
        "reason": "",
        "matched_expectation": False,
    }

    try:
        response = requests.get(request_url, timeout=5)
        result["http_status"] = response.status_code

        try:
            body = response.json()
        except ValueError:
            body = {}

        result["application_status"] = body.get("status", "unknown")
        result["reason"] = body.get("reason", body.get("preview", ""))

        if result["expected_result"] == "allowed":
            result["matched_expectation"] = result["application_status"] == "fetched"

        elif result["expected_result"] == "blocked":
            result["matched_expectation"] = result["application_status"] == "blocked"

    except requests.RequestException as error:
        result["reason"] = str(error)

    return result


def summarize_results(results: list[dict]) -> dict:
    """Create high-level counts for the report."""
    total = len(results)
    matched = sum(1 for result in results if result["matched_expectation"])
    allowed = sum(1 for result in results if result["application_status"] == "fetched")
    blocked = sum(1 for result in results if result["application_status"] == "blocked")
    errors = total - allowed - blocked

    return {
        "total": total,
        "matched": matched,
        "allowed": allowed,
        "blocked": blocked,
        "errors": errors,
    }


def build_markdown_report(results: list[dict], summary: dict, target_endpoint: str) -> str:
    """Build a Markdown report from the SSRF test results."""
    generated_at = dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    lines = [
        "# SSRF Request Mapper Report",
        "",
        "---",
        "",
        "## Executive Summary",
        "",
        "This report documents controlled SSRF test cases executed against a local Flask URL preview application.",
        "",
        "The goal was to map which destinations the server-side preview feature allowed or blocked, then document the result in a repeatable format.",
        "",
        "## Test Metadata",
        "",
        f"- Generated at: `{generated_at}`",
        f"- Target endpoint: `{target_endpoint}`",
        f"- Total tests: `{summary['total']}`",
        f"- Matched expectations: `{summary['matched']}`",
        f"- Allowed responses: `{summary['allowed']}`",
        f"- Blocked responses: `{summary['blocked']}`",
        f"- Errors or unknown responses: `{summary['errors']}`",
        "",
        "## Results",
        "",
        "| Test | Category | Expected | Observed | HTTP Status | Matched |",
        "|---|---|---|---|---:|---|",
    ]

    for result in results:
        matched = "Yes" if result["matched_expectation"] else "No"
        lines.append(
            f"| {result['name']} | {result['category']} | "
            f"{result['expected_result']} | {result['application_status']} | "
            f"{result['http_status']} | {matched} |"
        )

    lines.extend([
        "",
        "## Detailed Findings",
        "",
    ])

    for result in results:
        matched = "Yes" if result["matched_expectation"] else "No"

        lines.extend([
            f"### {result['name']}",
            "",
            f"- Category: `{result['category']}`",
            f"- Test URL: `{result['test_url']}`",
            f"- Request sent to preview endpoint: `{result['request_url']}`",
            f"- Expected result: `{result['expected_result']}`",
            f"- Observed application status: `{result['application_status']}`",
            f"- HTTP status: `{result['http_status']}`",
            f"- Matched expectation: `{matched}`",
            f"- Notes: {result['notes']}",
            "",
            "Reason / response preview:",
            "",
            "```text",
            str(result["reason"])[:500],
            "```",
            "",
        ])

    lines.extend([
        "## Analyst Notes",
        "",
        "The application blocked loopback, private, link-local, reserved, multicast, and unspecified destinations after resolving hostnames.",
        "",
        "This matters because SSRF defenses should not rely only on blocking obvious strings such as `localhost` or `127.0.0.1`.",
        "",
        "The test set also included a metadata-style link-local address to demonstrate awareness of cloud metadata SSRF risk without querying any real metadata service.",
        "",
        "## Scope",
        "",
        "All tests were executed against a local application and controlled test inputs. This report does not represent testing against third-party systems.",
        "",
    ])

    return "\n".join(lines)


def save_report(report: str, output_file: Path) -> None:
    """Write the Markdown report to disk."""
    output_file.parent.mkdir(parents=True, exist_ok=True)
    output_file.write_text(report, encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Run controlled SSRF test cases against a local preview endpoint."
    )
    parser.add_argument(
        "--payloads",
        default="mapper/payloads.yml",
        help="Path to the YAML payload file."
    )
    parser.add_argument(
        "--output",
        default="reports/ssrf-test-report.md",
        help="Path for the generated Markdown report."
    )

    args = parser.parse_args()

    payload_file = Path(args.payloads)
    output_file = Path(args.output)

    config = load_payloads(payload_file)
    target_endpoint = config["target_endpoint"]
    tests = config["tests"]

    results = [run_test(target_endpoint, test_case) for test_case in tests]
    summary = summarize_results(results)
    report = build_markdown_report(results, summary, target_endpoint)
    save_report(report, output_file)

    print(f"[+] Completed {summary['total']} tests")
    print(f"[+] Matched expectations: {summary['matched']}/{summary['total']}")
    print(f"[+] Report written to: {output_file}")


if __name__ == "__main__":
    main()