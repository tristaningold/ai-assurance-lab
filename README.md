# AI Assurance Lab

Trace a fictional manufacturing customer's request from a source file to a saved answer. The fictional vendor operates the service and model. This first exercise runs on your computer using synthetic records and a Python function that produces a mock answer.

## Try the first request

From the repository root, using Python 3.12 or newer:

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
python -m pytest -q
python -m lab.demo request
```

If the environment is already set up, start at the activation command. The demo submits Alpha’s file `alpha-part-001` and prints the saved answer. Each run gets fresh identifiers.

1. Open `runtime/results/<result_id>.json`, using the result ID printed by the demo.
2. Follow its `request_id` to `runtime/requests/<request_id>.json`. This contains the prompt and the input file ID.
3. Find that file ID in [the sample file catalog](fixtures/files.json) to see the source text and its listed owner.

The caller supplies the customer label. This exercise tests persistence. The next exercise will test access across customers. Generated records live in the Git-ignored `runtime/` folder. See the [architecture diagram](docs/architecture.md).
