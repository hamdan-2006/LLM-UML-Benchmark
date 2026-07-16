# Dataset placement

Expected structure:

```text
benchmark/
├── index/index.csv
└── cases/
    └── CASE001/
        └── UC001/
            ├── diagram.png
            ├── diagram.puml
            ├── metadata.json
            ├── gold.json
            └── task1_gold.json
```

`index.csv` must contain at least: `id`, `diagram_type`, `complexity`, and `path`. The `path` value is relative to the repository root.
