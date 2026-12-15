"""Offline contracts for the experiment runners. No providers or real predictions."""

import hashlib
import json
import sys
from pathlib import Path
from unittest.mock import Mock

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "experiments/scripts"))
import _common as common
import arm_manifest
import e2_scoped_generation as generation
import e2_scoped_scoring as e2
import run_experiment as runner


def test_reranker_keeps_sentence_owners_across_empty_rows_and_batches(monkeypatch):
    monkeypatch.setattr(common, "embed_all", lambda texts: np.ones((len(texts), 1)))
    ce = Mock()
    ce.predict.side_effect = lambda pairs: [float(s[:-1]) for s, _ in pairs]
    monkeypatch.setattr(common, "cross_encoder", lambda: ce)
    rows = [("", "unused")] + [(f"{i}.", "source") for i in range(1025)]
    scores = common.sentence_scores(rows)
    assert scores[0] == []
    assert scores[1:] == [[(1.0, float(i))] for i in range(1025)]
    assert ce.predict.call_args.args[0] == [("1024.", "source")]


@pytest.fixture
def frozen(tmp_path, monkeypatch):
    freeze = {
        "git": {"commit": "local"},
        "seed": 42,
        "configs": {},
        "generator_weights": [{"sha256": "mock"}],
        "prompts": [{"present": True}],
        "onnx_weights": [{"present": True}],
    }
    monkeypatch.setattr(arm_manifest, "build_manifest", lambda **kwargs: freeze)
    dataset = tmp_path / "items.json"
    dataset.write_text(json.dumps([{"qa_pairs": [{"short_answers": ["ok"]}]}] * 2))

    def build(arm="B2"):
        return arm_manifest.make_manifest(
            arm, runner.preset_env(arm), [0, 1], [dataset], 42, "test", tmp_path
        )

    return build


def prediction(i, arm="B2"):
    return {
        "sample_idx": i,
        "status": "completed",
        "answer": "ok",
        "claims": [],
        "served_contexts": ["ok"],
        "config_snapshot": {
            "llm_provider": "mlx",
            "llm_model": "test",
            "reranker_enabled": True,
            "temporal_filter_enabled": True,
            "verification_enabled": arm != "B2",
            "max_recovery_attempts": 0 if arm == "B2" else 2,
        },
    }


def test_asqa_draw_excludes_pilot_and_pins_source(tmp_path, monkeypatch):
    source = tmp_path / "data.json"
    source.write_text("source")
    pilot = generation.asqa_indices(source, 948, 120)
    plan = tmp_path / "draw.json"
    plan.write_text(
        json.dumps(
            {
                "ASQA": {
                    "population": 948,
                    "sha256": arm_manifest.sha256_file(source),
                    "excluded": pilot,
                    "indices": list(range(400)),
                }
            }
        )
    )
    monkeypatch.setattr(generation, "APPROVED_SAMPLE", plan)
    monkeypatch.setattr(generation, "APPROVED_SHA256", arm_manifest.sha256_file(plan))
    draw = generation.asqa_indices(source, 948, 300)
    assert len(set(draw)) == 300 and set(draw).isdisjoint(pilot)
    with pytest.raises(ValueError, match="approved ASQA indices"):
        generation.asqa_indices(source, 948, 400)
    source.write_text("drift")
    with pytest.raises(ValueError, match="ASQA source"):
        generation.asqa_indices(source, 948, 300)
    plan.write_text("{}")
    with pytest.raises(ValueError, match="sample file changed"):
        generation.asqa_indices(source, 948, 300)


def test_distinct_mlx_verifier_freeze_and_runtime(frozen, tmp_path, monkeypatch):
    monkeypatch.setattr(arm_manifest, "mlx_snapshot", lambda _: tmp_path / "rev")
    shard = {"path": "model.safetensors", "sha256": "mock"}
    monkeypatch.setattr(arm_manifest, "generator_files", lambda _: [shard])
    args = ("T-Full-local", runner.preset_env("T-Full-local"), [0], [], 42, "test")
    with pytest.raises(ValueError, match="distinct"):
        arm_manifest.make_manifest(*args, verifier="test")
    with pytest.raises(ValueError, match="shares weights"):
        arm_manifest.make_manifest(*args, verifier="alias")
    shard["sha256"] = "different"
    stamp = arm_manifest.make_manifest(*args, verifier="other")
    snap = prediction(0, "T-Full-local")["config_snapshot"]
    for model in ("test", "unexpected", None):
        snap.update(verification_model=model, verification_provider="mlx")
        with pytest.raises(ValueError, match="verifier snapshot"):
            arm_manifest.check_snapshot(stamp, snap)
    snap["verification_model"] = "other"
    arm_manifest.check_snapshot(stamp, snap)
    assert stamp["freeze"]["verifier"]["revision"] == "rev"


def test_dataset_coverage_requires_both_limits_and_complete_pairs():
    def arm(n):
        return [
            {"sample_idx": i, "status": "completed" if i < n else "abstained"} for i in range(400)
        ]

    ids = list(range(400))
    assert e2.coverage_check(arm(340), arm(320)[::-1], ids)["coverage_passed"]
    assert not e2.coverage_check(arm(319), arm(319), ids)["coverage_passed"]
    assert not e2.coverage_check(arm(341), arm(320), ids)["coverage_passed"]
    for bad in (
        arm(400)[:-1],
        [*arm(400)[:-1], arm(1)[0]],
        [*arm(400)[:-1], {"sample_idx": 399, "status": "failed"}],
    ):
        with pytest.raises(ValueError):
            e2.coverage_check(arm(400), bad, ids)
    with pytest.raises(ValueError, match="400-question"):
        e2.coverage_check([], [], list(range(800)))


def test_asqa_proxy_cannot_score_eli5_as_zero():
    with pytest.raises(ValueError, match="qa_pairs"):
        e2.score_arm([prediction(0)], {0: {"claims": ["reference"]}}, Mock())


def test_e2_stream_keeps_selected_rows_and_checks_population(tmp_path):
    import e2_scoped_preparation as prep

    rows = [{"docs": [{"text": "},\\n"}, {"text": str(i)}]} for i in range(4)]
    src = tmp_path / "sample.json"
    src.write_text(json.dumps(rows, indent=4))
    assert list(prep._selected_rows(src, [1, 3], 4)) == [(1, rows[1]), (3, rows[3])]
    with pytest.raises(ValueError, match="population"):
        list(prep._selected_rows(src, [1], 5))


def test_four_arm_export_checks_inputs_and_citations(tmp_path, monkeypatch):
    import e2_scoped_preparation as prep

    ids = list(range(400))
    inputs = [{"sample_idx": i, "question": f"q{i}", "document_sha256": str(i)} for i in ids]
    refs = [{"question": r["question"], "claims": ["gold"]} for r in inputs]
    arms = {}
    for arm in prep.ARMS:
        stamp = {
            "env": runner.preset_env(arm),
            "expected_ids": ids,
            "inputs": {prep.APPROVED_SAMPLE.name: prep.APPROVED_SHA256},
            "freeze": {"verifier": {"model": "other"}},
        }
        (tmp_path / f"{arm}-records.manifest.json").write_text(json.dumps(stamp))
        arms[arm] = [
            {
                **item,
                "analysis_id": f"{arm}-{i}",
                "kb_id": f"kb{i}",
                "status": "completed" if i < 320 else "abstained",
                "answer": "test [Segment 1]" if i < 320 else "unable to answer",
                "segment_provenance": [{"segment": 1, "text": "test"}],
            }
            for i, item in enumerate(inputs)
        ]
    monkeypatch.setattr(prep, "read_arms", lambda *args: (arms, "T-Full"))
    args = (tmp_path, tmp_path / "source", inputs, refs, tmp_path)
    first = arms["B1"][0]
    first["answer"] = "test [2]"
    with pytest.raises(ValueError, match="invalid citation"):
        prep.check_records(*args)
    first["answer"] = "test [Segment 1]"
    first["document_sha256"] = "wrong"
    with pytest.raises(ValueError, match="input mismatch"):
        prep.check_records(*args)
    first["document_sha256"] = "0"
    assert prep.check_records(*args)["coverage_passed"]
    rows = json.loads((tmp_path / "T-Full-delivered.json").read_bytes())["data"]
    assert len(rows) == 320 and rows[0]["claims"] == ["gold"] and rows[0]["output"] == "test [1]"


def test_interrupted_resume_and_digest(tmp_path, frozen):
    out = tmp_path / "test.jsonl"
    manifest = out.with_suffix(".manifest.json")

    def stop(i):
        if i == 1:
            raise KeyboardInterrupt
        return prediction(i)

    with pytest.raises(KeyboardInterrupt):
        arm_manifest.run_scoped(out, frozen(), "sample_idx", stop)
    partial = json.loads(manifest.read_text())
    assert partial["actual_n"] == 1 and partial["missing_ids"] == [1] and not partial["complete"]
    with pytest.raises(ValueError, match="incomplete"):
        arm_manifest.read_arms([f"B2={out}"], "sample_idx")
    with pytest.raises(ValueError, match="Resume mismatch"):
        arm_manifest.run_scoped(out, frozen("T-Full-local"), "sample_idx", prediction)
    resume = Mock(side_effect=prediction)
    assert arm_manifest.run_scoped(out, frozen(), "sample_idx", resume) == 0
    resume.assert_called_once_with(1)
    assert json.loads(manifest.read_text())["complete"]
    out.write_text(out.read_text() + "\n")
    with pytest.raises(ValueError, match="digest"):
        arm_manifest.run_scoped(out, frozen(), "sample_idx", prediction)


def test_failed_rows_and_legacy_records_block_scoring(tmp_path, frozen):
    out = tmp_path / "arm.jsonl"
    out.write_text("historical")
    with pytest.raises(ValueError, match="Unpaired"):
        arm_manifest.run_scoped(out, frozen(), "sample_idx", prediction)
    assert out.read_text() == "historical"
    new = tmp_path / "fresh.jsonl"
    assert (
        arm_manifest.run_scoped(
            new, frozen(), "sample_idx", lambda i: {"sample_idx": i, "error": "ingestion failed"}
        )
        == 2
    )
    assert not json.loads(new.with_suffix(".manifest.json").read_text())["complete"]
    with pytest.raises(ValueError, match="Duplicate"):
        arm_manifest.progress(frozen(), [prediction(0), prediction(0)], "sample_idx")
    with pytest.raises(ValueError, match="Server arm mismatch"):
        arm_manifest.check_snapshot(frozen(), prediction(0, "T-Full-local")["config_snapshot"])


def test_provider_drift_blocks_paired_scoring(tmp_path, frozen):
    specs = []
    for arm, provider in (("B2", "CPUExecutionProvider"), ("T-Full-local", "auto")):
        path = tmp_path / f"{arm}.jsonl"
        specs.append(f"{arm}={path}")

        def run(i, arm=arm, provider=provider):
            row = prediction(i, arm)
            row["config_snapshot"]["onnx_requested_providers"] = [provider]
            row["config_snapshot"]["fused_decompose_verify"] = False
            return row

        assert arm_manifest.run_scoped(path, frozen(arm), "sample_idx", run) == 0
    with pytest.raises(ValueError, match="frozen sample"):
        arm_manifest.read_arms(specs, "sample_idx")


def test_scoped_contrast_and_holm(tmp_path, frozen, monkeypatch):
    out = tmp_path / "summary.json"
    argv = [
        "score",
        "--alce-data",
        str(tmp_path / "items.json"),
        "--out",
        str(out),
        "--holm-family",
        "synthetic",
    ]
    for arm in ("B2", "T-Full-local"):
        path = tmp_path / f"{arm}.jsonl"
        assert (
            arm_manifest.run_scoped(
                path, frozen(arm), "sample_idx", lambda i, a=arm: prediction(i, a)
            )
            == 0
        )
        argv.extend(["--record", f"{arm}={path}"])
    monkeypatch.setattr(sys, "argv", argv)
    monkeypatch.setattr(e2, "mean_max_cosine", lambda *_: 0.5)
    assert e2.main() == 0
    tests = json.loads(out.with_suffix(".holm.json").read_text())["tests"]
    assert len(tests) == 2 and all(k.startswith("T-Full-local minus B2") for k in tests)
    assert all(t["adjusted_p"] == 1 and not t["reject"] for t in tests.values())
    with pytest.raises(FileExistsError):
        e2.main()


def test_sample_and_holm_family(tmp_path):
    draw = arm_manifest.sample_indices(50, 10, 42)
    assert len(set(draw)) == 10 and draw == arm_manifest.sample_indices(50, 10, 42)
    assert draw != arm_manifest.sample_indices(50, 10, 43)
    sample = {
        "comparisons": {k: {"p_value": p} for k, p in zip("abc", [0.04, 0.005, 0.03], strict=True)}
    }
    common.write_summary(sample, tmp_path / "summary.json", "synthetic")
    tests = json.loads((tmp_path / "summary.holm.json").read_text())["tests"]
    assert [tests[k]["adjusted_p"] for k in "abc"] == pytest.approx([0.06, 0.015, 0.06])


def test_fixture_wrapper_respects_child_exit_and_separator(tmp_path, frozen, monkeypatch):
    dataset = tmp_path / "fixtures.jsonl"
    dataset.write_text('{"id":"q1"}\n')
    out = tmp_path / "arm"
    for k, v in runner.preset_env("B2").items():
        monkeypatch.setenv(k, v)

    def child(cmd, check):
        assert "--" not in cmd
        (out / "B2_test.json").write_text(
            json.dumps(
                {
                    "config_name": "B2",
                    "queries": [{"query_id": "q1", "status": "completed"}],
                    "server_config_versions_seen": ["1"],
                }
            )
        )
        return Mock(returncode=2)

    monkeypatch.setattr(runner.subprocess, "run", child)
    args = [
        "--arm",
        "B2",
        "--out-dir",
        str(out),
        "--generator-weights",
        str(dataset),
        "--",
        "--dataset",
        str(dataset),
        "--llm-model",
        "test",
        "--token",
        "fixture-jwt-placeholder",
    ]
    assert runner.main(args) == 2
    text = (out / "arm-manifest.json").read_text()
    assert "fixture-jwt-placeholder" not in text and not json.loads(text)["complete"]


def test_reuse_kb_beyond_first_page(monkeypatch):
    import scoped_live

    api = Mock(
        side_effect=[[{"name": str(i)} for i in range(500)], [{"name": "target", "id": "kb"}]]
    )
    monkeypatch.setattr(scoped_live, "call", api)
    assert scoped_live.find_or_create_kb("token", "target", "") == "kb"
    assert "skip=500" in api.call_args.args[1]


@pytest.mark.parametrize("after_upload", [False, True])
def test_scoped_ingestion_requires_exactly_one_matching_indexed_document(monkeypatch, after_upload):
    import scoped_live

    doc = {
        "id": "doc",
        "knowledge_base_id": "kb",
        "filename": "note.txt",
        "ingestion_status": "completed",
        "chunk_count": 1,
        "content_hash": hashlib.sha256(b"x").hexdigest(),
    }
    for docs in (
        [doc],
        [doc, doc],
        [doc | {"filename": "other.txt"}],
        [doc | {"content_hash": "wrong"}],
        [doc | {"chunk_count": 0}],
        [doc | {"ingestion_status": "degraded"}],
        [doc | {"knowledge_base_id": "other"}],
    ):
        api = Mock(side_effect=[[], {"id": "doc"}, docs] if after_upload else [docs])
        monkeypatch.setattr(scoped_live, "call", api)
        assert scoped_live.ensure_ingested("token", "kb", "note.txt", b"x", 5) == (docs == [doc])
        assert api.call_count == (3 if after_upload else 1)


def test_scoped_verifier_and_e4_citation_rules(monkeypatch):
    import e4_wikicontradict_live as e4
    import scoped_live

    monkeypatch.delenv("MLX_VERIFICATION_MODEL", raising=False)
    with pytest.raises(ValueError, match="MLX_VERIFICATION_MODEL"):
        scoped_live.mlx_verifier(runner.preset_env("T-Full"))
    monkeypatch.setenv("MLX_VERIFICATION_MODEL", " other ")
    assert scoped_live.mlx_verifier(runner.preset_env("T-Full")) == "other"
    assert not e4.present("2", "3 [Segment 2] [2]")
    assert e4.present("2", "There are 2 [Segment 1].")


@pytest.mark.parametrize("phase", ["e2", "e3", "e4"])
def test_scoped_cli_with_mock_api(tmp_path, monkeypatch, frozen, phase):
    import e2_scoped_generation
    import e3_scoped_generation
    import e4_wikicontradict_live
    import scoped_live

    modules = {"e2": e2_scoped_generation, "e3": e3_scoped_generation, "e4": e4_wikicontradict_live}
    cli = modules[phase]
    for folder in ("alce", "ragtruth", "wikicontradict"):
        (tmp_path / folder).mkdir()
    (tmp_path / "alce/asqa_eval_gtr_top100.json").write_text(
        '[{"question":"q","docs":[{"text":"x"}]}]'
    )
    (tmp_path / "ragtruth/source_info.jsonl").write_text(
        '{"source_id":"1","task_type":"QA","source_info":{"passages":"x","question":"q"}}'
    )
    (tmp_path / "ragtruth/response.jsonl").write_text('{"source_id":"1","split":"test"}')
    (tmp_path / "wikicontradict/WikiContradict_dataset_v1_rag_qa.csv").write_text(
        "question_ID,question,contradictType,merged_context,answer1,answer2\n1,q,explicit,x,a,b\n"
    )
    creds = tmp_path / "credentials"
    creds.write_text('{"token":"fake"}')
    output = tmp_path / "test.jsonl"
    args = ["generate", str(creds)]
    if phase != "e4":
        args.append("B2")
    for name, value in runner.preset_env("B2").items():
        monkeypatch.setenv(name, value)
    monkeypatch.delenv("MLX_VERIFICATION_MODEL", raising=False)
    monkeypatch.setattr(cli, "DATA", tmp_path)
    monkeypatch.setattr(cli, "mlx_model", lambda: "test")
    monkeypatch.setattr(arm_manifest, "mlx_snapshot", lambda _: tmp_path)
    flags = ["--arm", "B2"] if phase == "e4" else []
    monkeypatch.setattr(sys, "argv", [*args, "1", str(output), *flags])
    api = Mock(
        side_effect=[
            [],
            {"id": "kb"},
            [],
            {"id": "doc"},
            [
                {
                    "id": "doc",
                    "knowledge_base_id": "kb",
                    "ingestion_status": "completed",
                    "filename": {"e2": "docs.txt", "e3": "source.txt", "e4": "merged.txt"}[phase],
                    "chunk_count": 1,
                    "content_hash": hashlib.sha256(
                        b"## DOC 1\n\nx" if phase == "e2" else b"x"
                    ).hexdigest(),
                }
            ],
            {"id": "analysis"},
            {"status": "completed"},
            {"analysis": prediction(0), "segment_provenance": [{"text": "x"}]},
        ]
    )
    monkeypatch.setattr(scoped_live, "call", api)
    assert cli.main() == 0
    row = json.loads(output.read_text())
    assert row["served_contexts"] == ["x"] and row["arm"] == "B2"
    assert json.loads(output.with_suffix(".manifest.json").read_text())["complete"]
    assert cli.main() == 0
    assert api.call_count == 8


def test_seeded_detector_wont_overwrite_and_cache_isolated(tmp_path, monkeypatch):
    monkeypatch.setattr(
        sys, "argv", ["detector", "--seed", "9", "--out-dir", str(tmp_path / "new")]
    )
    rows, _, meta = common.detector_sample(list(range(30)), 5, "synthetic")
    assert rows == meta["sample_indices"] and meta["seed"] == 9
    with pytest.raises(FileExistsError):
        common.detector_sample(list(range(30)), 5, "synthetic")
    monkeypatch.setattr(common, "_CACHE", tmp_path)
    compute = Mock(return_value=np.ones((1, 1)))
    for model in ("one", "one", "two"):
        monkeypatch.setattr(common, "_embedding_identity", lambda model=model: model)
        common._cached(["text"], "doc", compute)
    assert compute.call_count == 2


def test_recovery_fixture_pairing_and_provenance(tmp_path):
    import e6_recovery_scoring as scoring

    gold = list(map(json.loads, scoring.DATASET.read_text().splitlines()))
    ids = [r["id"] for r in gold]
    for cap, arm in enumerate(scoring.ARMS):
        folder = tmp_path / arm
        folder.mkdir()
        rows = []
        for i, item in enumerate(gold):
            expected = item["expected_outcome"]
            opposite = "abstained" if expected == "completed" else "completed"
            rows.append(
                {
                    "query_id": item["id"],
                    "status": opposite if i < cap else expected,
                    "expected_outcome": expected,
                    "outcome_match": i >= cap,
                    "observed_terminal_ms": 10 + cap,
                }
            )
        path = folder / f"{arm}_test.json"
        path.write_text(
            json.dumps(
                {
                    "queries": rows,
                    "kb_id": "same",
                    "top_k": 3,
                    "config_name": arm,
                    "server_config_versions_seen": ["1.31"],
                }
            )
        )
        manifest = {
            "arm": arm,
            "env": runner.preset_env(arm),
            "exit_code": 0,
            "shell_env_matched": True,
            "inputs": {scoring.DATASET.name: arm_manifest.sha256_file(scoring.DATASET)},
            "expected_ids": ids,
            "expected_n": 27,
            "actual_n": 27,
            "complete": True,
            "records_sha256": arm_manifest.sha256_file(path),
            "model": "test",
            "provider": "mlx",
            "server_config_versions_seen": ["1.31"],
            "freeze": {"configs": {"summary": {"config_version": "1.31"}}},
        }
        stamp = folder / "arm-manifest.json"
        stamp.write_text(json.dumps(manifest))

    summary = scoring.summarize(scoring.read_fixture(tmp_path))
    contrast = summary["comparisons"]["T-Full minus T-no-recovery"]
    assert contrast["match_delta"] == pytest.approx(-2 / 27)
    assert contrast["cohens_h"] < 0 and contrast["p_value"] == 0.5
    assert contrast["terminal_delta_ci95_ms"] == [2, 2]
    common.write_summary(summary, tmp_path / "pilot.json", "synthetic")
    assert len(json.loads((tmp_path / "pilot.holm.json").read_text())["tests"]) == 3

    manifest["env"]["FUSED_DECOMPOSE_VERIFY"] = "0"
    stamp.write_text(json.dumps(manifest))
    with pytest.raises(ValueError, match="Invalid fixture"):
        scoring.read_fixture(tmp_path)
    manifest["env"]["FUSED_DECOMPOSE_VERIFY"] = "1"
    manifest["freeze"]["configs"]["extra"] = "drift"
    stamp.write_text(json.dumps(manifest))
    with pytest.raises(ValueError, match="differ"):
        scoring.read_fixture(tmp_path)
    path.write_text("{}")
    with pytest.raises(ValueError, match="changed"):
        scoring.read_fixture(tmp_path)
