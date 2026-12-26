# SOC Dashboard

A SOC queue needs to reveal not just incident severity but also how much work is assigned to each reviewer. The repository combines an illustrative incident view and a simple workload model.

[![Tests](https://github.com/Ykpern/soc-dashboard/actions/workflows/tests.yml/badge.svg)](https://github.com/Ykpern/soc-dashboard/actions/workflows/tests.yml)

## Run the application

**Runtime:** Python 3.12; no external Python packages required.

```sh
git clone https://github.com/Ykpern/soc-dashboard.git
cd soc-dashboard
python report_cli.py --input examples/scenario.json --output report.json
```

The report prints UTF-8 JSON; `--output` also saves it.

## What is left in the queue?

The sample contains a closed low-priority record and two open records with high and critical severity. The outstanding queue has two cases assigned to `b`, with weights four and eight in the synthetic allocation model.

- Incident count: `3` (`total`)
- Unclosed cases: `2` (`engineering_analysis.outstanding`)
- Prioritized owner workloads: 1 item (see full report) (`engineering_analysis.owner_queues`)

Input from [`examples/scenario.json`](examples/scenario.json):

```json
{
  "incidents": [
    {
      "id": "1",
      "severity": "low",
      "summary": "demo",
      "state": "closed",
      "owner": "a"
    },
    {
      "id": "2",
      "severity": "high",
      "summary": "<input>",
      "state": "open",
      "owner": "b"
    },
    {
      "id": "3",
      "severity": "critical",
      "summary": "test",
      "state": "open",
      "owner": "b"
    }
  ]
}
```

`incidents` supplies ID, severity, summary, state and owner. It is a demonstration queue, not live security data.

## Try it yourself

Reassign a sample open case or mark it closed; compare the workload distribution and review queue.

## Separate review ordering from incident rendering

The renderer produces an HTML incident summary from supplied records. The workflow counts open cases and prioritizes the review queue. The case allocator ignores closed cases and calculates a severity-weighted workload per owner, ordering cases within each queue by their configured weight.

A closed record remains useful in the displayed history but should not contribute to open workload. The weighting is a transparent demonstration heuristic, not a prediction of incident impact.

### Severity-weighted reviewer workload

The case allocator includes open cases in owner queues, orders them by illustrative severity weight and accounts for closed cases separately.

```mermaid
flowchart TD
    A["Incident records"] --> B{"Case is closed?"}
    B -->|Yes| C["Increment closed count"]
    B -->|No| D["Resolve owner or unassigned"]
    D --> E["Map severity to configured weight"]
    E --> F["Append case and add owner workload"]
    C --> G{"More incidents?"}
    F --> G
    G -->|Yes| B
    G -->|No| H["Sort each owner's cases by weight and ID"]
    H --> I["Rank owners by aggregate weight"]
    I --> J["Open workload and closed-case report"]
```

## Implementation entry points

- [`incident_renderer.py`](incident_renderer.py) — Render and summarize queue. Code: `render`.
- [`incident_summary.py`](incident_summary.py) — Case review inventory (scenario orchestration). Code: `base_run`, `run`.
- [`case_allocator.py`](case_allocator.py) — Group severity-weighted workloads. Code: `analyze`.

<details>
<summary>Open the local workbench — optional local interfaces</summary>

[`server.py`](server.py) and [`dashboard/`](dashboard/) provide the local editor:

```sh
python server.py --port 8000
```

Open <http://127.0.0.1:8000>; edit, run and export JSON.

In another terminal, run the [client](client.py) or [batch runner](batch_runner.py):

```sh
python client.py --port 8000 --input examples/scenario.json --output report.json
python batch_runner.py examples/batch.json --workers 2
```

- Read: `GET /api/info`, `GET /api/scenario`
- Execute: `POST /api/run`, `POST /api/batch` (body: `{"items": [...], "workers": 2}`). POST request bodies are limited to 256 KiB, with a five-second socket read timeout.
- Batch: ID + scenario per entry; 16 items, 4 workers maximum. Ordered results, isolated failures, successful-input SHA-256 fingerprints.

Raw HTTP request in PowerShell:

```powershell
curl.exe -s -H "Content-Type: application/json" --data-binary "@examples/scenario.json" http://127.0.0.1:8000/api/run
```

These interfaces bind to loopback for local experimentation.

</details>

## What this prototype does not provide

The severity weights are illustrative, with no integration to incident response tooling or SLA tracking.

## Automated checks

Commands in [GitHub Actions](.github/workflows/tests.yml):

```sh
python test_incident_renderer.py
python test_incident_summary.py
python test_server.py
python test_case_allocator.py
python test_client.py
python test_batch_runner.py
```

[`test_case_allocator.py`](test_case_allocator.py) checks the sample invariants, including:

```python
self.assertEqual(report['outstanding'], 2)
self.assertEqual(report['owner_queues'][0]['weight'], 12)
```
