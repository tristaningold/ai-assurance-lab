# Follow Alpha’s request

```mermaid
flowchart LR
    A["Demo caller (Alpha)"] -->|customer label, prompt, file ID| H[Python request handler]
    F["Synthetic files (fixtures/files.json)"] -->|source text for file ID| H
    H -->|prompt and source text| M["Mock inference (mock-v1)"]
    H -->|customer, prompt, file ID| Q["runtime/requests"]
    M -->|answer and request ID| R["runtime/results"]
    B["Demo caller (Beta)"] -->|supplied identity and result ID| G{"Caller matches saved owner?"}
    A -->|supplied identity and result ID| G
    R -->|stored owner and answer| G
    G -->|Alpha receives answer| A
    G -->|Beta receives denial| B
    D[Developer] -. edits handler or model reference .-> H
    D -. edits mock behavior .-> M
```

Each result contains the request ID that connects it to the original prompt. The mock answer repeats the prompt and source text, so the result file is another place where those inputs can be read. The diagram groups functions by their job. All processing runs in one Python process on the local machine.

The demo supplies the customer label. On submission the handler checks the owner in the source catalog. On retrieval the service compares that label with the owner in the stored result before returning the answer. These checks govern reads through the application. People with direct filesystem access can also read the records. A production service would obtain the caller’s identity from a verified login.

## Training and release

```mermaid
flowchart LR
    F[Candidate files and current permissions] --> E[Evaluate each file at run time]
    E --> M[Record run ID, decisions, eligible inputs and new version]
    M --> G{Release approval for requested version?}
    V[Simulated release reviewer] -->|writes version-specific approval| G
    G -->|Pending| D[Deny request]
    G -->|Approved| S[Serve and save version in result]
```

The service selects the preapproved baseline by default. To exercise a candidate, the demo explicitly requests its version. Each request checks release status before saving a result. The manifest links the version to its training run and file decisions. The release event links that same version to the reviewer and approval time. Local files and the supplied reviewer name are trusted in this simulation.
