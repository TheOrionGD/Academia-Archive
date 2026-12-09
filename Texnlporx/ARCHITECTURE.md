# System Architecture — Texnlporx

## Overview

Texnlporx is a local Python package organized around a sequential processor pipeline. `main.py` is an interactive wrapper over `text_insight`; the browser simulation is a separate static page and has no backend connection.

```mermaid
flowchart LR
    classDef entry fill:#F8F6F0,stroke:#C0C0C0,stroke-width:2px,color:#414A4C
    classDef core fill:#414A4C,stroke:#D4AF77,stroke-width:2px,color:#F8F6F0
    classDef output fill:#F8F6F0,stroke:#D4AF77,stroke-width:2px,color:#414A4C
    Caller["Python caller / CLI input"]:::entry --> Public["text_insight.analyze_text / analyze_file"]:::core
    Public --> Pipeline["NLPPipeline.run"]:::core
    Pipeline --> Processors["Ordered processors share context and update AnalysisResult"]:::core
    Processors --> Result["AnalysisResult / to_dict()"]:::output
    Result --> Caller
    File["TXT / CSV / JSON / PDF"]:::entry --> Loader["FileLoader"]:::core --> Public
    Browser["web_gui static simulation"]:::entry -. "no package/API connection" .-> Mock["hard-coded sample output"]:::output
```

## Modules and responsibilities

- `text_insight/__init__.py`: exports models, config, pipeline, loader, exceptions, and the two convenience functions.
- `config.py` and `models.py`: define `NLPConfig` and dataclasses for analysis output.
- `core/processor.py`: abstract processor contract; processors update a shared context and `AnalysisResult`.
- `core/pipeline.py`: creates the default sequence, validates string input, optionally returns cached results, and wraps processor exceptions as `ProcessorError`.
- `processors/`: cleaning, syntax splitting, tokenization/morphology/POS/n-grams, NER, sentiment, keyword extraction, readability, topic extraction, summarization, and statistics.
- `utils/file_loader.py`: converts supported file input to text before analysis. `utils/cache.py`: process-local, lock-protected LRU cache. `utils/nltk_helper.py`: checks/requests NLTK resources.
- `main.py`: prompts for one text string and displays selected fields. `web_gui/`: independent browser simulation.

The default processor order is cleaning, syntax, tokenization, NER, sentiment, keywords, readability, topics, summarization, then statistics. The later processors can use data written to the shared context/result by earlier processors.

## Request and data flow

```mermaid
%%{init: {'theme':'base','themeVariables':{'primaryColor':'#F8F6F0','primaryTextColor':'#414A4C','primaryBorderColor':'#C0C0C0','lineColor':'#D4AF77','secondaryColor':'#414A4C','tertiaryColor':'#F8F6F0','actorBkg':'#F8F6F0','actorBorder':'#C0C0C0','actorTextColor':'#414A4C','actorLineColor':'#D4AF77','signalColor':'#414A4C','signalTextColor':'#414A4C'}}}%%
sequenceDiagram
    participant U as Caller
    participant API as analyze_text / analyze_file
    participant L as FileLoader
    participant P as NLPPipeline
    participant X as Processors
    participant R as AnalysisResult
    U->>API: text/config or file path/config
    opt analyze_file
        API->>L: load(path, text_column)
        L-->>API: text string
    end
    API->>P: run(text)
    P->>P: optional in-memory cache lookup
    alt cached result exists
        P-->>API: cached AnalysisResult
    else cache miss or disabled
        P->>R: initialize result and shared context
        loop configured processor order
            P->>X: process(text, context, result)
            X->>R: update result fields
        end
        opt cache enabled
            P->>P: store result
        end
        P-->>API: AnalysisResult
    end
    API-->>U: result object
```

`analyze_file` first calls the loader and then follows the same string pipeline. A processor exception is logged and re-raised as `ProcessorError`. If enabled, caching keys by the original input text and returns the cached object itself. No auth or authorization flow exists.

## Deployment and architecture limits

No server, API routes, database, deployment manifest, container, or inter-service communications were found. No authentication, persistent storage, user roles, or production deployment topology is implemented. NLTK helper code can request data downloads at runtime; this is a network dependency. Cache entries live only in process memory.

Related: [README](README.md) · [Technology stack](TECH_STACK.md) · [Database scope](DATABASE_SCHEMA.md) · [API](API_DOCUMENTATION.md) · [User flows](USER_FLOW.md)
