# Crimson OS technical FAQ

[Quick start](README.md#try-it-locally) · [Architecture](MASTER_ARCHITECTURE.md) · [Terms](GLOSSARY.md)

### What can I run from a clean checkout?

The local example starts the shared workspace and Q’s cockpit. You can submit a sample question, inspect its Markdown brief and match the gate entry to a log. The example runs without a model API key. My personal installation uses additional storage, devices and services.

### Which port should I use?

| Service | Check | Expected result |
| --- | --- | --- |
| Agent Bridge | [Port 8092](http://127.0.0.1:8092/Node_0.md) | The Node 0 Markdown file |
| Q cockpit | [Port 8093](http://127.0.0.1:8093/health) | A live server reports `"ok": true` |
| Both | [Cockpit status](http://127.0.0.1:8093/status) | The `substrate` section reports `"intranet_reachable": true` |

The Windows startup script launches the bridge alone. The PowerShell health check expects the cockpit too. See [startup options](README.md#start-the-bridge-and-cockpit) for the separate Python process and the two-service Compose stack. If the cockpit is up but the bridge check fails, compare `intranet_url` in the status response with the bridge address as seen from the cockpit process.

### Why use Markdown handoffs?

I want to be able to open the assignment and its reply after an agent session ends. The [bridge](Agent_Bridge/) stores files a person can inspect. The cockpit API handles requests. The [build log](Code/epistemic_gate/gate.py) records entries separately. File persistence still depends on storage, permissions and backups.

### What does the epistemic gate check?

The gate records the phase and register of a claim. For example, promotion of a lemma requires a falsification reference, and a symbolic interpretation cannot obtain a root write. The [tests](tests/test_epistemic_gate.py) show the precise rules. A reviewer still has to establish whether the evidence itself is sound.

### How does the proposed L1 geometric cache relate to retrieval?

The design calls for a compact view of all twelve domains and a deeper lookup when details matter. The local cockpit example makes no performance comparison with retrieval systems or vector databases.

### What does RGI mean here?

I use Reality-Guided Intelligence for a design in which the system keeps evidence with the claim and returns unresolved decisions to the operator. The [glossary](GLOSSARY.md) also uses the name Real General Intelligence. The [architecture](MASTER_ARCHITECTURE.md) marks which parts have working implementations.
