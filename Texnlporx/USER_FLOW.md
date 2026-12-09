# User and System Flows — Texnlporx

## Roles and access

The repository defines no registration, login, account roles, permissions, or authorization. The workflows are local CLI use, Python library use, and a separate browser simulation.

## CLI journey

```mermaid
flowchart TD
    classDef action fill:#F8F6F0,stroke:#C0C0C0,stroke-width:2px,color:#414A4C
    classDef process fill:#414A4C,stroke:#D4AF77,stroke-width:2px,color:#F8F6F0
    classDef result fill:#F8F6F0,stroke:#D4AF77,stroke-width:2px,color:#414A4C
    A["Start python main.py or choose CLI in start.bat"]:::action --> B["Prompt for one text string"]:::action
    B --> C{"Input is blank?"}:::process
    C -- Yes --> D["Print empty-input message; exit"]:::result
    C -- No --> E["TextAnalyzer calls analyze_text"]:::process
    E --> F["Default pipeline builds AnalysisResult"]:::process
    F --> G["Print selected results in terminal"]:::result
```

The CLI does not offer a file picker, user profile, or session management. Blank input exits; a non-empty input is analyzed and printed.

## Python and file-analysis journeys

```mermaid
%%{init: {'theme':'base','themeVariables':{'primaryColor':'#F8F6F0','primaryTextColor':'#414A4C','primaryBorderColor':'#C0C0C0','lineColor':'#D4AF77','secondaryColor':'#414A4C','tertiaryColor':'#F8F6F0','actorBkg':'#F8F6F0','actorBorder':'#C0C0C0','actorTextColor':'#414A4C','actorLineColor':'#D4AF77','signalColor':'#414A4C','signalTextColor':'#414A4C'}}}%%
sequenceDiagram
    participant Dev as Python caller
    participant API as text_insight API
    participant Loader as FileLoader
    participant Pipeline as NLPPipeline
    participant Result as AnalysisResult
    Dev->>API: analyze_text(text, config)
    API->>Pipeline: run(text)
    Pipeline->>Result: populate result through processors
    Pipeline-->>Dev: AnalysisResult
    Dev->>API: analyze_file(path, config, text_column)
    API->>Loader: load(path, text_column)
    Loader-->>API: extracted text
    API->>Pipeline: analyze extracted text
    Pipeline-->>Dev: AnalysisResult
```

Errors propagate as Python exceptions (`TypeError`, `FileNotFoundError`, `FileLoadError`, or `ProcessorError` as applicable); there is no UI-specific recovery flow in the library.

## Browser simulation journey

The visitor uses section links, enters text in the simulated terminal, and presses Enter. The script prints illustrative fixed analysis values and prompts for more text. The value display is not a request-response workflow to the Python package. There is no login/logout, persistent session, onboarding, or server error flow.

Related: [README](README.md) · [Design](DESIGN.md) · [Architecture](ARCHITECTURE.md) · [API](API_DOCUMENTATION.md) · [Acceptance criteria](ACCEPTANCE_CRITERIA.md)
