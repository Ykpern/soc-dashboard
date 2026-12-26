# SOC Dashboard

[![Tests](https://github.com/Ykpern/soc-dashboard/actions/workflows/tests.yml/badge.svg)](https://github.com/Ykpern/soc-dashboard/actions/workflows/tests.yml)

A SOC queue needs to reveal not just incident severity but also how much work is assigned to each reviewer. The repository combines an illustrative incident view and a simple workload model.

## How it works

The renderer produces an HTML incident summary from supplied records. The workflow counts open cases and prioritizes the review queue. The case allocator ignores closed cases and calculates a severity-weighted workload per owner, ordering cases within each queue by their configured weight.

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

## Getting started

**Requirements:** Python 3.12 (CI version). The repository has no third-party package installation step.

```sh
git clone https://github.com/Ykpern/soc-dashboard.git
cd soc-dashboard
```

Run the complete example without starting a server:

```sh
python report_cli.py --input examples/scenario.json --output report.json
```

For the interactive workbench, start the local service:

```sh
python server.py --port 8000
```

Visit <http://127.0.0.1:8000>. The page loads a sample scenario, lets you edit its JSON, sends it to the local workflow and displays the returned report. Use the export feature to save a JSON result.

## Input and sample results

`incidents` supplies ID, severity, summary, state and owner. It is a demonstration queue, not live security data.

| Field | Shape in the fixture |
| --- | --- |
| `incidents` | array (3 items; object) |

The shipped input in `examples/scenario.json` is reproduced below.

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

### What to look for in the report

The values below come from an actual local run of the shipped fixture. Arrays and long objects are summarized where necessary; the full command output contains every field. Timings, random IDs or platform-dependent measurements can vary.

| Result field | Meaning | Sample result |
| --- | --- | --- |
| `total` | Incident count | `3` |
| `engineering_analysis.outstanding` | Unclosed cases | `2` |
| `engineering_analysis.owner_queues` | Prioritized owner workloads | 1 items (see full report) |

The `engineering_analysis` section comes from `case_allocator.py`. It uses the assumptions described in the implementation notes above.

### Experiment

Reassign a sample open case or mark it closed; compare the workload distribution and review queue.

## Repository map

| File or directory | Responsibility |
| --- | --- |
| [`incident_renderer.py`](incident_renderer.py) | Render and summarize queue. |
| [`incident_summary.py`](incident_summary.py) | Parse the current scenario and assemble the primary and independent reports. |
| [`case_allocator.py`](case_allocator.py) | Group severity-weighted workloads. |
| [`examples/scenario.json`](examples/scenario.json) | Reproducible input used by the report and tests. |
| `report_cli.py` | Offline JSON entry point, validation and optional atomic report output. |
| `server.py` | Loopback HTTP API and static workbench assets. |
| `client.py` | Local HTTP client with JSON responses and structured errors. |
| `batch_runner.py` / `examples/batch.json` | Bounded concurrent execution and its runnable input. |
| `dashboard/` | HTML, CSS and JavaScript for the scenario editor and report view. |
| `test_*` | Standalone core tests plus scenario, analysis and integration verification. |
| `.github/workflows/tests.yml` | CI commands for the repository. |

## Local API and batch execution

The service listens on loopback; it is for development rather than public deployment. While the server is running, the Python client can execute the same scenario through HTTP:

```sh
python client.py --port 8000 --input examples/scenario.json --output report.json
```

| Method | Endpoint | Behavior |
| --- | --- | --- |
| `GET` | `/api/info` | Project title and request-size metadata. |
| `GET` | `/api/scenario` | Complete sample scenario. |
| `POST` | `/api/run` | Accept one JSON scenario and return its report. |
| `POST` | `/api/batch` | Accept `{ "items": [...], "workers": 2 }` and return ordered per-scenario results. |

Example of an equivalent request in PowerShell (with the server running):

```powershell
curl.exe -s -H "Content-Type: application/json" --data-binary "@examples/scenario.json" http://127.0.0.1:8000/api/run
```

Run several scenarios locally without HTTP:

```sh
python batch_runner.py examples/batch.json --workers 2
```

Each batch entry includes a unique ID and a scenario object. The batch runner accepts up to sixteen scenarios and four workers, preserves input order, isolates invalid entries and includes a SHA-256 fingerprint of each successful input. No report is written unless an output path is explicitly requested.

## Tests

The scenario and `case_allocator.py` tests check sample-specific behavior, the merged report and preservation of the input. Server and client tests make real loopback HTTP requests; the batch tests cover bounded execution, order and failure isolation.

A regression check from [`test_case_allocator.py`](test_case_allocator.py) pins the following sample expectations (excerpt):

```python
self.assertEqual(report['outstanding'], 2)
self.assertEqual(report['owner_queues'][0]['weight'], 12)
```

Run the same standalone test scripts configured in GitHub Actions:

```sh
python test_incident_renderer.py
python test_incident_summary.py
python test_server.py
python test_case_allocator.py
python test_client.py
python test_batch_runner.py
```

## Scope and trade-offs

The severity weights are illustrative, with no integration to incident response tooling or SLA tracking.
