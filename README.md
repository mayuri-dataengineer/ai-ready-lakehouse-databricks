# AI-Ready Lakehouse on Databricks

I built this small project to show how I think about a lakehouse.

The problem is simple. Claims data comes in every day. Some rows are
duplicates. Some rows are missing a member id. Some amounts are wrong.
If we push all of that straight into a dashboard or an AI tool, the
answer will look clean and still be wrong.

So I split the work into three layers:

```mermaid
flowchart LR
    A[Source files] --> B[Bronze<br/>raw, as received]
    B --> C[Silver<br/>clean + deduplicated]
    B --> Q[Quarantine<br/>bad rows with reason]
    C --> D[Gold<br/>one trusted table]
    D --> E[Power BI / AI]
    U[Unity Catalog<br/>access + lineage] -.-> B
    U -.-> C
    U -.-> D
```

What I care about most:

- Bad rows are not dropped quietly. They go to quarantine with a reason.
- Every source row is counted. Source = Silver + quarantine. Nothing disappears.
- Gold is the only table dashboards and AI should read.
- Unity Catalog controls who can see which layer.

## Code
- `src/databricks_pipeline.py` — the PySpark pipeline (Bronze, Silver, Gold)
- `src/quality_checks.py` — checks I can test anywhere, no cluster needed
- `sql/unity_catalog_setup.sql` — catalog, schemas, and grants
- `tests/` — unit tests for the quality logic

## Run the tests
```bash
pip install pytest
python -m pytest tests -q
```

This is sample data only. No client code, no client data.
