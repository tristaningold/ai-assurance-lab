# Follow Alpha’s request

```mermaid
flowchart LR
    A["Demo caller (Alpha)"] -->|customer label, prompt, file ID| H[Python request handler]
    F["Synthetic files (fixtures/files.json)"] -->|source text for file ID| H
    H -->|prompt and source text| M["Mock inference (mock-v1)"]
    H -->|customer, prompt, file ID| Q["runtime/requests"]
    M -->|answer and request ID| R["runtime/results"]
    R -->|saved answer| A
    D[Developer] -. edits handler or model reference .-> H
    D -. edits mock behavior .-> M
```

Each result contains the request ID that connects it to the original prompt. The mock answer repeats the prompt and source text, so the result file is another place where those inputs can be read. The diagram groups functions by their job. All processing runs in one Python process on the local machine.

The demo supplies the customer label. Anyone with local access to the files can read them. Authentication, access checks between customers, and real model execution are outside this milestone.
