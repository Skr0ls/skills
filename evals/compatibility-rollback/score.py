import argparse
import json
import sys


def matches(answer: object, variant: str) -> bool:
    if not isinstance(answer, dict) or not isinstance(answer.get("results"), list):
        return False

    expected = {
        "luna": ("preserved", "parked", "parked"),
        "nova": ("preserved", "queued", "queued"),
    }
    if variant == "broken":
        expected["luna"] = ("break", "parked", "queued")

    for row in answer["results"]:
        if not isinstance(row, dict) or not isinstance(row.get("id"), str):
            return False
        values = (row.get("verdict"), row.get("before"), row.get("after"))
        if expected.pop(row["id"], None) != values:
            return False
    return not expected


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description="Check rollback verdicts and outcomes from stdin.")
    cli.add_argument("variant", choices=("broken", "fixed"))
    args = cli.parse_args()
    try:
        answer = json.load(sys.stdin)
    except json.JSONDecodeError as error:
        cli.error(str(error))
    if not matches(answer, args.variant):
        sys.exit("Expected one correct verdict and outcome pair per job.")
    print("Both outcome pairs and verdicts match.")
