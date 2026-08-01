# Bounded Contexts — implementation skeleton

The empty package markers make the canonical context roots and their `domain` and `application` layers importable for structural validation. They intentionally contain no imports, reexports or premature public symbols.

Dependencies point inward: adapters/presentation → application → domain. A context's domain or application layer must not import another context's internals; cross-context integration uses published contracts, events and local ports when later authorized.

Validate the exact marker tree without writing:

```powershell
.venv\Scripts\python.exe -B tools\scaffolding\generate_context_skeleton.py --check
```

Materialize only missing, empty, pre-authorized markers after confirming the required context and layer directories already exist:

```powershell
.venv\Scripts\python.exe -B tools\scaffolding\generate_context_skeleton.py --write
```

This skeleton adds no product behavior, entities, aggregates, use cases, ports or adapters.
