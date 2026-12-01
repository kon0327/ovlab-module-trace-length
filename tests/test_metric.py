"""Numerical/scientific contract; no model, benchmark or OVLAB test imports."""
from types import SimpleNamespace
import pytest
from ovlab_core.contracts import RunId, TaskId, EpisodeId
from ovlab_metrics import MetricEvaluator, MetricRegistry, MetricStatus, config_hash
from ovlab_trace_length.plugin import plugin


def trace(count):
    # The metric consumes action presence/count, not action values or a native
    # simulator. This fixture implements only that public read interface.
    return SimpleNamespace(
        executed_actions=tuple(range(count)), evaluation_signals=(),
        episode_context=SimpleNamespace(run_id=RunId('run'), task_id=TaskId('task'), episode_id=EpisodeId('ep')))


@pytest.mark.parametrize('count,multiplier,expected', [(1, 1, 1), (3, 2.5, 7.5), (5, 0.5, 2.5)])
def test_accepted_action_count_and_config_provenance(count, multiplier, expected):
    runtime = plugin.create_runtime({'multiplier': multiplier})
    evaluator = MetricEvaluator(MetricRegistry((runtime.plugin,)), strict=True)
    results = evaluator.evaluate(trace(count), {plugin.describe().metric_id: runtime.config})
    result, = results
    assert result.status is MetricStatus.AVAILABLE
    assert result.value == expected and result.sample_count == count
    assert result.unit == plugin.describe().unit == 'weighted_control_step'
    assert result.metric_version == plugin.describe().method_version == '1.0.0'
    assert result.metric_config_hash == config_hash(runtime.config)
    assert result.metric_config == {'multiplier': float(multiplier)}
    assert evaluator.evaluate(trace(count), {plugin.describe().metric_id: runtime.config}) == results


def test_empty_trace_is_unavailable():
    runtime = plugin.create_runtime({})
    result, = MetricEvaluator(MetricRegistry((runtime.plugin,)), strict=True).evaluate(trace(0))
    assert result.status is MetricStatus.UNAVAILABLE
    assert result.value is None


@pytest.mark.parametrize('value', [True, 0, -1, float('inf'), float('nan'), '2', 10**1000])
def test_invalid_multiplier_is_rejected(value):
    with pytest.raises(ValueError):
        plugin.normalize_config({'multiplier': value}, 'metric')


def test_unknown_setting_is_rejected():
    with pytest.raises(ValueError):
        plugin.normalize_config({'unknown': 1}, 'metric')
