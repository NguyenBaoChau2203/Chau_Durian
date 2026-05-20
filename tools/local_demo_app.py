"""
Local one-click demo dashboard for the durian ripeness ML pipeline.

Run:
    python tools/local_demo_app.py --port 8765

Then open:
    http://127.0.0.1:8765
"""

from __future__ import annotations

import argparse
import csv
import json
import mimetypes
import os
import subprocess
import sys
import threading
import time
import traceback
from datetime import datetime
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.utils.run_history import load_run_history
from urllib.parse import parse_qs, urlparse


DEFAULT_PORT = 8765
KNOWN_PYTHON_314 = Path(r"C:\Users\chau1\AppData\Local\Python\pythoncore-3.14-64\python.exe")
MPLCONFIG_DIR = PROJECT_ROOT / ".mplconfig"
SERVER_LOG_PATH = Path(os.environ.get("DURIAN_DEMO_LOG", PROJECT_ROOT / ".local_demo_app.log"))

QUALITY_METRICS = PROJECT_ROOT / "experiments" / "v4_signal_quality_ablation" / "metrics_summary.csv"
QUALITY_LABEL_CLIPPING = (
    PROJECT_ROOT / "experiments" / "v4_signal_quality_ablation" / "clipping_by_label.csv"
)
NORMALIZATION_METRICS = (
    PROJECT_ROOT
    / "experiments"
    / "v4_signal_normalization_ablation"
    / "metrics_summary.csv"
)
INVENTORY_CSV = PROJECT_ROOT / "data" / "processed" / "raw_inventory_v3.csv"
FEATURE_CSV = PROJECT_ROOT / "data" / "processed" / "durian_features_v3_all_columns.csv"
TRAINING_METADATA = PROJECT_ROOT / "models" / "training_metadata.json"

QUALITY_CHART = "experiments/v4_signal_quality_ablation/metrics_comparison.png"
NORMALIZATION_CHART = "experiments/v4_signal_normalization_ablation/metrics_comparison.png"

DEPENDENCY_CHECK_CODE = """
import matplotlib
import numpy
import pandas
import pywt
import scipy
import sklearn

print("Dependency OK: numpy, pandas, PyWavelets/pywt, scipy, scikit-learn, matplotlib")
"""

SYNTAX_CHECK_CODE = r"""
import ast
from pathlib import Path
for folder in ("src", "experiments", "tools"):
    for path in Path(folder).rglob("*.py"):
        ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
print("Syntax OK: src, experiments, tools")
"""


def detect_pipeline_python() -> Path:
    env_python = os.environ.get("DURIAN_DEMO_PYTHON")
    if env_python:
        return Path(env_python)
    if KNOWN_PYTHON_314.exists():
        return KNOWN_PYTHON_314
    return Path(sys.executable)


PYTHON_EXE = detect_pipeline_python()
RUN_MODES: dict[str, dict[str, Any]] = {
    "report": {
        "label": "Báo cáo hiện có",
        "models": None,
        "xgb_device": None,
        "include_pipeline_steps": False,
        "description": "Chỉ đọc artifact và kết quả đã có, không train lại.",
        "tier": "report-grade",
    },
    "train_fast_cpu": {
        "label": "Train nhanh CPU",
        "train_profile": "quick_cpu",
        "models": "rf,xgb",
        "include_pipeline_steps": False,
        "description": "Quick CPU = chạy khám phá/demo nhanh với RF + XGBoost, không phải bằng chứng cuối.",
        "tier": "quick",
    },
    "train_fast_gpu": {
        "label": "Train nhanh GPU",
        "train_profile": "quick_gpu",
        "models": "rf,xgb",
        "include_pipeline_steps": False,
        "description": "Quick GPU = chạy khám phá/demo nhanh; GPU chỉ áp dụng cho XGBoost.",
        "tier": "quick",
    },
    "train_full_cpu": {
        "label": "Train full CPU",
        "train_profile": "full_cpu",
        "models": "rf,svm,xgb",
        "include_pipeline_steps": False,
        "description": "Full CPU = ứng viên report-grade mạnh hơn nếu metadata và audit trail đầy đủ.",
        "tier": "full",
    },
    "train_full_gpu": {
        "label": "Train full GPU",
        "train_profile": "full_gpu",
        "models": "rf,svm,xgb",
        "include_pipeline_steps": False,
        "description": "Full GPU = ứng viên report-grade; RF/SVM/preprocessing vẫn dùng CPU, GPU chỉ cho XGBoost.",
        "tier": "full",
    },
}
STATE_LOCK = threading.Lock()
CURRENT_PROCESS: subprocess.Popen[str] | None = None
STOP_REQUESTED = False
STATE: dict[str, Any] = {
    "running": False,
    "mode": None,
    "mode_label": None,
    "started_at": None,
    "ended_at": None,
    "current_stage": "Sẵn sàng",
    "logs": [],
    "results": {},
    "error": None,
    "project_root": str(PROJECT_ROOT),
    "python": str(PYTHON_EXE),
}


class DemoStopped(Exception):
    """Raised when the user intentionally stops the current demo run."""


HTML = r"""<!doctype html>
<html lang="vi">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Durian ML Local Demo</title>
  <link rel="icon" href="data:," />
  <style>
    :root {
      color-scheme: light;
      --ink: #17201a;
      --muted: #5d6b61;
      --line: #d8ded7;
      --panel: #ffffff;
      --bg: #f5f7f2;
      --green: #2f7d4f;
      --green-dark: #215a3a;
      --blue: #315b8f;
      --amber: #a8641d;
      --red: #a93434;
      --code: #101513;
    }

    * { box-sizing: border-box; }

    body {
      margin: 0;
      background: var(--bg);
      color: var(--ink);
      font-family: Arial, "Segoe UI", sans-serif;
      font-size: 15px;
      line-height: 1.45;
    }

    header {
      border-bottom: 1px solid var(--line);
      background: #fbfcfa;
    }

    .wrap {
      width: min(1180px, calc(100vw - 32px));
      margin: 0 auto;
    }

    .topbar {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 16px;
      padding: 18px 0;
    }

    h1 {
      margin: 0;
      font-size: 24px;
      font-weight: 700;
      letter-spacing: 0;
    }

    h2 {
      margin: 0 0 12px;
      font-size: 16px;
      letter-spacing: 0;
    }

    p { margin: 0; }

    main { padding: 18px 0 28px; }

    .status-pill {
      border: 1px solid var(--line);
      background: #eef4ed;
      color: var(--green-dark);
      min-height: 34px;
      display: inline-flex;
      align-items: center;
      padding: 0 12px;
      border-radius: 999px;
      font-size: 13px;
      font-weight: 700;
      white-space: nowrap;
    }

    .status-pill.running {
      background: #edf4ff;
      color: var(--blue);
      border-color: #c9d7eb;
    }

    .status-pill.error {
      background: #fff0f0;
      color: var(--red);
      border-color: #efc7c7;
    }

    .toolbar {
      display: flex;
      flex-wrap: wrap;
      gap: 10px;
      align-items: center;
      margin-bottom: 16px;
    }

    button {
      border: 1px solid transparent;
      border-radius: 8px;
      min-height: 40px;
      padding: 0 14px;
      font: inherit;
      font-weight: 700;
      cursor: pointer;
    }

    button.primary {
      background: var(--green);
      color: white;
    }

    button.secondary {
      background: var(--blue);
      color: white;
    }

    button.ghost {
      background: white;
      color: var(--red);
      border-color: #e4b9b9;
    }

    button:disabled {
      opacity: 0.55;
      cursor: not-allowed;
    }


    .run-grid {
      display: grid;
      grid-template-columns: repeat(5, minmax(150px, 1fr));
      gap: 10px;
      width: 100%;
      margin-bottom: 10px;
    }

    .run-card {
      background: white;
      border: 1px solid var(--line);
      border-radius: 8px;
      padding: 10px;
      min-height: 112px;
      display: grid;
      gap: 8px;
      align-content: start;
    }

    .run-card button {
      width: 100%;
    }

    .run-card small {
      color: var(--muted);
      font-size: 12px;
      line-height: 1.35;
    }
    .hint {
      color: var(--muted);
      font-size: 13px;
      max-width: 720px;
    }

    .grid {
      display: grid;
      grid-template-columns: 0.9fr 1.1fr;
      gap: 14px;
      align-items: start;
    }

    .briefing {
      display: grid;
      gap: 12px;
      margin-bottom: 14px;
    }

    .kpis {
      display: grid;
      grid-template-columns: repeat(4, minmax(0, 1fr));
      gap: 10px;
    }

    .kpi {
      background: var(--panel);
      border: 1px solid var(--line);
      border-radius: 8px;
      padding: 12px;
      min-height: 92px;
    }

    .kpi-label {
      color: var(--muted);
      font-size: 12px;
      font-weight: 700;
      text-transform: uppercase;
    }

    .kpi-value {
      display: block;
      margin-top: 6px;
      font-size: 24px;
      font-weight: 800;
      line-height: 1.1;
      font-variant-numeric: tabular-nums;
    }

    .kpi-note {
      display: block;
      margin-top: 6px;
      color: var(--muted);
      font-size: 12px;
    }

    .briefing-band {
      background: #fbfcfa;
      border: 1px solid var(--line);
      border-radius: 8px;
      padding: 14px;
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 14px;
    }

    .briefing-band ul {
      margin: 0;
      padding-left: 18px;
      color: var(--muted);
    }

    .warning-band {
      border: 1px solid #efcfab;
      background: #fff7ec;
      color: #7a4b11;
      border-radius: 8px;
      padding: 12px 14px;
      margin-bottom: 14px;
    }

    .warning-band strong { display: block; margin-bottom: 6px; }

    .policy-band {
      border: 1px solid #d7e1d3;
      background: #f9fbf8;
      color: #405244;
      border-radius: 8px;
      padding: 12px 14px;
      margin-bottom: 14px;
    }

    .policy-band strong { display: block; margin-bottom: 6px; }
    .policy-band ul { margin: 0; padding-left: 18px; }
    .policy-band li + li { margin-top: 6px; }

    .briefing-band li + li { margin-top: 6px; }

    .panel {
      background: var(--panel);
      border: 1px solid var(--line);
      border-radius: 8px;
      padding: 14px;
    }

    dl {
      display: grid;
      grid-template-columns: 140px 1fr;
      gap: 8px 12px;
      margin: 0;
      font-size: 14px;
    }

    dt { color: var(--muted); }
    dd { margin: 0; word-break: break-word; }

    .summary-list {
      display: grid;
      gap: 8px;
      margin: 0;
      padding: 0;
      list-style: none;
    }

    .summary-list li {
      border-left: 3px solid var(--green);
      padding-left: 10px;
      min-height: 24px;
    }

    .tables {
      display: grid;
      gap: 14px;
      margin-top: 14px;
    }

    table {
      width: 100%;
      border-collapse: collapse;
      font-size: 13px;
    }

    th, td {
      border-bottom: 1px solid var(--line);
      padding: 8px 6px;
      text-align: left;
      vertical-align: top;
    }

    th {
      color: var(--muted);
      font-weight: 700;
    }

    .metric {
      font-variant-numeric: tabular-nums;
      white-space: nowrap;
    }

    .log-panel {
      margin-top: 14px;
    }

    .logbox {
      height: min(50vh, 520px);
      overflow: auto;
      background: var(--code);
      color: #e9f0ea;
      border-radius: 8px;
      padding: 12px;
      font-family: Consolas, "SFMono-Regular", monospace;
      font-size: 13px;
      line-height: 1.45;
      white-space: pre-wrap;
    }

    .logline { margin: 0 0 4px; }
    .logline.explain { color: #ccebc7; }
    .logline.stage { color: #add8ff; }
    .logline.error { color: #ffb8b8; }
    .logline.command { color: #ffdca1; }

    .charts {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 14px;
      margin-top: 14px;
    }

    .comparison-row {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 14px;
      margin-top: 14px;
    }

    .comparison-card {
      border: 1px solid var(--line);
      border-radius: 12px;
      padding: 14px;
      background: #fbfcff;
    }

    .comparison-card .muted {
      color: var(--muted);
      font-size: 13px;
      line-height: 1.5;
    }

    .summary-actions {
      display: flex;
      gap: 10px;
      flex-wrap: wrap;
      margin-top: 10px;
    }

    .summary-actions a {
      display: inline-block;
      padding: 8px 12px;
      border-radius: 8px;
      background: var(--blue);
      color: white;
      text-decoration: none;
      font-weight: 700;
    }

    .comparison-warning {
      margin-top: 10px;
      padding: 10px 12px;
      border-radius: 10px;
      background: #fff4d6;
      border: 1px solid #f2d089;
      color: #8a5b00;
    }

    .summary-meta {
      color: var(--muted);
      font-size: 13px;
      margin-top: 8px;
    }

    .history-head {
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 12px;
      flex-wrap: wrap;
      margin-bottom: 12px;
    }

    .history-controls {
      display: flex;
      align-items: center;
      gap: 8px;
      color: var(--muted);
      font-size: 13px;
    }

    .history-controls select {
      border: 1px solid var(--line);
      border-radius: 8px;
      min-height: 34px;
      padding: 0 10px;
      background: white;
      color: var(--ink);
      font: inherit;
    }

    .history-table-wrapper {
      overflow-x: auto;
    }

    .status-chip {
      display: inline-flex;
      align-items: center;
      min-height: 24px;
      padding: 0 8px;
      border-radius: 999px;
      background: #eef4ed;
      color: var(--green-dark);
      font-size: 12px;
      font-weight: 700;
      white-space: nowrap;
    }

    .status-chip.no {
      background: #fff4d6;
      color: #8a5b00;
    }

    .mono { font-family: Consolas, "SFMono-Regular", monospace; }

    .chart img {
      width: 100%;
      display: block;
      border: 1px solid var(--line);
      border-radius: 8px;
      background: white;
    }

    .empty {
      color: var(--muted);
      border: 1px dashed var(--line);
      border-radius: 8px;
      padding: 12px;
    }

    @media (max-width: 860px) {
      .topbar { align-items: flex-start; flex-direction: column; }
      .grid, .charts, .briefing-band, .run-grid { grid-template-columns: 1fr; }
      .kpis { grid-template-columns: 1fr 1fr; }
      dl { grid-template-columns: 108px 1fr; }
      .wrap { width: min(100vw - 20px, 1180px); }
    }

    @media (max-width: 540px) {
      .kpis { grid-template-columns: 1fr; }
    }
  </style>
</head>
<body>
  <header>
    <div class="wrap topbar">
      <div>
        <h1>Durian ML Local Demo</h1>
        <p class="hint">Bảng điều khiển này chỉ để minh họa pipeline và audit kết quả, không phải production app. Quick run chỉ dùng cho exploration/demo, smoke test không phải report-grade, và full run chỉ là ứng viên báo cáo khi metadata/protocol đầy đủ.</p>
      </div>
      <div id="statusPill" class="status-pill">Sẵn sàng</div>
    </div>
  </header>

  <main class="wrap">
    <section class="toolbar" aria-label="Dieu khien demo">
      <div class="run-grid">
        <article class="run-card">
          <button data-mode="report" class="primary" type="button">Báo cáo hiện có</button>
          <small>Đọc artifact, metric và ghi chú sẵn có. Đây là chế độ report-grade nếu đủ audit trail.</small>
        </article>
        <article class="run-card">
          <button data-mode="train_fast_cpu" class="secondary" type="button">Quick run CPU</button>
          <small>quick_cpu: RF + XGBoost, chạy nhanh để exploration/demo; không phải bằng chứng cuối.</small>
        </article>
        <article class="run-card">
          <button data-mode="train_fast_gpu" class="secondary" type="button">Quick run GPU</button>
          <small>quick_gpu: RF vẫn dùng CPU, chỉ XGBoost dùng GPU; vẫn chỉ là quick run minh họa.</small>
        </article>
        <article class="run-card">
          <button data-mode="train_full_cpu" data-confirm="Train full CPU có thể lâu vì có SVM. Nút này không rebuild feature/ablation. Tiếp tục?" class="secondary" type="button">Full run CPU</button>
          <small>full_cpu: RF + SVM + XGBoost; ứng viên report-grade nếu metadata và audit trail đầy đủ.</small>
        </article>
        <article class="run-card">
          <button data-mode="train_full_gpu" data-confirm="Train full GPU có thể lâu vì có SVM. RF/SVM vẫn dùng CPU, chỉ XGBoost dùng CUDA. Nút này không rebuild feature/ablation. Tiếp tục?" class="secondary" type="button">Full run GPU</button>
          <small>full_gpu: RF/SVM/preprocessing dùng CPU, GPU chỉ cho XGBoost; ứng viên report-grade nếu audit trail đủ.</small>
        </article>
      </div>
      <button id="stopBtn" class="ghost" type="button" disabled>Dừng tác vụ</button>
      <p class="hint">Web local này là workflow khuyến nghị để demo với giảng viên. Quick CPU/GPU là exploration/demo nhanh, Full CPU/GPU là ứng viên report-grade nếu metadata và audit trail đầy đủ. GPU chỉ ảnh hưởng XGBoost; RF/SVM/preprocessing vẫn dùng CPU. Sau train, Phase 2 report so sánh quick_cpu, quick_gpu, full_cpu, full_gpu; contextual comparisons chỉ mang tính mô tả, không phải confirmed improvements.</p>
    </section>

    <section id="briefing" class="briefing" hidden></section>
    <section id="policyBand" class="policy-band" hidden></section>
    <section id="warningBand" class="warning-band" hidden></section>

    <section class="grid">
      <article class="panel">
        <h2>Trạng thái chạy</h2>
        <dl>
          <dt>Chế độ</dt><dd id="mode">-</dd>
          <dt>Bước hiện tại</dt><dd id="stage">Sẵn sàng</dd>
          <dt>Bắt đầu</dt><dd id="started">-</dd>
          <dt>Kết thúc</dt><dd id="ended">-</dd>
          <dt>Python</dt><dd id="pythonPath">-</dd>
          <dt>Project root</dt><dd id="projectRoot">-</dd>
        </dl>
      </article>

      <article class="panel">
        <h2>Tóm tắt để trình bày</h2>
        <div id="summaryEmpty" class="empty">Bấm Báo cáo hiện có để nạp kết quả và phần giải thích đang có.</div>
        <ul id="summary" class="summary-list"></ul>
        <div class="summary-actions">
          <a id="summaryLink" href="#" hidden>Open summary/export</a>
        </div>
        <div id="summaryMeta" class="summary-meta"></div>
      </article>
    </section>

    <section id="comparisonSection" class="panel" hidden>
      <h2>Recent run comparison</h2>
      <div id="comparisonSummary" class="muted"></div>
      <div id="comparisonCards" class="comparison-row"></div>
      <div id="comparisonWarning" class="comparison-warning" hidden></div>
    </section>

    <section id="runHistorySection" class="panel" hidden>
      <div class="history-head">
        <h2>Run history dashboard</h2>
        <label class="history-controls">Filter
          <select id="runHistoryFilter">
            <option value="all">All runs</option>
            <option value="quick">Quick</option>
            <option value="full">Full</option>
            <option value="report-grade">Report-grade</option>
          </select>
        </label>
      </div>
      <div id="runHistoryEmpty" class="empty" hidden>No run history rows matched the selected filter.</div>
      <div class="history-table-wrapper">
        <table>
          <thead>
            <tr>
              <th>Run</th>
              <th>Mode</th>
              <th>Best model</th>
              <th>Metric</th>
              <th>Runtime</th>
              <th>Report-grade</th>
              <th>Summary</th>
            </tr>
          </thead>
          <tbody id="runHistoryBody"></tbody>
        </table>
      </div>
    </section>

    <section id="tables" class="tables"></section>

    <section id="charts" class="charts" hidden>
      <article class="chart">
        <h2>Clipping ablation</h2>
        <img id="qualityChart" alt="Biểu đồ so sánh clipping ablation" />
      </article>
      <article class="chart">
        <h2>Normalization ablation</h2>
        <img id="normalizationChart" alt="Biểu đồ so sánh normalization ablation" />
      </article>
    </section>

    <section class="panel log-panel">
      <h2>Log và giải thích theo bước</h2>
      <div id="logs" class="logbox" aria-live="polite"></div>
    </section>
  </main>

  <script>
    const actionButtons = Array.from(document.querySelectorAll("button[data-mode]"));
    const stopBtn = document.getElementById("stopBtn");
    const statusPill = document.getElementById("statusPill");
    const logBox = document.getElementById("logs");
    const summaryLink = document.getElementById("summaryLink");
    const summaryMeta = document.getElementById("summaryMeta");
    const comparisonSection = document.getElementById("comparisonSection");
    const comparisonSummary = document.getElementById("comparisonSummary");
    const comparisonCards = document.getElementById("comparisonCards");
    const comparisonWarning = document.getElementById("comparisonWarning");
    const runHistorySection = document.getElementById("runHistorySection");
    const runHistoryFilter = document.getElementById("runHistoryFilter");
    const runHistoryBody = document.getElementById("runHistoryBody");
    const runHistoryEmpty = document.getElementById("runHistoryEmpty");

    async function start(mode) {
      const response = await fetch("/api/run", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ mode })
      });
      const data = await response.json();
      if (!response.ok) {
        alert(data.error || "Không thể bắt đầu demo.");
      }
      await refresh();
    }

    async function stopJob() {
      await fetch("/api/stop", { method: "POST" });
      await refresh();
    }

    async function refresh() {
      const response = await fetch("/api/status");
      const data = await response.json();
      render(data);
    }

    function setText(id, value) {
      document.getElementById(id).textContent = value || "-";
    }

    function pct(value) {
      if (value === null || value === undefined || Number.isNaN(Number(value))) return "-";
      return `${(Number(value) * 100).toFixed(2)}%`;
    }

    function render(data) {
      actionButtons.forEach(button => { button.disabled = data.running; });
      stopBtn.disabled = !data.running;

      statusPill.textContent = data.error ? "Có lỗi" : (data.running ? "Đang chạy" : "Sẵn sàng");
      statusPill.className = `status-pill ${data.error ? "error" : (data.running ? "running" : "")}`;

      setText("mode", formatMode(data.mode_label, data.run_tier, data.mode));
      setText("stage", data.current_stage);
      setText("started", data.started_at);
      setText("ended", data.ended_at);
      setText("pythonPath", data.python);
      setText("projectRoot", data.project_root);

      renderSummary(data.results || {});
      renderBriefing(data.results || {}, data);
      renderTables(data.results || {}, data);
      renderLogs(data.logs || []);
      renderCharts(data.results || {});
      renderWarnings(data.results || {}, data);
      renderComparison(data.results || {}, data);
      renderRunHistory(data.results || {});
      renderSummaryMeta(data.results || {}, data);
    }

    function formatMode(label, tier, mode) {
      const parts = [];
      if (label) parts.push(label);
      if (tier) parts.push(`[${tier}]`);
      if (mode) parts.push(`(${mode})`);
      return parts.join(" ");
    }

    function renderBriefing(results, data) {
      const briefing = document.getElementById("briefing");
      const highlights = results.highlights || [];
      const changes = results.weekly_changes || [];
      const talkingPoints = results.talking_points || [];
      const runTier = data.run_tier || "unknown";
      if (!highlights.length && !changes.length && !talkingPoints.length) {
        briefing.hidden = true;
        briefing.innerHTML = "";
        return;
      }

      const kpis = highlights.map(item => `
        <article class="kpi">
          <span class="kpi-label">${escapeHtml(item.label)}</span>
          <span class="kpi-value">${escapeHtml(item.value)}</span>
          <span class="kpi-note">${escapeHtml(item.note)}</span>
        </article>
      `).join("");

      const changesList = changes.map(item => `<li>${escapeHtml(item)}</li>`).join("");
      const talkingList = talkingPoints.map(item => `<li>${escapeHtml(item)}</li>`).join("");

      briefing.innerHTML = `
        <div class="kpis">${kpis}</div>
        <div class="briefing-band">
          <div>
            <h2>Cải tiến so với bản trước</h2>
            <ul>${changesList}</ul>
          </div>
          <div>
            <h2>Ý nghĩa khi trình bày</h2>
            <ul>${talkingList}</ul>
          </div>
        </div>
      `;
      const policyBand = document.getElementById("policyBand");
      policyBand.hidden = false;
      policyBand.innerHTML = `
        <strong>Policy báo cáo</strong>
        <ul>
          <li>Quick run chỉ để exploration/demo và không được xem là kết luận cuối.</li>
          <li>Smoke test chỉ để kiểm tra plumbing, không report-grade.</li>
          <li>Full/report-grade phải có seed, commit, dataset signature, split protocol, artifact đầy đủ và warning đã xử lý.</li>
        </ul>
      `;
      briefing.hidden = false;
    }

    function renderSummary(results) {
      const summary = document.getElementById("summary");
      const empty = document.getElementById("summaryEmpty");
      summary.innerHTML = "";
      const items = results.insights || [];
      empty.hidden = items.length > 0;
      for (const item of items) {
        const li = document.createElement("li");
        li.textContent = item;
        summary.appendChild(li);
      }
      if (results.phase2_report_path) {
        summaryLink.hidden = false;
        summaryLink.textContent = "Open Phase 2 comparison report";
        summaryLink.href = `/artifact?path=${encodeURIComponent(results.phase2_report_path)}`;
      } else if (results.summary_path) {
        summaryLink.hidden = false;
        summaryLink.textContent = "Open summary/export";
        summaryLink.href = `/artifact?path=${encodeURIComponent(results.summary_path)}`;
      } else {
        summaryLink.hidden = true;
      }
    }

    function renderSummaryMeta(results, data) {
      const lines = [];
      if (results.dataset_signature) lines.push(`Dataset signature: ${results.dataset_signature}`);
      if (results.best_model) lines.push(`Best model: ${results.best_model}`);
      if (results.report_grade !== undefined) lines.push(`Report-grade: ${results.report_grade ? "yes" : "no"}`);
      if (data.run_tier) lines.push(`Run tier: ${data.run_tier}`);
      if (results.phase2_report_path) lines.push(`Phase 2 report: ${results.phase2_report_path}`);
      summaryMeta.textContent = lines.join(" • ");
    }

    function renderComparison(results, data) {
      const section = comparisonSection;
      const comparison = results.comparison;
      if (!comparison || comparison.status !== "ok") {
        section.hidden = true;
        comparisonWarning.hidden = true;
        return;
      }
      section.hidden = false;
      const first = comparison.first || {};
      const second = comparison.second || {};
      const summaryBits = [];
      if (comparison.comparable) summaryBits.push("Comparable runs found.");
      else summaryBits.push("Runs are not fully comparable.");
      if (comparison.metric_note) summaryBits.push(comparison.metric_note);
      if (comparison.runtime_note) summaryBits.push(comparison.runtime_note);
      comparisonSummary.textContent = summaryBits.join(" ");
      comparisonCards.innerHTML = `
        <article class="comparison-card">
          <h3>Run 1</h3>
          <div class="muted mono">${escapeHtml(first.run_id || "-")}</div>
          <dl>
            <dt>Dataset</dt><dd>${escapeHtml(first.dataset_signature || "-")}</dd>
            <dt>Metric</dt><dd>${escapeHtml(first.primary_metric_value || "-")}</dd>
            <dt>Runtime</dt><dd>${escapeHtml(first.runtime_seconds || "-")} s</dd>
            <dt>Best model</dt><dd>${escapeHtml(first.best_model || "-")}</dd>
            <dt>Report-grade</dt><dd>${escapeHtml(first.report_grade || "-")}</dd>
          </dl>
        </article>
        <article class="comparison-card">
          <h3>Run 2</h3>
          <div class="muted mono">${escapeHtml(second.run_id || "-")}</div>
          <dl>
            <dt>Dataset</dt><dd>${escapeHtml(second.dataset_signature || "-")}</dd>
            <dt>Metric</dt><dd>${escapeHtml(second.primary_metric_value || "-")}</dd>
            <dt>Runtime</dt><dd>${escapeHtml(second.runtime_seconds || "-")} s</dd>
            <dt>Best model</dt><dd>${escapeHtml(second.best_model || "-")}</dd>
            <dt>Report-grade</dt><dd>${escapeHtml(second.report_grade || "-")}</dd>
          </dl>
        </article>
      `;
      if (comparison.warning) {
        comparisonWarning.hidden = false;
        comparisonWarning.textContent = comparison.warning;
      } else if (!comparison.comparable) {
        comparisonWarning.hidden = false;
        comparisonWarning.textContent = "Comparison is blocked because the two runs differ in dataset/mode/tier/model/protocol.";
      } else {
        comparisonWarning.hidden = true;
        comparisonWarning.textContent = "";
      }
    }

    function renderRunHistory(results) {
      const rows = Array.isArray(results.recent_runs) ? results.recent_runs : [];
      if (!rows.length) {
        runHistorySection.hidden = true;
        return;
      }
      runHistorySection.hidden = false;
      const filter = runHistoryFilter.value || "all";
      const filtered = rows.filter(row => {
        if (filter === "all") return true;
        if (filter === "report-grade") return String(row.report_grade).toLowerCase() === "true";
        return String(row.mode || "").toLowerCase() === filter;
      });
      runHistoryEmpty.hidden = filtered.length > 0;
      runHistoryBody.innerHTML = filtered.map(row => {
        const isReportGrade = String(row.report_grade).toLowerCase() === "true";
        const summary = row.summary_path
          ? `<a href="/artifact?path=${encodeURIComponent(row.summary_path)}">open</a>`
          : "-";
        return `
          <tr>
            <td class="mono" title="${escapeHtml(row.run_id || "")}">${escapeHtml(shortValue(row.run_id, 34))}</td>
            <td>${escapeHtml(row.mode || "-")}</td>
            <td>${escapeHtml(row.best_model || "-")}</td>
            <td class="metric">${escapeHtml(row.primary_metric_value || "-")}</td>
            <td class="metric">${escapeHtml(row.runtime_seconds || "-")}</td>
            <td><span class="status-chip ${isReportGrade ? "" : "no"}">${isReportGrade ? "yes" : "no"}</span></td>
            <td>${summary}</td>
          </tr>
        `;
      }).join("");
    }

    function shortValue(value, maxLength) {
      const text = value === null || value === undefined ? "" : String(value);
      if (text.length <= maxLength) return text;
      return `${text.slice(0, Math.max(0, maxLength - 1))}...`;
    }

    function renderWarnings(results, data) {
      const band = document.getElementById("warningBand");
      const tier = data.run_tier || "unknown";
      const warnings = (results.warnings || []).concat(data.error ? [data.error] : []);
      const base = warnings.length ? `<div style="margin-top:8px;">${warnings.map(escapeHtml).join("<br>")}</div>` : "";
      if (tier === "quick") {
        band.hidden = false;
        band.innerHTML = `
          <strong>Cảnh báo báo cáo</strong>
          <div>Quick run chỉ dùng cho exploration/demo. Không được dùng số liệu này như kết luận cuối hoặc report-grade.</div>
          <div>Pipeline có guardrails chống leakage trong code path, nhưng không thể tuyên bố zero-risk.</div>
          ${base}
        `;
        return;
      }
      if (!warnings.length) {
        band.hidden = false;
        band.innerHTML = `<strong>Nhắc nhở demo</strong><div>Web local này phục vụ minh họa pipeline nghiên cứu, không phải production app.</div>`;
        return;
      }
      band.hidden = false;
      band.innerHTML = `
        <strong>Cảnh báo báo cáo</strong>
        <div>Hãy kiểm tra trạng thái run và metadata trước khi dùng số liệu.</div>
        ${base}
      `;
    }

    function renderTables(results, data) {
      const tables = document.getElementById("tables");
      tables.innerHTML = "";

      if (results.inventory) {
        const inv = results.inventory;
        const panel = document.createElement("article");
        panel.className = "panel";
        panel.innerHTML = `
          <h2>Dữ liệu sau extract feature v3</h2>
          <table>
            <tbody>
              <tr><th>File raw</th><td>${escapeHtml(inv.raw_files)}</td></tr>
              <tr><th>Nguồn tín hiệu</th><td>${escapeHtml(inv.signals)}</td></tr>
              <tr><th>Window feature</th><td>${escapeHtml(inv.feature_rows)}</td></tr>
              <tr><th>Tổng clip ratio</th><td>${pct(inv.overall_clip_ratio)}</td></tr>
            </tbody>
          </table>
        `;
        tables.appendChild(panel);
      }

      if (Array.isArray(results.quality) && results.quality.length) {
        tables.appendChild(metricTable("Clipping ablation", results.quality));
      }

      if (Array.isArray(results.normalization) && results.normalization.length) {
        tables.appendChild(metricTable("Normalization ablation", results.normalization));
      }

      if (results.hardening) {
        const h = results.hardening;
        const metadataCurrent = h.metadata_current !== false;
        const holdoutStatus = metadataCurrent
          ? (h.holdout_active ? 'OK' : 'Missing')
          : 'Stale metadata';
        const holdoutDetail = metadataCurrent
          ? `${h.n_samples_train} train / ${h.n_samples_test} test (20% independent)`
          : `${h.metadata_n_samples} metadata rows / ${h.current_feature_rows} current feature rows`;
        const holdoutAccuracy = metadataCurrent ? pct(h.test_acc / 100) : "Retrain needed";
        const panel = document.createElement("article");
        panel.className = "panel";
        panel.innerHTML = `
          <h2>Tính chính trực & Kiểm toán Pipeline (Hardening)</h2>
          <table>
            <thead>
              <tr><th>Hạng mục</th><th>Trạng thái</th><th>Chi tiết</th></tr>
            </thead>
            <tbody>
              <tr>
                <td>Feature Whitelist</td>
                <td style="color:${h.whitelist_active ? 'var(--green)' : 'var(--red)'}">
                  ${h.whitelist_active ? '✅ Đã bật' : '❌ Chưa có'}
                </td>
                <td>Chỉ chấp nhận: ${escapeHtml(h.whitelist.join(", "))}</td>
              </tr>
              <tr>
                <td>Data Validation</td>
                <td style="color:${h.validation_active ? 'var(--green)' : 'var(--red)'}">
                  ${h.validation_active ? '✅ Đã bật' : '❌ Chưa có'}
                </td>
                <td>Kiểm tra fail-fast NaN, Inf và Non-numeric</td>
              </tr>
              <tr>
                <td>Holdout Test Split</td>
                <td style="color:${metadataCurrent && h.holdout_active ? 'var(--green)' : 'var(--red)'}">
                  ${escapeHtml(holdoutStatus)}
                </td>
                <td>${escapeHtml(holdoutDetail)}</td>
              </tr>
              <tr>
                <td>Label Alignment</td>
                <td style="color:${h.label_standardized ? 'var(--green)' : 'var(--red)'}">
                  ${h.label_standardized ? '✅ Đã chuẩn hóa' : '❌ Chưa khớp'}
                </td>
                <td>Đồng bộ cột "label" (viết thường)</td>
              </tr>
              <tr>
                <td>CV Strategy</td>
                <td>${escapeHtml(h.cv_strategy)}</td>
                <td>Chống rò rỉ group-level</td>
              </tr>
              <tr>
                <td>Holdout Accuracy</td>
                <td style="font-weight:bold">${holdoutAccuracy}</td>
                <td>${metadataCurrent ? 'Độ chính xác trên tập Test hoàn toàn độc lập' : 'Không hiển thị metric cũ như kết quả hiện tại'}</td>
              </tr>
            </tbody>
          </table>
        `;
        tables.appendChild(panel);
      }
    }

    function metricTable(title, rows) {
      const panel = document.createElement("article");
      panel.className = "panel";
      const body = rows.map(row => `
        <tr>
          <td>${escapeHtml(row.name)}</td>
          <td class="metric">${pct(row.f1_macro_mean)}</td>
          <td class="metric">${pct(row.accuracy_mean)}</td>
          <td class="metric">${escapeHtml(row.n_features)}</td>
          <td>${escapeHtml(row.note)}</td>
        </tr>
      `).join("");
      panel.innerHTML = `
        <h2>${escapeHtml(title)}</h2>
        <table>
          <thead>
            <tr>
              <th>Cấu hình</th>
              <th>F1 macro</th>
              <th>Accuracy</th>
              <th>Feature</th>
              <th>Ý nghĩa</th>
            </tr>
          </thead>
          <tbody>${body}</tbody>
        </table>
      `;
      return panel;
    }

    function renderLogs(logs) {
      const stickToBottom = logBox.scrollTop + logBox.clientHeight >= logBox.scrollHeight - 24;
      logBox.innerHTML = "";
      for (const entry of logs) {
        const line = document.createElement("div");
        line.className = `logline ${entry.kind || ""}`;
        line.textContent = `[${entry.time}] ${entry.message}`;
        logBox.appendChild(line);
      }
      if (stickToBottom) logBox.scrollTop = logBox.scrollHeight;
    }

    function renderCharts(results) {
      const charts = document.getElementById("charts");
      const hasQuality = Array.isArray(results.quality) && results.quality.length;
      const hasNormalization = Array.isArray(results.normalization) && results.normalization.length;
      if (!hasQuality && !hasNormalization) {
        charts.hidden = true;
        return;
      }
      charts.hidden = false;
      const stamp = Date.now();
      document.getElementById("qualityChart").src = hasQuality
        ? `/artifact?path=${encodeURIComponent("experiments/v4_signal_quality_ablation/metrics_comparison.png")}&v=${stamp}`
        : "";
      document.getElementById("normalizationChart").src = hasNormalization
        ? `/artifact?path=${encodeURIComponent("experiments/v4_signal_normalization_ablation/metrics_comparison.png")}&v=${stamp}`
        : "";
    }

    function escapeHtml(value) {
      const div = document.createElement("div");
      div.textContent = value === null || value === undefined ? "-" : String(value);
      return div.innerHTML;
    }

    actionButtons.forEach(button => {
      button.addEventListener("click", () => {
        const confirmMessage = button.dataset.confirm;
        if (confirmMessage && !confirm(confirmMessage)) return;
        start(button.dataset.mode);
      });
    });
    stopBtn.addEventListener("click", stopJob);
    runHistoryFilter.addEventListener("change", refresh);

    refresh();
    setInterval(refresh, 1000);
  </script>
</body>
</html>
"""


def now_text() -> str:
    return datetime.now().strftime("%H:%M:%S")


def iso_now() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def append_log(kind: str, message: str) -> None:
    with STATE_LOCK:
        STATE["logs"].append({"time": now_text(), "kind": kind, "message": message})
        STATE["logs"] = STATE["logs"][-2000:]


def update_state(**kwargs: Any) -> None:
    with STATE_LOCK:
        STATE.update(kwargs)


def snapshot_state() -> dict[str, Any]:
    with STATE_LOCK:
        return json.loads(json.dumps(STATE, ensure_ascii=False))


def reset_for_job(mode: str) -> None:
    global STOP_REQUESTED
    STOP_REQUESTED = False
    update_state(
        running=True,
        mode=mode,
        mode_label=RUN_MODES.get(mode, {}).get("label", mode),
        started_at=iso_now(),
        ended_at=None,
        current_stage="Chuẩn bị",
        logs=[],
        results={},
        error=None,
        project_root=str(PROJECT_ROOT),
        python=str(PYTHON_EXE),
    )


def stage(title: str, explanation: str) -> None:
    update_state(current_stage=title)
    append_log("stage", title)
    append_log("explain", explanation)


def command_env() -> dict[str, str]:
    env = os.environ.copy()
    env["MPLCONFIGDIR"] = str(MPLCONFIG_DIR)
    env["PYTHONIOENCODING"] = "utf-8"
    env["PYTHONUNBUFFERED"] = "1"
    return env


def run_command(title: str, explanation: str, args: list[str]) -> None:
    global CURRENT_PROCESS, STOP_REQUESTED

    if STOP_REQUESTED:
        raise DemoStopped("Tác vụ đã được dừng theo yêu cầu.")

    stage(title, explanation)
    append_log("command", " ".join(args))

    creationflags = 0
    if os.name == "nt":
        creationflags = getattr(subprocess, "CREATE_NO_WINDOW", 0)

    process = subprocess.Popen(
        args,
        cwd=str(PROJECT_ROOT),
        env=command_env(),
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        encoding="utf-8",
        errors="replace",
        creationflags=creationflags,
    )

    CURRENT_PROCESS = process
    try:
        assert process.stdout is not None
        for line in process.stdout:
            if STOP_REQUESTED and process.poll() is None:
                process.terminate()
                append_log("error", "Đã gửi yêu cầu dừng tiến trình đang chạy.")
            text = line.rstrip()
            if text:
                append_log("output", text)

        return_code = process.wait()
        if STOP_REQUESTED:
            raise DemoStopped("Tác vụ đã được dừng theo yêu cầu.")
        if return_code != 0:
            raise RuntimeError(f"Lệnh thất bại với mã thoát {return_code}: {' '.join(args)}")
    finally:
        CURRENT_PROCESS = None


def read_rows(path: Path) -> list[dict[str, str]]:
    if not path.exists():
        return []
    with path.open("r", newline="", encoding="utf-8-sig") as handle:
        return list(csv.DictReader(handle))


def to_float(row: dict[str, str], key: str) -> float | None:
    try:
        value = row.get(key, "")
        return float(value) if value != "" else None
    except ValueError:
        return None


def to_int(value: Any) -> int:
    try:
        return int(float(value))
    except (TypeError, ValueError):
        return 0


def format_pct(value: float | None) -> str:
    if value is None:
        return "-"
    return f"{value * 100:.2f}%"


def count_csv_rows(path: Path) -> int:
    if not path.exists():
        return 0
    with path.open("r", encoding="utf-8-sig", errors="replace") as handle:
        return max(sum(1 for _ in handle) - 1, 0)

def latest_phase2_report_path() -> Path | None:
    report_dir = PROJECT_ROOT / "reports" / "experiment_logs"
    if not report_dir.exists():
        return None
    candidates = [
        path
        for path in report_dir.glob("*_train_profile_comparison*.md")
        if path.is_file()
        and path.suffix == ".md"
        and "_train_profile_comparison" in path.name
    ]
    candidates = sorted(
        candidates,
        key=lambda path: path.stat().st_mtime,
        reverse=True,
    )
    return candidates[0] if candidates else None

def project_relative(path: Path) -> str:
    try:
        return path.relative_to(PROJECT_ROOT).as_posix()
    except ValueError:
        return path.as_posix()


def metric_note(row: dict[str, str]) -> str:
    config = row.get("config", "")
    if config == "01_all_windows":
        return "Baseline v4: giữ mọi window, không đưa metadata clipping vào X."
    if config == "02_drop_clip_ratio_gt_5pct":
        return "Bỏ window bị clipping cao; nếu điểm giảm nghĩa là xóa dữ liệu làm mất tín hiệu có ích."
    if config == "03_keep_high_clip_flag":
        return "Giữ dữ liệu và thêm cờ high-clip để kiểm tra clipping có gây lệch mô hình không."
    if config == "01_original_full":
        return "Baseline v3/v4 đầy đủ, dùng 69 feature wavelet/thống kê."
    if config == "02_remove_dc":
        return "Trừ mean của từng window; kiểm tra mô hình có phụ thuộc offset DC không."
    if config == "03_rms_normalized":
        return "Chuẩn hóa theo RMS; nếu giảm mạnh thì biên độ/gõ lực đang mang thông tin."
    if config == "04_peak_normalized":
        return "Chuẩn hóa theo đỉnh tuyệt đối; kiểm tra phụ thuộc biên độ cực đại."
    if config == "05_drop_scale_dependent_features":
        return "Bỏ feature phụ thuộc biên độ; đo mức đóng góp của năng lượng/RMS/thống kê biên độ."
    return row.get("description", "")


def simplify_metrics(rows: list[dict[str, str]]) -> list[dict[str, Any]]:
    simplified: list[dict[str, Any]] = []
    for row in rows:
        simplified.append(
            {
                "config": row.get("config", ""),
                "name": row.get("display_name") or row.get("config", ""),
                "f1_macro_mean": to_float(row, "f1_macro_mean"),
                "accuracy_mean": to_float(row, "accuracy_mean"),
                "n_features": to_int(row.get("n_features")),
                "n_samples": to_int(row.get("n_samples")),
                "n_groups": to_int(row.get("n_groups")),
                "note": metric_note(row),
            }
        )
    return simplified


def summarize_inventory() -> dict[str, Any]:
    rows = read_rows(INVENTORY_CSV)
    total_samples = 0
    total_clip = 0
    signals = 0
    expected_windows = 0
    for row in rows:
        row_signals = to_int(row.get("actual_signal_count"))
        row_samples = to_int(row.get("n_samples_per_column"))
        row_total_samples = to_int(row.get("total_numeric_samples"))
        signals += row_signals
        expected_windows += to_int(row.get("expected_windows"))
        total_clip += to_int(row.get("clip_count"))
        total_samples += row_total_samples or (row_signals * row_samples)

    return {
        "raw_files": len(rows),
        "signals": signals,
        "expected_windows": expected_windows,
        "feature_rows": count_csv_rows(FEATURE_CSV),
        "overall_clip_ratio": (total_clip / total_samples) if total_samples else None,
    }


def check_hardening_in_code() -> dict[str, Any]:
    """Kiểm tra mã nguồn train_model_advanced.py để xác nhận các tính năng hardening."""
    script_path = PROJECT_ROOT / "src" / "models" / "train_model_advanced.py"
    if not script_path.exists():
        return {}
    
    code = script_path.read_text(encoding="utf-8")
    return {
        "whitelist_active": "get_expected_feature_columns" in code,
        "validation_active": "validate_feature_matrix" in code,
        "holdout_active": "build_holdout_split" in code,
        "label_standardized": "TARGET_COLUMN = 'label'" in code,
    }


def pp_delta(new_value: float | None, base_value: float | None) -> str:
    if new_value is None or base_value is None:
        return "-"
    return f"{(new_value - base_value) * 100:+.2f} pp"


def build_presentation_content(
    inventory: dict[str, Any],
    quality_rows: list[dict[str, Any]],
    normalization_rows: list[dict[str, Any]],
    hardening: dict[str, Any] | None,
) -> dict[str, Any]:
    original = find_config(normalization_rows, "01_original_full")
    rms = find_config(normalization_rows, "03_rms_normalized")
    drop_scale = find_config(normalization_rows, "05_drop_scale_dependent_features")
    all_windows = find_config(quality_rows, "01_all_windows")
    drop_clip = find_config(quality_rows, "02_drop_clip_ratio_gt_5pct")

    clipping_rows = read_rows(QUALITY_LABEL_CLIPPING)
    highest_clip = None
    if clipping_rows:
        highest_clip = max(
            clipping_rows,
            key=lambda row: float(row.get("high_clip_window_ratio") or 0),
        )

    baseline_f1 = (
        original.get("f1_macro_mean")
        if original
        else all_windows.get("f1_macro_mean") if all_windows else None
    )
    n_groups = (
        original.get("n_groups")
        if original
        else all_windows.get("n_groups") if all_windows else None
    )

    highlights = [
        {
            "label": "Feature windows",
            "value": f"{int(inventory.get('feature_rows') or 0):,}",
            "note": f"{int(inventory.get('signals') or 0):,} tín hiệu từ {int(inventory.get('raw_files') or 0)} file raw",
        },
        {
            "label": "Group-CV F1",
            "value": format_pct(baseline_f1),
            "note": f"{int(n_groups or 0):,} group, không trộn window cùng nguồn",
        },
        {
            "label": "Clipping cao nhất",
            "value": (
                format_pct(float(highest_clip.get("high_clip_window_ratio")))
                if highest_clip
                else "-"
            ),
            "note": (
                f"Lớp {highest_clip.get('label_name')} có nhiều window clip >5% nhất"
                if highest_clip
                else "Chưa có clipping_by_label.csv"
            ),
        },
        {
            "label": "Phụ thuộc biên độ",
            "value": pp_delta(
                drop_scale.get("f1_macro_mean") if drop_scale else None,
                baseline_f1,
            ),
            "note": "F1 khi bỏ feature năng lượng/RMS/thống kê biên độ",
        },
    ]

    weekly_changes = [
        "Đọc toàn bộ cột tín hiệu trong mỗi CSV thay vì chỉ dùng cột đầu tiên.",
        "Chuyển đánh giá chính sang Group CV để giảm rò rỉ giữa các window cùng nguồn.",
        "Bổ sung phân tích clipping tại ngưỡng -32768/32767 theo lớp và theo nguồn tín hiệu.",
        "Bổ sung ablation chuẩn hóa RMS/peak và loại feature phụ thuộc biên độ.",
    ]
    if hardening and hardening.get("metadata_current"):
        weekly_changes.append("Model artifact đã được train lại khớp với feature v3 hiện tại.")
    else:
        weekly_changes.append("Trang demo cảnh báo khi metadata/model cũ chưa khớp feature v3 hiện tại.")

    talking_points = []
    if baseline_f1 is not None:
        talking_points.append(
            f"Kết quả chính hiện nên báo cáo là Group-CV F1 macro {format_pct(baseline_f1)}, không dùng lại metric cũ theo window-level."
        )
    if all_windows and drop_clip:
        talking_points.append(
            "Bỏ window clipping cao làm F1 thay đổi "
            f"{pp_delta(drop_clip.get('f1_macro_mean'), all_windows.get('f1_macro_mean'))}; "
            "clipping là rủi ro dữ liệu cần kiểm soát, chưa phải bằng chứng nên bỏ hết dữ liệu clip."
        )
    if original and rms and drop_scale:
        talking_points.append(
            "RMS normalization và bỏ feature biên độ làm điểm giảm, nên năng lượng/biên độ có thông tin hữu ích nhưng cũng cần chuẩn hóa quy trình gõ/thu."
        )
    talking_points.append(
        "Kết luận nên nhấn mạnh: pipeline mới đáng tin hơn vì kiểm tra được nguồn rò rỉ, clipping và phụ thuộc biên độ."
    )

    return {
        "highlights": highlights,
        "weekly_changes": weekly_changes,
        "talking_points": talking_points,
    }


def build_recent_run_comparison(recent_runs: list[dict[str, str]]) -> dict[str, Any]:
    if len(recent_runs) < 2:
        return {"status": "missing", "reason": "Chưa đủ run history để so sánh."}

    candidates = [row for row in recent_runs if row.get("status") == "completed"]
    if len(candidates) < 2:
        return {"status": "missing", "reason": "Chưa có đủ run completed."}

    quick_gpu = [row for row in candidates if row.get("mode") == "quick" and row.get("run_tier") == "quick"]
    pair = list(reversed(quick_gpu[:2])) if len(quick_gpu) >= 2 else list(reversed(candidates[:2]))
    if len(pair) < 2:
        return {"status": "missing", "reason": "Không tìm được cặp run phù hợp."}

    first, second = pair[0], pair[1]
    metric_key = second.get("primary_metric", "holdout_f1_macro") or "holdout_f1_macro"
    metric_first = to_float(first, "primary_metric_value")
    metric_second = to_float(second, "primary_metric_value")
    runtime_first = to_float(first, "runtime_seconds")
    runtime_second = to_float(second, "runtime_seconds")

    first_protocol = str(first.get("split_protocol", "")).strip()
    second_protocol = str(second.get("split_protocol", "")).strip()
    comparable_reasons = []
    if first.get("dataset_signature") != second.get("dataset_signature"):
        comparable_reasons.append("dataset")
    if first.get("mode") != second.get("mode"):
        comparable_reasons.append("mode")
    if first.get("run_tier") != second.get("run_tier"):
        comparable_reasons.append("tier")
    if first.get("best_model") != second.get("best_model"):
        comparable_reasons.append("model")
    if first_protocol != second_protocol:
        comparable_reasons.append("protocol")

    comparable = not comparable_reasons
    metric_note = "Metric unchanged" if metric_first is not None and metric_second is not None and abs(metric_second - metric_first) < 1e-9 else "Metric changed"
    runtime_note = "Second run faster" if runtime_first is not None and runtime_second is not None and runtime_second < runtime_first else "Runtime unchanged or slower"

    warning = ""
    if not comparable:
        warning = "Runs are not directly comparable; check " + ", ".join(comparable_reasons) + "."
    elif not runtime_first or not runtime_second:
        warning = "Runtime comparison is incomplete because one or both runs are missing runtime_seconds."

    return {
        "status": "ok",
        "comparable": comparable,
        "metric_key": metric_key,
        "metric_first": metric_first,
        "metric_second": metric_second,
        "runtime_first": runtime_first,
        "runtime_second": runtime_second,
        "metric_note": metric_note,
        "runtime_note": runtime_note,
        "first": first,
        "second": second,
        "warning": warning,
        "report_grade_first": str(first.get("report_grade", "")).lower() == "true",
        "report_grade_second": str(second.get("report_grade", "")).lower() == "true",
    }


def collect_results() -> dict[str, Any]:
    quality_rows = simplify_metrics(read_rows(QUALITY_METRICS))
    normalization_rows = simplify_metrics(read_rows(NORMALIZATION_METRICS))
    inventory = summarize_inventory()

    hardening = None
    code_hardening = check_hardening_in_code()
    
    if TRAINING_METADATA.exists():
        try:
            with TRAINING_METADATA.open("r", encoding="utf-8") as f:
                meta = json.load(f)
                metadata_n_samples = to_int(
                    meta.get("n_samples_total", meta.get("n_samples"))
                )
                current_feature_rows = int(inventory.get("feature_rows") or 0)
                metadata_current = bool(
                    metadata_n_samples
                    and current_feature_rows
                    and metadata_n_samples == current_feature_rows
                )
                hardening = {
                    "best_model": meta.get("best_model", "N/A"),
                    "test_acc": (
                        meta.get("holdout_test_accuracy", "NaN")
                        if metadata_current
                        else "NaN"
                    ),
                    "test_f1": (
                        meta.get("holdout_test_f1_macro", "NaN")
                        if metadata_current
                        else "NaN"
                    ),
                    "whitelist": meta.get("feature_whitelist_prefixes", ["Raw_", "L1_", "L2_", "L3_"]),
                    "cv_strategy": meta.get("cv_strategy", "Group-aware"),
                    "n_samples_train": (
                        meta.get("n_samples_train", 0)
                        if metadata_current
                        else f"{metadata_n_samples} metadata rows"
                    ),
                    "n_samples_test": (
                        meta.get("n_samples_test", 0)
                        if metadata_current
                        else f"{current_feature_rows} current rows"
                    ),
                    "metadata_current": metadata_current,
                    "metadata_n_samples": metadata_n_samples,
                    "current_feature_rows": current_feature_rows,
                }
        except Exception:
            pass

    # Nếu file metadata cũ/lỗi nhưng code đã có hardening, tạo object hardening giả định
    if not hardening and code_hardening:
        hardening = {
            "best_model": "Đang huấn luyện...",
            "test_acc": 0,
            "test_f1": 0,
            "whitelist": ["Raw_", "L1_", "L2_", "L3_"],
            "cv_strategy": "StratifiedGroupKFold",
            "n_samples_train": "---",
            "n_samples_test": "---",
            "metadata_current": False,
            "metadata_n_samples": 0,
            "current_feature_rows": int(inventory.get("feature_rows") or 0),
        }

    if hardening:
        hardening.update(code_hardening)
        if not hardening.get("metadata_current"):
            hardening["holdout_active"] = False

    insights: list[str] = []
    if inventory["feature_rows"]:
        insights.append(
            "Pipeline v3 đã tạo "
            f"{inventory['feature_rows']:,} window feature từ {inventory['signals']:,} nguồn tín hiệu "
            f"trong {inventory['raw_files']} file raw."
        )

    original = find_config(normalization_rows, "01_original_full")
    remove_dc = find_config(normalization_rows, "02_remove_dc")
    rms = find_config(normalization_rows, "03_rms_normalized")
    peak = find_config(normalization_rows, "04_peak_normalized")
    drop_scale = find_config(normalization_rows, "05_drop_scale_dependent_features")
    if original:
        insights.append(
            "Baseline v4 đạt F1 macro "
            f"{format_pct(original['f1_macro_mean'])}, dùng Group CV để giảm rò rỉ giữa các window cùng nguồn."
        )
    if original and remove_dc:
        delta = (remove_dc["f1_macro_mean"] or 0) - (original["f1_macro_mean"] or 0)
        insights.append(
            "Remove DC gần như giữ nguyên kết quả "
            f"({format_pct(remove_dc['f1_macro_mean'])}, lệch {delta * 100:+.2f} điểm phần trăm), "
            "nên offset nền không phải nguồn chính của điểm số."
        )
    if rms and peak and drop_scale:
        insights.append(
            "RMS/peak normalization và bỏ feature phụ thuộc biên độ đều làm F1 giảm "
            f"({format_pct(rms['f1_macro_mean'])}, {format_pct(peak['f1_macro_mean'])}, "
            f"{format_pct(drop_scale['f1_macro_mean'])}); điều này cho thấy thông tin biên độ/năng lượng có ích nhưng cần kiểm soát khi thu dữ liệu mới."
        )

    all_windows = find_config(quality_rows, "01_all_windows")
    drop_clip = find_config(quality_rows, "02_drop_clip_ratio_gt_5pct")
    keep_flag = find_config(quality_rows, "03_keep_high_clip_flag")
    if all_windows and drop_clip and keep_flag:
        insights.append(
            "Với clipping, bỏ window clip >5% làm F1 giảm nhẹ "
            f"({format_pct(drop_clip['f1_macro_mean'])}), còn giữ cờ high-clip đạt "
            f"{format_pct(keep_flag['f1_macro_mean'])}; hiện tại clipping chưa phá vỡ kết quả nhưng vẫn là rủi ro cần theo dõi."
        )

    if hardening and hardening.get("metadata_current"):
        insights.append(
            f"Mô hình tốt nhất hiện tại là {hardening['best_model']}, "
            f"đạt Accuracy {hardening['test_acc']}% trên tập Test độc lập (Held-out)."
        )
        insights.append(
            "Pipeline đã được cứng hóa (Hardened) bằng Feature Whitelisting "
            f"({', '.join(hardening['whitelist'])}) để triệt tiêu rò rỉ metadata."
        )
    elif hardening:
        insights.append(
            "models/training_metadata.json không khớp với feature v3 hiện tại "
            f"({hardening.get('metadata_n_samples', 0)} metadata rows vs "
            f"{hardening.get('current_feature_rows', 0)} feature rows), nên không hiển thị "
            "metric holdout cũ như kết quả hiện tại."
        )
        insights.append(
            "Code train_model_advanced.py đã có hardening checks, nhưng cần train lại "
            "model để tạo metadata/model artifact khớp với bộ feature hiện tại."
        )

    presentation = build_presentation_content(
        inventory,
        quality_rows,
        normalization_rows,
        hardening,
    )

    recent_runs = load_run_history(PROJECT_ROOT, limit=None)
    comparison = build_recent_run_comparison(recent_runs)
    phase2_report = latest_phase2_report_path()

    return {
        "inventory": inventory,
        "quality": quality_rows,
        "normalization": normalization_rows,
        "hardening": hardening,
        "insights": insights,
        "recent_runs": recent_runs,
        "comparison": comparison,
        "phase2_report_path": project_relative(phase2_report) if phase2_report else "",
        **presentation,
        "charts": {
            "quality": QUALITY_CHART,
            "normalization": NORMALIZATION_CHART,
        },
    }


def find_config(rows: list[dict[str, Any]], config: str) -> dict[str, Any] | None:
    for row in rows:
        if row.get("config") == config:
            return row
    return None


def ensure_results_loaded() -> None:
    with STATE_LOCK:
        should_load = not STATE["running"] and not STATE.get("results")
    if not should_load:
        return
    try:
        update_state(results=collect_results())
    except Exception as exc:  # noqa: BLE001
        append_log("error", f"Không đọc được artifact hiện có: {exc}")


def run_quick_demo() -> None:
    run_command(
        "Kiểm tra dependency",
        "Bước này kiểm tra các thư viện ML cần thiết đã import được hay chưa.",
        [str(PYTHON_EXE), "-c", DEPENDENCY_CHECK_CODE],
    )
    run_command(
        "Kiểm tra cú pháp Python",
        "Bước này compile nhanh các script chính để phát hiện lỗi cú pháp trước khi demo.",
        [str(PYTHON_EXE), "-c", SYNTAX_CHECK_CODE],
    )
    stage(
        "Đọc kết quả có sẵn",
        "Chế độ báo cáo hiện có không train lại; nó đọc metrics_summary.csv và các artifact v4 đã được tái tạo trước đó.",
    )
    results = collect_results()
    update_state(results=results)
    for item in results.get("insights", []):
        append_log("explain", item)


def run_advanced_full_rebuild_demo() -> None:
    append_log(
        "explain",
        "Chế độ full sẽ tái chạy pipeline chuẩn. Thời gian có thể hơn 30 phút, đặc biệt ở normalization ablation.",
    )
    run_command(
        "Kiểm tra dependency",
        "Nếu thiếu numpy, pandas, PyWavelets, sklearn hoặc matplotlib thì pipeline ML sẽ dừng tại đây.",
        [str(PYTHON_EXE), "-c", DEPENDENCY_CHECK_CODE],
    )
    run_command(
        "Extract feature v3",
        "Đọc mọi cột tín hiệu trong data/raw, cắt thành window 2048 mẫu và tạo 69 feature cho mỗi window.",
        [str(PYTHON_EXE), "src/features/extract_features_v3_all_columns.py"],
    )
    run_command(
        "Clipping ablation",
        "Kiểm tra rủi ro tín hiệu bị chạm ngưỡng -32768/32767 bằng ba cấu hình: giữ tất cả, bỏ window clip cao, và thêm cờ high-clip.",
        [str(PYTHON_EXE), "src/utils/analyze_clipping_v3.py"],
    )
    run_command(
        "Normalization ablation",
        "Tái trích feature dưới các phép chuẩn hóa tín hiệu để xem mô hình có phụ thuộc biên độ/gõ lực hay không.",
        [
            str(PYTHON_EXE),
            "experiments/v4_signal_normalization_ablation/run_signal_normalization_ablation.py",
        ],
    )
    run_command(
        "Huấn luyện Hardened Model",
        "Bước cuối cùng huấn luyện mô hình tốt nhất với các cơ chế bảo vệ nghiêm ngặt: whitelist, validation và tập test độc lập.",
        [str(PYTHON_EXE), "src/models/train_model_advanced.py", "--models", "rf,xgb"],
    )
    stage(
        "Đọc kết quả mới",
        "Sau khi chạy xong, app đọc lại metrics_summary.csv để giải thích kết quả cuối.",
    )
    results = collect_results()
    update_state(results=results)
    for item in results.get("insights", []):
        append_log("explain", item)

def run_training_demo(train_profile: str, models: str, label: str) -> None:
    is_gpu = train_profile.endswith("_gpu")
    is_full = train_profile.startswith("full_")
    append_log(
        "explain",
        f"{label}: --train-profile {train_profile}, --models {models}. "
        "GPU chỉ áp dụng cho XGBoost; RF/SVM/preprocessing vẫn dùng CPU.",
    )
    if is_full:
        append_log(
            "explain",
            "Full CPU/GPU là ứng viên report-grade mạnh hơn nếu metadata, warnings và audit trail đầy đủ. "
            "Nút web này không tự rebuild feature/clipping/normalization ablation.",
        )
    else:
        append_log(
            "explain",
            "Quick CPU/GPU chỉ là exploration/demo nhanh, không dùng như bằng chứng cuối trong báo cáo.",
        )
    if is_gpu:
        append_log("explain", "GPU profile chỉ chuyển XGBoost sang CUDA; các phần còn lại không chạy trên GPU.")

    experiment_slug = f"web-{train_profile}"
    run_command(
        f"Huấn luyện Hardened Model - {label}",
        "Train with group-aware split, feature validation, holdout test, and run-history logging.",
        [
            str(PYTHON_EXE),
            "src/models/train_model_advanced.py",
            "--train-profile",
            train_profile,
            "--models",
            models,
            "--experiment-slug",
            experiment_slug,
            "--run-note",
            f"Started from local web demo: {label}",
        ],
    )
    run_command(
        "Tạo Phase 2 train profile comparison report",
        "Sau khi train thành công, tạo Markdown report so sánh quick_cpu, quick_gpu, full_cpu, full_gpu.",
        [str(PYTHON_EXE), "src/evaluation/compare_train_profiles.py"],
    )
    phase2_report = latest_phase2_report_path()
    if phase2_report:
        append_log("output", f"Phase 2 comparison report: {project_relative(phase2_report)}")
    stage(
        "Đọc kết quả mới",
        "Sau khi train xong, app đọc lại metadata, run history và Phase 2 report để hiển thị kết quả báo cáo.",
    )
    results = collect_results()
    if phase2_report:
        results["phase2_report_path"] = project_relative(phase2_report)
    update_state(results=results)
    for item in results.get("insights", []):
        append_log("explain", item)
def job_runner(mode: str) -> None:
    reset_for_job(mode)
    started = time.perf_counter()
    try:
        MPLCONFIG_DIR.mkdir(parents=True, exist_ok=True)
        if mode == "quick":
            mode = "report"
            update_state(mode=mode, mode_label=RUN_MODES[mode]["label"])
        elif mode == "full":
            mode = "train_full_cpu"
            update_state(mode=mode, mode_label=RUN_MODES[mode]["label"])

        if mode == "report":
            run_quick_demo()
        elif mode in RUN_MODES:
            config = RUN_MODES[mode]
            run_training_demo(
                train_profile=str(config["train_profile"]),
                models=str(config["models"]),
                label=str(config["label"]),
            )
        else:
            raise RuntimeError(f"Chế độ demo không hợp lệ: {mode}")

        elapsed = time.perf_counter() - started
        stage("Hoàn tất", f"{RUN_MODES.get(mode, {}).get('label', mode)} đã chạy xong trong {elapsed:.1f} giây.")
        update_state(running=False, ended_at=iso_now(), error=None)
    except DemoStopped as exc:
        results = collect_results()
        update_state(
            running=False,
            ended_at=iso_now(),
            current_stage="Đã dừng",
            error=None,
            results=results,
        )
        append_log("stage", "Đã dừng")
        append_log("explain", str(exc))
    except Exception as exc:  # noqa: BLE001
        append_log("error", str(exc))
        append_log("error", traceback.format_exc())
        try:
            update_state(results=collect_results())
        except Exception:
            pass
        update_state(
            running=False,
            ended_at=iso_now(),
            current_stage="Có lỗi",
            error=str(exc),
        )


class DemoHandler(BaseHTTPRequestHandler):
    server_version = "DurianDemo/1.0"

    def log_message(self, format: str, *args: Any) -> None:  # noqa: A003
        return

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        if parsed.path == "/":
            self.send_bytes(HTML.encode("utf-8"), "text/html; charset=utf-8")
            return
        if parsed.path == "/api/status":
            ensure_results_loaded()
            self.send_json(snapshot_state())
            return
        if parsed.path == "/artifact":
            self.send_artifact(parsed.query)
            return
        self.send_error(HTTPStatus.NOT_FOUND)

    def do_POST(self) -> None:
        parsed = urlparse(self.path)
        if parsed.path == "/api/run":
            self.start_job()
            return
        if parsed.path == "/api/stop":
            self.stop_job()
            return
        self.send_error(HTTPStatus.NOT_FOUND)

    def read_json_body(self) -> dict[str, Any]:
        length = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(length) if length else b"{}"
        try:
            return json.loads(raw.decode("utf-8"))
        except json.JSONDecodeError:
            return {}

    def start_job(self) -> None:
        body = self.read_json_body()
        mode = body.get("mode")
        if mode == "quick":
            mode = "report"
        elif mode == "full":
            mode = "train_full_cpu"
        if mode not in RUN_MODES:
            allowed = ", ".join(RUN_MODES)
            self.send_json({"error": f"Mode phải là một trong: {allowed}."}, HTTPStatus.BAD_REQUEST)
            return

        with STATE_LOCK:
            running = bool(STATE["running"])
        if running:
            self.send_json({"error": "Một demo khác đang chạy."}, HTTPStatus.CONFLICT)
            return

        thread = threading.Thread(target=job_runner, args=(mode,), daemon=True)
        thread.start()
        self.send_json({"ok": True, "mode": mode, "mode_label": RUN_MODES[mode]["label"]})

    def stop_job(self) -> None:
        global STOP_REQUESTED
        STOP_REQUESTED = True
        process = CURRENT_PROCESS
        if process is not None and process.poll() is None:
            process.terminate()
        append_log("stage", "Người dùng đã yêu cầu dừng tác vụ.")
        self.send_json({"ok": True})

    def send_artifact(self, query: str) -> None:
        params = parse_qs(query)
        rel_path = params.get("path", [""])[0]
        try:
            artifact = safe_project_path(rel_path)
        except ValueError:
            self.send_error(HTTPStatus.BAD_REQUEST)
            return
        if not artifact.exists() or not artifact.is_file():
            self.send_error(HTTPStatus.NOT_FOUND)
            return
        mime_type = mimetypes.guess_type(str(artifact))[0] or "application/octet-stream"
        self.send_bytes(artifact.read_bytes(), mime_type)

    def send_json(self, payload: dict[str, Any], status: HTTPStatus = HTTPStatus.OK) -> None:
        self.send_bytes(
            json.dumps(payload, ensure_ascii=False).encode("utf-8"),
            "application/json; charset=utf-8",
            status,
        )

    def send_bytes(
        self,
        payload: bytes,
        content_type: str,
        status: HTTPStatus = HTTPStatus.OK,
    ) -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(payload)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(payload)


def safe_project_path(rel_path: str) -> Path:
    candidate = (PROJECT_ROOT / rel_path).resolve()
    root = PROJECT_ROOT.resolve()
    if candidate != root and root not in candidate.parents:
        raise ValueError(f"Path ngoài project root: {rel_path}")
    return candidate


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run the local durian ML demo dashboard.")
    parser.add_argument("--host", default="127.0.0.1", help="Host bind address.")
    parser.add_argument("--port", type=int, default=DEFAULT_PORT, help="Port for the local web app.")
    return parser.parse_args()


def safe_print(message: str) -> None:
    try:
        if sys.stdout is not None:
            print(message, flush=True)
    except Exception:
        pass


def server_log(message: str) -> None:
    try:
        SERVER_LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
        with SERVER_LOG_PATH.open("a", encoding="utf-8") as handle:
            handle.write(f"[{iso_now()}] {message}\n")
    except Exception:
        pass


def main() -> None:
    args = parse_args()
    update_state(project_root=str(PROJECT_ROOT), python=str(PYTHON_EXE))
    server_log(f"Starting server on {args.host}:{args.port}")
    server = ThreadingHTTPServer((args.host, args.port), DemoHandler)
    url = f"http://{args.host}:{args.port}"
    safe_print(f"Durian ML Local Demo is running at {url}")
    safe_print("Press Ctrl+C to stop.")
    server_log(f"Server ready at {url}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        safe_print("\nStopping local demo server.")
        server_log("Server stopped by KeyboardInterrupt")
    finally:
        server.server_close()


if __name__ == "__main__":
    try:
        main()
    except Exception:
        server_log("Fatal startup error:")
        server_log(traceback.format_exc())
        raise


