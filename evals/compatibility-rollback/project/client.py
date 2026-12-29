import argparse
import importlib
import json


def main() -> None:
    cli = argparse.ArgumentParser()
    cli.add_argument("worker", choices=("v1", "v2"))
    cli.add_argument("--producer", choices=("v1", "v2"))
    args = cli.parse_args()
    worker = importlib.import_module(args.worker)
    producer = importlib.import_module(args.producer or args.worker)

    outcomes = {}
    for name, delivery in (("luna", "hold"), ("nova", "send")):
        pending = json.dumps(producer.enqueue(delivery))
        outcomes[name] = worker.deliver(json.loads(pending))

    print(json.dumps(outcomes))


if __name__ == "__main__":
    main()
