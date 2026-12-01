# OVLAB weighted trace length module

An optional independent metric module. It counts accepted executed actions and
multiplies that count by an explicit positive weight. It measures trace length;
it does not measure task success or policy quality. No model or benchmark
implementation is imported. Generic task aggregation and report presentation
remain OVLAB services.

- Project/distribution: `trace-length` / `ovlab-trace-length` version `1.0.0`.
- Provider: `module:metric:trace-length/weighted-steps`, Metric SDK API `1`.
- Scientific identity: `trace.weighted_length`, method `1.0.0`.
- Result unit: `weighted_control_step`; sample count: accepted action count.
- Required trace field: `executed_actions`. Empty traces are unavailable.
- Config: `module://trace-length/default.yaml`; `multiplier` defaults to `1.0`.
  Booleans, nonnumbers, nonfinite/nonpositive values and unknown keys are rejected.
- SDK dependencies: OVLAB `>=0.2.0,<0.3`. Runtime code uses the public metric
  evaluator contracts; control imports use only the lightweight metric SDK.

The end-to-end Docker pipeline requires the packaged-resource installer added
in OVLAB commit `4aa701795de9c327df7ccf22f8d59e8105d54528` (or a qualified release
containing that fix). Use a framework checkout containing it; the current CI
framework pin includes it. SDK version bounds describe provider compatibility;
they do not identify every feature in an unreleased framework development line.
The project source pin and exact framework commit remain separate identities.

## Register in OVLAB

Start with a configured OVLAB CPU policy/benchmark example (or your own compatible
experiment) and a complete private registry. Run from the OVLAB checkout:

```bash
./ovlab module register /absolute/path/to/ovlab-module-trace-length \
  --registry configs/extensions/cpu-example.json
./ovlab module check trace-length --registry configs/extensions/cpu-example.json
```

For remote registration use a full immutable project commit instead of a branch:

```bash
./ovlab module register https://github.com/kon0327/ovlab-module-trace-length.git \
  --commit FULL_40_CHARACTER_SHA --registry configs/extensions/cpu-example.json
```

Choose one binding per registry. Registration preserves existing conflicting
bindings; local and Git qualification use separate private registries.

Create `configs/metrics/weighted-length.yaml`:

```yaml
extends: module://trace-length/default.yaml
settings:
  multiplier: 2.5
```

Extend the normal metric set in `configs/metrics/with-length.yaml`:

```yaml
extends: module://metrics-standard/metric-set/default.yaml
id: standard-with-weighted-length
metrics:
  weighted-length:
    config: metrics/weighted-length.yaml
    enabled: true
    required: true
```

Select it explicitly in `configs/evaluation/with-length.yaml`:

```yaml
schema_version: "0.1.0"
kind: experiment
extends: plugin://example-benchmark/evaluate.yaml
experiment:
  id: external-trace-length-smoke
components:
  metrics: metrics/with-length.yaml
```

Source the CPU example's generated shell environment to align host/container
roots, select the registry, then build and evaluate:

```bash
source configs/local/cpu-plugin-example.sh
./ovlab plugin build --config configs/evaluation/with-length.yaml
./ovlab eval run configs/evaluation/with-length.yaml --offline --json
./ovlab eval verify RUN
./ovlab report recompute RUN
./ovlab report verify RUN
```

The runtime composes this selected module into immutable evaluation/recompute
images. No run-time pip install is needed. Retain the exact derived images and
module artifacts to replay offline after removing this authoring project.
The bundled standard report consumes recorded metric rows without importing
this module. Changing numerical semantics requires a new metric method version.

## Development and CI

The wheel contains Python modules plus the complete manifest/defaults under
`share/ovlab/extensions/trace-length`. The pinned OVLAB CI gate checks the
installed wheel after deleting its build source, manifest/config and SDK control
compatibility. Twelve own numerical/configuration tests check known values,
units, sample counts, deterministic results and explicit unavailable data.
The CPU workflow uses a full framework commit and pinned dependencies; native
model/GPU qualification remains a separate integration gate.

See the OVLAB developer and module guides linked by the pinned framework
checkout in `.github/workflows/contracts.yaml`. The source was adapted from the
OVLAB metric template; `ORIGIN.md` records that origin without adding a license
grant for code whose upstream project has not declared one.
