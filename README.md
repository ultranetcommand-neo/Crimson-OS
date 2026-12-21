# Crimson OS

**What happens between asking Q for help and getting the work back?**

I’m Matt Gibson. I run Crimson Symphony Media, make music, write books and do independent research. When I sit down to record, I want to spend that hour playing guitar. I’m building Crimson OS so I can ask one question in the morning. **What needs me?**

Q coordinates the work. The design gives me control of the files, the choice of models and the final say over what gets published. This repository opens up the shared workspace, the cockpit API and the rules for recording a result. You can try all three on your own machine.

[Matt’s project directory](https://github.com/ultranetcommand-neo) · [System design](MASTER_ARCHITECTURE.md) · [Research map](SILO_INDEX.md) · [Documentation](https://www.crimsonsymphonymedia.com/crimsonos/)

## Follow a task through the workspace

Suppose I’m preparing for a recording session and ask, “Can I spend $20 on cables?” The public example uses a rule-based finance module. It needs no account data or model API key.

1. The [cockpit](Code/Node_1_Q_Frontend_Orchestrator/cockpit_server.py) accepts the question at `POST /finance/ask`.
2. The [finance module](Code/engines/finance/engine.py) records the question in the build log and writes a brief to [Agent_Bridge](Agent_Bridge/). A gate entry ID connects the two.
3. For this example the answer is **HOLD**. The module lacks account context. The brief explains why and leaves the spending decision with me.

Another handoff is already in the repository. Read [Q’s assignment](Agent_Bridge/Node_1.md), then check [the return channel](Agent_Bridge/Node_1b.md). A simulated reply was retracted. You can see exactly why the assignment stayed open.

## Try it locally

Use a disposable checkout. The example writes an audio-cable question to the bridge and log. Keep the services on a trusted local machine and use fictional inputs. The public cockpit has no authentication.

### Check the saved research first

From the repository root, use Python 3.12 to run this standard-library check.

```sh
python scripts/verify_research_artifacts.py
```

Expect `VERIFY OK: all checks passed`. The script checks the proof file’s presence, a schema field and selected fields in the published experiment, including the negative result. It leaves both services stopped.

### Start the bridge and cockpit

These commands work from the repository root in separate terminals. Use the same Python environment in both. The bridge serves the Markdown files on port **8092**.

```sh
python -m http.server 8092 --bind 127.0.0.1 --directory Agent_Bridge
```

For a **bridge-only** check, open [Node_0.md](http://127.0.0.1:8092/Node_0.md). Expect HTTP 200 and the Node 0 state file. A browser may download it.

Start Q’s cockpit on **8093** in the second terminal. Install the dependencies in a virtual environment.

```sh
python -m pip install -r requirements-dev.txt
python -c "import os, runpy; os.environ['COCKPIT_HOST']='127.0.0.1'; runpy.run_path('Code/Node_1_Q_Frontend_Orchestrator/cockpit_server.py', run_name='__main__')"
```

For the **two-service** check, open [Q’s status](http://127.0.0.1:8093/status). Look for `"role": "Q"` and `"intranet_reachable": true`. This is the **First Ping**. The cockpit fetches the bridge file and reports reachability. A successful fetch says nothing about how recently the file was updated.

### Ask the question

In a third terminal, run this in a Python interpreter.

```python
import json
from urllib.request import Request, urlopen

request = Request(
    "http://127.0.0.1:8093/finance/ask",
    data=json.dumps({"question": "Can I spend $20 on cables?"}).encode(),
    headers={"Content-Type": "application/json"},
)
with urlopen(request, timeout=10) as response:
    brief = json.load(response)
print(brief["summary"])
print(brief["bridge_path"], brief["gate_entry_id"])
```

Open the printed Markdown file and find the same entry ID in [the latest log entries](http://127.0.0.1:8093/build?tail=2). Stop each server with Ctrl+C when finished.

<details>
<summary>Docker, Windows startup and local configuration</summary>

The [Compose file](docker-compose.yml) starts NGINX for the intranet and Python for the cockpit. On an isolated development host, run `docker compose up -d intranet cockpit`. The published ports can be accessible beyond localhost. The cockpit installs Pydantic on startup. Allow it to finish before checking the two URLs above. Use `docker compose down` to stop this stack.

The [Windows startup script](scripts/startup.ps1) starts **only the bridge** in Docker. The [PowerShell health check](scripts/health_check.ps1) tests both ports and fails if the cockpit is down, even though its label says “optional”. Start the cockpit separately before running that check. Use one bridge startup method at a time.

See [.env.example](.env.example) for variable names. The Python server reads environment variables from the process. The Compose file supplies its own container settings.

</details>

## What’s in the public release?

| Part | What you can inspect |
| --- | --- |
| [Agent Bridge](Agent_Bridge/) | Markdown handoffs, including a separate reply file for Q. |
| [Code](Code/) | Node 0 (N.E.O.) backend files, Node 1 (Q) cockpit, the finance example and the [epistemic gate](Code/epistemic_gate/gate.py). |
| [Agent Stack](Agent_Stack/) | Responsibilities for Q, N.E.O. and Node 2 (CMO Edge). Role descriptions include planned work. |
| [Silo](Silo/) | Twelve knowledge domains from the operator to the Logos, plus an archive. The [index](SILO_INDEX.md) explains their scope. |
| [Python package](runtime/crimsonos/README.md) | Protocol examples for routing, typed tokens and an Inspector General demonstration. |

My personal installation also uses my own machines, storage and working records. The public checkout runs a subset of that environment. The [master architecture](MASTER_ARCHITECTURE.md) distinguishes working components from designs and longer-term goals. For example, the proposed L1 geometric cache is a retrieval design. This demo measures no cache latency.

## How the design handles evidence

I call the approach **Reality-Guided Intelligence (RGI)**. The gate records a proposed item as **GAS**, investigation as **LIQUID** and promotion under the applicable rules as **CRYSTAL**. The current code checks specific fields and categories. For example, promoting a lemma requires a reference to a falsification test. A supplied path alone cannot prove the claim. [Inspect the rules](Code/epistemic_gate/gate.py) or [read the tests](tests/test_epistemic_gate.py).

My Christian faith informs the design. [The Logos Invariant](https://github.com/ultranetcommand-neo/logos-invariant) explores Scripture and mathematics. The [concept map](docs/images/logos_invariant_map.jpg) shows those connections. The [geometric argument](Geometric_Unity_Validation/proof.md) and [turbulence experiment](Geometric_Unity_Validation/REPRODUCE.md) have separate tests. In the published turbulence run the candidate did **not** beat the matched random control on the primary ratio metric.

For related engineering work, see [Zero Drift Gate](https://github.com/ultranetcommand-neo/Crimson_OS_Zero_Drift_Gate) for checks before an action and [the information audit](https://github.com/ultranetcommand-neo/zero-drift-information-audit) for reconstructing a history afterward.

## Run the repository checks

In a fresh checkout with a virtual environment, run the checks below from the root. The smoke test, finance test and benchmark write local output files.

```sh
python -m pip install -r requirements-dev.txt -r Geometric_Unity_Validation/requirements.txt
python scripts/verify_research_artifacts.py
python -m pytest -q tests Geometric_Unity_Validation/lean4/tests
python -m compileall -q Code Geometric_Unity_Validation scripts
python Code/epistemic_gate/gate.py
python Geometric_Unity_Validation/benchmark_geometric_constraint.py
```

The numerical test under `lean4/tests` checks matrix dimensions and sparsity in Python. The [Lean draft](Geometric_Unity_Validation/lean4/CanonicalPullback.lean) still contains an open proof. For a fresh remote turbulence run, follow the [separate reproduction guide](Geometric_Unity_Validation/REPRODUCE.md).

[Operator FAQ](FAQ.md) · [Terminology](GLOSSARY.md) · [System manifest](system_manifest.json) · [License](LICENSE)
