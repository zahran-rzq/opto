#!/usr/bin/env python3
"""Ukur dan render paket W1-W13 melalui client MCP yang diberikan pengguna.

Client MCP (berisi endpoint) tidak disalin ke repository. Berikan lokasinya melalui
--client. Hasil JSON dan preview PNG disimpan di hasil_mcp/, sedangkan SVG dan
G-code dibiarkan di server.

Contoh:
  python3 mcp_runner.py --client /path/mcp_client.py --measure-only
  python3 mcp_runner.py --client /path/mcp_client.py --render
  python3 mcp_runner.py --client /path/mcp_client.py --render --only W1,W2
"""
from __future__ import annotations

import argparse
import base64
import importlib.util
import json
import sys
import time
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "hasil_mcp"
MANIFEST = json.loads((ROOT / "manifest.json").read_text())


def load_client(path: Path):
    spec = importlib.util.spec_from_file_location("provided_mcp_client", path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Tidak dapat memuat client: {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def tool_data(response: dict[str, Any]) -> dict[str, Any]:
    """Ambil payload tool dari structuredContent atau blok text JSON."""
    result = response.get("result", response)
    if isinstance(result, dict) and result.get("isError"):
        raise RuntimeError(json.dumps(result, ensure_ascii=False))
    if isinstance(result, dict) and isinstance(result.get("structuredContent"), dict):
        return result["structuredContent"]
    if isinstance(result, dict) and isinstance(result.get("content"), list):
        for item in result["content"]:
            if isinstance(item, dict) and item.get("type") == "text":
                text = item.get("text", "")
                try:
                    parsed = json.loads(text)
                except json.JSONDecodeError:
                    continue
                if isinstance(parsed, dict):
                    return parsed
    if isinstance(result, dict):
        return result
    raise RuntimeError("Payload tool tidak dikenali")


def save_response_images(response: dict[str, Any], prefix: Path) -> list[str]:
    """Simpan hanya blok gambar PNG/JPG dari response preview."""
    saved = []
    result = response.get("result", {})
    content = result.get("content", []) if isinstance(result, dict) else []
    for index, item in enumerate(content):
        if not isinstance(item, dict) or item.get("type") != "image":
            continue
        mime = item.get("mimeType", "image/png")
        extension = "png" if "png" in mime else "jpg"
        path = prefix.parent / f"{prefix.name}_{index}.{extension}"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(base64.b64decode(item.get("data", "")))
        saved.append(str(path))
    return saved


class Runner:
    def __init__(self, client, args):
        self.client = client
        self.args = args
        self.settings = dict(MANIFEST["settings"])
        self.settings.update({"reflow_paragraphs": False, "auto_wrap": True})
        self.measurements = {"project": MANIFEST["project"], "documents": []}

    def call(self, name: str, arguments: dict[str, Any]) -> dict[str, Any]:
        last_error = None
        for attempt in range(1, self.args.retries + 2):
            try:
                return self.client.rpc("tools/call", {"name": name, "arguments": arguments})
            except Exception as exc:  # transient 502/network errors are documented
                last_error = exc
                if attempt <= self.args.retries:
                    print(f"  percobaan {attempt} gagal; ulangi {name}: {exc}", flush=True)
                    time.sleep(2 * attempt)
        raise RuntimeError(f"{name} gagal setelah beberapa percobaan: {last_error}")

    def initialize(self):
        last_error = None
        for attempt in range(1, self.args.retries + 2):
            try:
                response = self.client.initialize()
                print(json.dumps(tool_data(response), ensure_ascii=False, indent=2))
                break
            except Exception as exc:
                last_error = exc
                if attempt <= self.args.retries:
                    time.sleep(2 * attempt)
        else:
            raise RuntimeError(f"Handshake MCP gagal: {last_error}")
        # Required server workflow: guide first, then settings for this project.
        self.call("get_writing_guide", {})
        settings_response = self.call("get_settings", {
            "output_dir": MANIFEST["project"],
            "settings": self.settings,
        })
        RESULTS.mkdir(parents=True, exist_ok=True)
        (RESULTS / "settings.json").write_text(json.dumps(
            tool_data(settings_response), indent=2, ensure_ascii=False
        ) + "\n")

    def measure_page(self, document: str, page: int, text: str) -> dict[str, Any]:
        response = self.call("measure_text", {
            "text": text,
            "target_pages": 1,
            "include_lines": True,
            "output_dir": MANIFEST["project"],
            "settings": self.settings,
        })
        data = tool_data(response)
        status = data.get("status", "tidak_diketahui")
        delta = data.get("line_delta", "?")
        print(f"  {document} halaman {page:02d}: {status}, line_delta={delta}", flush=True)
        return data

    def measure_document(self, name: str, text: str, pages: int) -> dict[str, Any]:
        response = self.call("measure_text", {
            "text": text,
            "target_pages": pages,
            "include_lines": True,
            "output_dir": MANIFEST["project"],
            "settings": self.settings,
        })
        data = tool_data(response)
        print(f"{name} gabungan: {data.get('status', 'tidak_diketahui')}, "
              f"line_delta={data.get('line_delta', '?')}", flush=True)
        return data

    def selected_documents(self):
        selected = None
        if self.args.only:
            selected = {name.strip() for name in self.args.only.split(",") if name.strip()}
        for document in MANIFEST["documents"]:
            if selected is None or document["name"] in selected:
                yield document

    def measure(self) -> bool:
        all_exact = True
        for document in self.selected_documents():
            name = document["name"]
            print(f"\nMengukur {name}...", flush=True)
            page_results = []
            for page in document["pages"]:
                text = (ROOT / page["file"]).read_text()
                data = self.measure_page(name, page["page"], text)
                page_results.append({"page": page["page"], "result": data})
                if data.get("status") != "exact" or data.get("orphan_paragraphs"):
                    all_exact = False
            combined_text = (ROOT / document["render_text"]).read_text()
            combined = self.measure_document(name, combined_text, document["target_pages"])
            if combined.get("status") != "exact" or combined.get("orphan_paragraphs"):
                all_exact = False
            self.measurements["documents"].append({
                "name": name,
                "pages": page_results,
                "combined": combined,
            })
            RESULTS.mkdir(parents=True, exist_ok=True)
            (RESULTS / "measurements.json").write_text(json.dumps(
                self.measurements, indent=2, ensure_ascii=False
            ) + "\n")
        return all_exact

    def render(self):
        for document, measured in zip(self.selected_documents(), self.measurements["documents"]):
            name = document["name"]
            print(f"\nMerender {name}...", flush=True)
            response = self.call("render_document", {
                "text": (ROOT / document["render_text"]).read_text(),
                "base_name": document["base_name"],
                "output_dir": MANIFEST["project"],
                "settings": self.settings,
                "preview": False,
                "save": True,
            })
            data = tool_data(response)
            (RESULTS / f"{name}_render.json").write_text(json.dumps(
                data, indent=2, ensure_ascii=False
            ) + "\n")
            render_id = data.get("render_id") or data.get("id")
            if not render_id and isinstance(data.get("render"), dict):
                render_id = data["render"].get("render_id") or data["render"].get("id")
            print(f"  render_id={render_id or 'tidak ditemukan'}", flush=True)
            if self.args.no_preview:
                continue
            if not render_id:
                print("  Preview dilewati karena render_id tidak ditemukan.", flush=True)
                continue
            for page in range(1, document["target_pages"] + 1):
                preview = self.call("preview_page", {
                    "render_id": render_id,
                    "page": page,
                    "width": self.args.preview_width,
                })
                saved = save_response_images(
                    preview, RESULTS / "preview" / name / f"halaman_{page:02d}"
                )
                print(f"  preview halaman {page:02d}: {', '.join(saved) or 'tidak ada gambar'}", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--client", type=Path, required=True, help="Lokasi mcp_client.py dari pengguna")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--measure-only", action="store_true")
    mode.add_argument("--render", action="store_true")
    parser.add_argument("--only", help="Daftar dokumen, misalnya W1,W2")
    parser.add_argument("--no-preview", action="store_true")
    parser.add_argument("--preview-width", type=int, default=1000)
    parser.add_argument("--retries", type=int, default=2)
    args = parser.parse_args()

    if not args.client.is_file():
        parser.error(f"Client tidak ditemukan: {args.client}")
    RESULTS.mkdir(parents=True, exist_ok=True)
    runner = Runner(load_client(args.client.resolve()), args)
    runner.initialize()
    exact = runner.measure()
    (RESULTS / "measurements.json").write_text(json.dumps(
        runner.measurements, indent=2, ensure_ascii=False
    ) + "\n")
    if args.measure_only:
        print("\nPengukuran selesai. Hasil: hasil_mcp/measurements.json")
        sys.exit(0 if exact else 2)
    if not exact:
        print("\nRender dihentikan: masih ada halaman yang belum exact atau memiliki orphan. "
              "Periksa hasil_mcp/measurements.json.", file=sys.stderr)
        sys.exit(2)
    runner.render()
    print("\nRender selesai. SVG/G-code tetap di server; preview ada di hasil_mcp/preview/.")


if __name__ == "__main__":
    main()
