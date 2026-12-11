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

## Temporary workers and job history

```mermaid
flowchart LR
    Q[Batch coordinator] -->|queued event| J[Event journal on disk]
    Q --> P[Local worker pool]
    P -->|running event| J
    P -->|request ID, customer and file| S[Existing mock service]
    S -->|authorized inference| R[Request and result files]
    P -->|final job snapshot| F[Job files on disk]
    P -->|succeeded or failed event| J
    J --> L[Fresh reader filtering by request ID]
```

The coordinator assigns each request a job ID and records it before dispatch. The thread that picks it up records its own identifier. Successful jobs call the same ownership and model-approval checks as interactive requests, retaining the submitted request ID on the result. For the injected failure the thread records `injected_processing_failure` while the other jobs continue. Returning from the pool waits for the threads to exit. The reader then opens the journal directly from disk.

UTC event timestamps establish when this program recorded each transition. Worker names identify local threads within this pool. The model field describes the version assigned to the job; a failed job can have that field even if inference never began. The failure reason records the simulated condition. These local files demonstrate evidence persistence after orderly shutdown. TPU scaling, production throughput, abrupt process loss, and log integrity require separate evidence.

## What belongs in the assessment

The local service relies on customer labels, file grants, model approvals and job records. The people who can edit those inputs, change the code or read local storage can affect the same customer promises. See the [mock service description](scope/soc2-system-description.md) for the workload boundary and the [proposed ISMS scope](scope/isms-scope.md) for the organizational responsibilities surrounding it.

## Proposed second-cloud diagnostics path

```mermaid
flowchart LR
    J[Existing job events] --> E[Proposed vendor allowlist exporter]
    K[Separate customer pseudonym mapping] --> E
    E -->|write-only transfer identity| B[Proposed vendor AWS diagnostics bucket]
    B -->|time-limited read| O[Incident responder]
```

This is an undeployed design. See the [change proposal](changes/second-cloud.md) for proposed region, roles, retention and verification work.
