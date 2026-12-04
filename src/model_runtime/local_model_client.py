"""Call the offline model backend from the flow environment."""

import json
import os
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]


def local_model_paths():
    python = ROOT / ".train-venv" / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    model = ROOT.parent / "models/Qwen2.5-1.5B-Instruct"
    return (Path(os.environ.get("REQUIREMENT_MODEL_DIR", model)).resolve(),
            Path(os.environ.get("REQUIREMENT_PYTHON", python)).resolve())


def check_adapter_files(adapter):
    return all((adapter / name).is_file() for name in ("adapter_config.json", "adapter_model.safetensors"))


class LocalDesignModel:
    def __init__(self, report, *, adapter=None, model_paths=None):
        self.report = report
        self.process = None
        self.adapter = adapter
        self.model_paths = model_paths

    def __enter__(self):
        model, python = self.model_paths or local_model_paths()
        self.report.update(backend="local_transformers", model_dir=str(model), python=str(python),
                           status="starting", calls=[])
        missing = [name for name, path in (("REQUIREMENT_PYTHON", python), ("REQUIREMENT_MODEL_DIR", model / "config.json"))
                   if not path.is_file()]
        if missing:
            self.report.update(status="unavailable", missing=missing)
            raise ValueError("Local design model unavailable. Set " + ", ".join(missing))
        env = os.environ | {"HF_HUB_OFFLINE": "1", "TRANSFORMERS_OFFLINE": "1", "PYTHONIOENCODING": "utf-8"}
        stderr_path = Path(self.report.pop("run_dir")) / "requirement-model.stderr.log"
        self.report["stderr_file"] = stderr_path.name
        with stderr_path.open("w", encoding="utf-8") as stderr:
            command = [str(python), "-B", str(ROOT / "finetuning/local_model_backend.py"), str(model)]
            if self.adapter is not None:
                command.append(str(self.adapter))
            self.process = subprocess.Popen(
                command,
                stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=stderr,
                encoding="utf-8", env=env, cwd=ROOT,
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        try:
            self.report.update(self.read())
        except (ValueError, OSError):
            self.__exit__(*sys.exc_info())
            self.report["status"] = "unavailable"
            raise
        self.report["status"] = "ready"
        return self

    def read(self):
        line = self.process.stdout.readline()
        if not line:
            raise ValueError(f"Local design model closed its output. See {self.report['stderr_file']}")
        return json.loads(line)

    def ask(self, stage, system, payload, *, max_new_tokens):
        # Starting the assistant's JSON object keeps the small model out of its Markdown answer format.
        return self.ask_many(stage, system, [json.dumps(payload, ensure_ascii=False)], max_new_tokens=max_new_tokens,
                             prefix="{")[0]

    def ask_many(self, stage, system, inputs, *, max_new_tokens, prefix=""):
        self.report["status"] = stage
        opening = [{"role": "system", "content": system}] if system else []
        request = {"messages_batch": [[*opening, {"role": "user", "content": item}] for item in inputs],
                   "max_new_tokens": max_new_tokens, "assistant_prefix": prefix}
        self.process.stdin.write(json.dumps(request, ensure_ascii=True) + "\n")
        self.process.stdin.flush()
        responses = self.read()
        if not isinstance(responses, list) or len(responses) != len(inputs):
            raise ValueError("Local design model returned an inconsistent batch")
        self.report["calls"].append({"stage": stage, "batch_size": len(responses),
                                     "prompt_tokens": sum(item["prompt_tokens"] for item in responses),
                                     "generated_tokens": sum(item["generated_tokens"] for item in responses),
                                     "hit_limit": sum(item["hit_limit"] for item in responses)})
        return [prefix + item["text"] for item in responses]

    def __exit__(self, kind, error, traceback):
        if self.process is not None:
            try:
                self.process.stdin.close()
                self.process.wait(timeout=10)
            except (OSError, subprocess.TimeoutExpired):
                self.process.kill()
                self.process.wait()
            finally:
                self.process.stdout.close()
        if error and self.report["status"] != "unavailable":
            self.report["failed_phase"] = self.report["status"]
            self.report["status"] = "failed"
