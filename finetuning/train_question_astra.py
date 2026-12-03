"""Train and verify an Astra export for the offline question entry point."""

import argparse
import random
from pathlib import Path

from smoke_test import (AutoTokenizer, attach_saved_adapter, check_reloaded_weights,
                        digest, encode_example, free_cuda, load_base, read_json, torch, write_json)
from train_and_evaluate import EPOCHS, log_failure, read_records, train_method


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model-dir", type=Path, required=True)
    parser.add_argument("--dataset-dir", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--train-sha256", required=True)
    parser.add_argument("--manifest-sha256", required=True)
    args = parser.parse_args()
    args.seed = 20261202
    args.loss_chunk_size = 256
    report_file = args.output_dir / "run-report.json"
    report = {"status": "running", "stage": "prepare", "model_dir": str(args.model_dir),
              "training": {}, "seed": args.seed}
    try:
        print("Astra phase: prepare", flush=True)
        if not torch.cuda.is_available() or not torch.cuda.is_bf16_supported():
            raise RuntimeError("The existing Astra trainer requires CUDA with BF16 support")
        torch.cuda.set_device(0)
        paths = {name: args.dataset_dir / name for name in ("train.jsonl", "split-manifest.json")}
        expected = {"train.jsonl": args.train_sha256, "split-manifest.json": args.manifest_sha256}
        actual = {name: digest(path) for name, path in paths.items()}
        if actual != expected:
            raise ValueError("Training split changed after question preflight")
        manifest = read_json(paths["split-manifest.json"])
        report["dataset"] = {"source": manifest["source"], "batch": manifest["source_batch"],
                             "paths_and_sha256": {name: {"path": str(path), "sha256": actual[name]}
                                                  for name, path in paths.items()}}
        tokenizer = AutoTokenizer.from_pretrained(args.model_dir, local_files_only=True, trust_remote_code=False)
        examples = [encode_example(tokenizer, row) for row in read_records(args.dataset_dir, "train", manifest)]
        if not examples or any(example.stats()["supervised_tokens"] < 1 for example in examples):
            raise ValueError("Astra needs nonempty training data with supervised answer tokens")
        calibration = sorted(examples, key=lambda row: (len(row.input_ids), row.record["record_id"]))[:8]
        rng = random.Random(args.seed)
        orders = [rng.sample(examples, len(examples)) for _ in range(EPOCHS)]
        report["epoch_record_ids"] = [[example.record["record_id"] for example in order] for order in orders]
        report["stage"] = "astra_training"
        print("Astra phase: train", flush=True)
        train_method("astra", args, orders, calibration, report, report_file)
        astra = report["training"]["astra"]
        if astra["status"] != "succeeded":
            raise RuntimeError(f"Existing Astra trainer failed at {astra.get('stage', 'training')}; see training.astra")
        report["stage"] = "adapter_reload"
        print("Astra phase: reload", flush=True)
        adapter = Path(astra["adapter_path"])
        model = attach_saved_adapter(load_base(args.model_dir), adapter)
        astra["verified_reloaded_tensors"] = check_reloaded_weights(model, adapter)
        del model
        free_cuda()
        if {name: digest(path) for name, path in paths.items()} != expected:
            raise ValueError("Training input changed while the adapter was being trained")
        report.update(status="succeeded", stage="complete")
    except Exception as error:
        log_failure(report, error)
        print(f"Astra question training failed at {report['stage']}: {error}", flush=True)
    finally:
        write_json(report_file, report)
    return 0 if report["status"] == "succeeded" else 1


if __name__ == "__main__":
    raise SystemExit(main())
