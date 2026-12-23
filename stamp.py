# Copyright 2026 Khozhijon
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
"""Stamp: the engineering-review layer on top of the custom-openai agent loop.

A licensed engineer does not stamp a package because the drafter says it is
done. Stamp adds six layers (rules, anchor, contract, gate, persistence audit,
cold review), each one switchable by an environment variable so its effect can
be measured. Rules, anchor and gate cost no model call (the gate is a script).
The layers, numbered as in the writeup, are the checks a reviewing engineer would
make; this file holds layers 2 to 5:

0. Rules (STAMP_PROMPT) and 1. Anchor (STAMP_ANCHOR) live in serve.py.
2. Contract (STAMP_CONTRACT): before work starts, the model turns the task
   text into a checklist of deliverables (path, format) and requirements
   (hard constraints first). The checklist is pinned into the conversation.
3. Gate (STAMP_GATE): when the agent says it is done, a deterministic script
   in the task container checks that every deliverable exists, is non-empty
   and opens in its format (zip, xlsx, docx, json, py, pdf, ifc, csv).
4. Persistence audit (STAMP_PERSIST): if over half the time is left, the agent
   audits every checklist item with evidence and fixes failures (up to 2 rounds).
5. Cold review (STAMP_REVIEW): a fresh conversation with bash and file reading
   (told not to write; the prompt, not the code, enforces that) and no memory of
   the work re-derives the most consequential numbers and checks each
   requirement. Its defects go back to the agent for one more pass.

Nothing here looks at a task's name or grader; every check works from the
task text and the files the agent wrote.
"""

from __future__ import annotations

import json
import os
import re
import shlex
from typing import Any, TYPE_CHECKING

if TYPE_CHECKING:  # pragma: no cover
  from serve import Agent


def flag(name: str, default: str = "1") -> bool:
  return os.environ.get(name, default).strip().lower() not in (
      "0",
      "false",
      "no",
      "off",
      "",
  )


CONTRACT = flag("STAMP_CONTRACT")
GATE = flag("STAMP_GATE")
REVIEW = flag("STAMP_REVIEW")
REVIEW_ROUNDS = int(os.environ.get("STAMP_REVIEW_ROUNDS", "1"))
GATE_ROUNDS = int(os.environ.get("STAMP_GATE_ROUNDS", "2"))
REVIEW_TURNS = int(os.environ.get("STAMP_REVIEW_TURNS", "30"))
# persistence: while more than PERSIST_LEFT of the task's time remains, a
# "done" is answered with a requirement-by-requirement audit (at most
# PERSIST_ROUNDS times)
PERSIST = flag("STAMP_PERSIST")
PERSIST_ROUNDS = int(os.environ.get("STAMP_PERSIST_ROUNDS", "2"))
PERSIST_LEFT = float(os.environ.get("STAMP_PERSIST_LEFT", "0.5"))
# the review runs only with at least this many minutes left; it may use up to
# REVIEW_SHARE of the time left (and at most REVIEW_MAX_MIN minutes)
REVIEW_MIN_LEFT_MIN = float(os.environ.get("STAMP_REVIEW_MIN_LEFT_MIN", "20"))
REVIEW_SHARE = float(os.environ.get("STAMP_REVIEW_SHARE", "0.25"))
REVIEW_MAX_MIN = float(os.environ.get("STAMP_REVIEW_MAX_MIN", "45"))

ENGINEERING_RULES = """

Engineering practice (a licensed reviewer will check this work):
- Satisfy every hard constraint (safety, code limits, feasibility, clashes) before optimizing anything else: one \
broken hard constraint caps the grade of that item far below a plain compliant design.
- Read the project files themselves (drawings, specs, schedules, spreadsheets, models), not only the task text. \
Where two sources disagree, say which governs and why (latest revision, more specific document, code minimum).
- Do every calculation in a script you save in the working directory, with units in variable names or comments. \
Check each result's order of magnitude and units before using it.
- Cite the code clause, table or document (sheet, section, cell) behind each design value, and list your \
assumptions explicitly in the deliverable.
- Follow the requested output format exactly: file names, paths, columns, keys, units and number formats.
- Do not stop early: if time remains, verify the numbers that drive the conclusion a second, independent way."""

CONTRACT_PROMPT = """Before any work, turn the task above into a checklist. Answer with JSON only, no prose:
{"deliverables": [{"path": "<exact path or file name from the task>", "format": "<file type>", \
"must_contain": ["<required section, field, sheet, key or value>"]}],
 "hard_constraints": ["<each safety, code, feasibility or format rule that must hold>"],
 "requirements": ["<every other explicit requirement: quantities to compute, units, decisions to state>"],
 "inputs_to_read": ["<files, folders or task tools the task points to>"]}
Copy paths exactly as written in the task. Leave a list empty rather than guessing."""

REVIEW_SYSTEM = """You are the checking engineer on a project. A colleague says the task below is finished. You did \
not see their work: check it cold, the way a licensed reviewer checks a package before stamping it. Your tools \
(bash, read_file) act in the project's Linux container (start in {workdir}); there is no internet. Do NOT create, \
edit or delete any file: you only read and compute (python3 one-liners or scripts written under /tmp are fine).

Check, in this order:
1. Every deliverable exists at the required path, opens, and has the required format and content.
2. Every hard constraint holds. Re-derive the 3 to 5 numbers that drive the conclusion independently, from the \
project files, with your own calculation; compare with what the deliverable states (units, factors, code clauses).
3. Every other explicit requirement in the task is answered.

Open the deliverables yourself (unzip -l, python3 with openpyxl, pdftotext, head): check every required file, \
sheet, column name, layer and section by name, exactly as the task spells them.

You have at most {turns} tool calls. Then answer with JSON only:
{{"verdict": "pass" or "fix", "checked": [{{"item": "<requirement>", "status": "verified" or "failed" or \
"unchecked", "evidence": "<what you saw>"}}], "defects": [{{"severity": "high" or "medium" or "low", "what": \
"<the problem>", "evidence": "<file, value or line that shows it>", "fix": "<what to change>"}}]}}
High = wrong number, broken constraint, missing or unreadable deliverable, wrong file/sheet/column/section name. \
Answer "pass" only if every hard constraint and every required file, sheet and column is "verified" with evidence; \
anything you could not verify is a defect. Report only defects you saw evidence for."""

PERSIST_PROMPT = """You still have about {minutes} minutes, {share}% of this task's time. Do not stop yet: a \
licensed reviewer will check every item. Audit your work against the task now:
1. List every deliverable, hard constraint and requirement from the task (use the checklist above) and, for each, \
show evidence from the files (open them with tools now) that it is met, or say it is not.
2. Fix every item that is missing, wrong or unverified, starting with hard constraints and exact file, sheet, \
column and section names. Re-derive the numbers that drive the design a second, independent way.
3. Re-check the deliverables, then give your final summary."""

GATE_SCRIPT = r'''
import json, os, sys, zipfile
res = []
for p in json.loads(sys.argv[1]):
    r = {"path": p}
    try:
        if p.endswith("/"):
            if not os.path.isdir(p):
                r["problem"] = "folder missing"
            else:
                files = [os.path.join(d, f) for d, _, fs in os.walk(p) for f in fs]
                if not files:
                    r["problem"] = "folder is empty"
                else:
                    r["ok"] = "%d files" % len(files)
            res.append(r); continue
        if not os.path.exists(p):
            r["problem"] = "file missing"; res.append(r); continue
        n = os.path.getsize(p)
        if n == 0:
            r["problem"] = "file is empty"; res.append(r); continue
        ext = os.path.splitext(p)[1].lower()
        if ext in (".zip", ".xlsx", ".xlsm", ".docx", ".pptx"):
            with zipfile.ZipFile(p) as z:
                bad = z.testzip()
                if bad: raise ValueError("corrupt member " + bad)
                if ext == ".zip":
                    names = z.namelist()
                    r["contents"] = names[:40]
                    if not names: raise ValueError("zip has no files")
            if ext in (".xlsx", ".xlsm"):
                try:
                    import openpyxl
                    wb = openpyxl.load_workbook(p, read_only=True)
                    r["sheets"] = wb.sheetnames
                except ImportError:
                    pass
            if ext == ".docx":
                try:
                    import docx
                    d = docx.Document(p)
                    r["paragraphs"] = len(d.paragraphs)
                except ImportError:
                    pass
        elif ext == ".json":
            json.load(open(p))
        elif ext == ".py":
            import py_compile
            py_compile.compile(p, cfile="/tmp/_stamp_gate.pyc", doraise=True)
        elif ext == ".pdf":
            if open(p, "rb").read(5) != b"%PDF-": raise ValueError("not a PDF header")
        elif ext == ".ifc":
            head = open(p, "rb").read(2000)
            if b"ISO-10303-21" not in head: raise ValueError("no ISO-10303-21 header")
        elif ext == ".csv":
            import csv
            rows = list(csv.reader(open(p, newline="")))
            if len(rows) < 2: raise ValueError("csv has fewer than 2 rows")
        r["ok"] = "%d bytes" % n
    except Exception as e:
        r["problem"] = "%s: %s" % (type(e).__name__, str(e)[:200])
    res.append(r)
print(json.dumps(res))
'''


def parse_json(text: str) -> dict[str, Any] | None:
  """Returns the first JSON object in `text` (fenced or bare), else None."""
  text = re.sub(r"```(?:json)?", "", text or "")
  decoder = json.JSONDecoder()
  start = text.find("{")
  while start != -1:
    try:
      value, _ = decoder.raw_decode(text, start)
      if isinstance(value, dict):
        return value
    except json.JSONDecodeError:
      pass
    start = text.find("{", start + 1)
  return None


def normalize_contract(contract: Any) -> dict[str, Any]:
  """Coerces a model-written contract to the shape the checks expect.

  Well-formed contracts pass through unchanged. A bare path string becomes a
  deliverable, anything unusable is dropped, so a malformed reply from a weak
  model can no longer raise inside the harness.
  """
  if not isinstance(contract, dict):
    return {}
  out = dict(contract)
  items = out.get("deliverables")
  if isinstance(items, (str, dict)):
    items = [items]
  fixed = []
  for item in items if isinstance(items, list) else []:
    if isinstance(item, str):
      item = {"path": item}
    if isinstance(item, dict):
      fixed.append(item)
  out["deliverables"] = fixed
  for key in ("hard_constraints", "requirements", "inputs_to_read"):
    value = out.get(key)
    if isinstance(value, str):
      value = [value]
    out[key] = value if isinstance(value, list) else []
  return out


def grounded_paths(contract: dict[str, Any], instruction: str, workdir: str) -> list[str]:
  """Deliverable paths from the contract that the task text really names.

  A path counts when it, or its file name, appears in the task text, so a
  hallucinated path never blocks the agent. Relative paths are resolved
  against the working directory.
  """
  out: list[str] = []
  for item in contract.get("deliverables") or []:
    path = str((item or {}).get("path") or "").strip().strip("`'\"")
    if not path or any(c in path for c in "*?<>{}"):
      continue
    name = path.rstrip("/").rsplit("/", 1)[-1]
    if path not in instruction and (not name or name not in instruction):
      continue
    if not path.startswith("/"):
      path = workdir.rstrip("/") + "/" + path
    if path not in out:
      out.append(path)
  return out


ANCHOR_RE = re.compile(r"[Ww]orking (?:in|directory(?: is)?:?) `(/[^`\s]+)`")


async def anchor(agent: "Agent") -> str | None:
  """Points the agent at the project folder the task text names.

  The evaluator's exec runs in `session.workdir` (often a parent folder like
  /filesystem), while the task says "You are working in `/filesystem/<task>`".
  Weak models then write `output/...` relative to the wrong folder and the
  grader sees nothing. When the named folder exists, it becomes the workdir
  for relative paths, the system prompt, the gate, and every bash call.
  """
  if not flag("STAMP_ANCHOR"):
    return None
  m = ANCHOR_RE.search(agent.session.instruction or "")
  if not m:
    return None
  folder = m.group(1).rstrip("/")
  if folder == agent.session.workdir.rstrip("/"):
    return None
  try:
    r = await agent.session.exec(f"test -d {shlex.quote(folder)} && echo OK", 30)
  except Exception:  # pylint: disable=broad-except
    return None
  if "OK" not in (r.get("output") or ""):
    return None
  agent.session.workdir = folder
  return folder


def checklist_text(contract: dict[str, Any]) -> str:
  """Renders the contract as a short checklist message."""
  lines = ["Checklist the harness extracted from the task (keep it in view; tick it off before you finish):"]
  for item in contract.get("deliverables") or []:
    item = item or {}
    extra = "; ".join(str(x) for x in item.get("must_contain") or [])
    lines.append(
        f"- DELIVERABLE {item.get('path')} ({item.get('format', '?')})"
        + (f": {extra}" if extra else "")
    )
  for key, label in (
      ("hard_constraints", "HARD"),
      ("requirements", "REQ"),
      ("inputs_to_read", "READ"),
  ):
    for x in contract.get(key) or []:
      lines.append(f"- {label}: {x}")
  return "\n".join(lines)


class Stamp:
  """Contract, gate and cold review around one `Agent` run."""

  def __init__(self, agent: "Agent"):
    self.agent = agent
    self.contract: dict[str, Any] = {}
    self.paths: list[str] = []
    self.gate_rounds = 0
    self.review_rounds = 0
    self.persist_rounds = 0
    self.total_sec = agent.session.time_left()
    self.stats: dict[str, Any] = {
        "contract": CONTRACT,
        "gate": GATE,
        "review": REVIEW,
        "persist": PERSIST,
        "persist_rounds": 0,
        "gate_failures": [],
        "review_defects": [],
    }

  async def log(self, text: str) -> None:
    await self.agent.session.log(f"stamp: {text}")

  # 1. contract ---------------------------------------------------------------

  async def make_contract(self) -> None:
    """Asks for the checklist and pins it after the task message."""
    if not CONTRACT:
      return
    agent = self.agent
    instruction = agent.session.instruction
    messages = agent.messages[:2] + [{"role": "user", "content": CONTRACT_PROMPT}]
    contract: dict[str, Any] = {}
    for attempt in range(2):
      try:
        reply = await agent.side_call(messages, max_turn_share=0.05)
      except Exception as exc:  # pylint: disable=broad-except
        await self.log(f"contract failed: {str(exc)[:200]}")
        reply = ""
      raw = parse_json(reply)
      contract = normalize_contract(raw) if raw else {}
      if contract:
        break
      await self.log(f"contract: no JSON in reply {attempt + 1}: {(reply or '')[:160]!r}")
      messages = messages + [
          {"role": "assistant", "content": reply or "(empty)"},
          {"role": "user", "content": "Reply with ONLY the JSON object described above: no prose, no code fence."},
      ]
    if not contract:
      # fall back to the output paths the task text itself names, so the gate
      # still checks that the deliverables exist
      found = re.findall(r"`([^`\s]*(?:output|submission)[^`\s]*\.[A-Za-z0-9]{2,5})`", instruction)
      contract = {"deliverables": [{"path": p} for p in dict.fromkeys(found)]}
      await self.log(f"contract: fallback to {len(found)} output path(s) named in the task")
      if not found:
        return
    self.contract = contract
    self.paths = grounded_paths(contract, instruction, agent.session.workdir)
    self.stats["deliverables"] = self.paths
    await self.log(f"contract: {len(self.paths)} deliverable path(s): {self.paths}")
    agent.messages.append({"role": "user", "content": checklist_text(contract)})

  # 2. gate -------------------------------------------------------------------

  async def gate(self) -> str | None:
    """Checks deliverables in the container; returns feedback or None."""
    if not GATE or not self.paths or self.gate_rounds >= GATE_ROUNDS:
      return None
    session = self.agent.session
    command = (
        "python3 - "
        + shlex.quote(json.dumps(self.paths))
        + " <<'STAMP_GATE_EOF'\n"
        + GATE_SCRIPT
        + "\nSTAMP_GATE_EOF"
    )
    try:
      result = await session.exec(command, 120)
    except Exception as exc:  # pylint: disable=broad-except
      await self.log(f"gate could not run: {str(exc)[:200]}")
      return None
    output = (result.get("output") or "").strip()
    try:
      rows = json.loads(output.splitlines()[-1])
    except (json.JSONDecodeError, IndexError):
      await self.log(f"gate output unreadable: {output[:300]}")
      return None
    problems = [r for r in rows if r.get("problem")]
    await self.log(f"gate: {len(rows) - len(problems)} ok, {len(problems)} problem(s)")
    if not problems:
      return None
    self.gate_rounds += 1
    self.stats["gate_failures"].append(problems)
    lines = "\n".join(f"- {r['path']}: {r['problem']}" for r in problems)
    return (
        "The harness checked your deliverables and found problems:\n"
        f"{lines}\nFix them (write each deliverable at exactly the path the task gives, in a readable file of "
        "that format), check again, then give your final summary."
    )

  # 3. cold review -------------------------------------------------------------

  async def review(self, summary: str) -> str | None:
    """Runs the cold reviewer; returns feedback for the agent or None."""
    if not REVIEW or self.review_rounds >= REVIEW_ROUNDS:
      return None
    agent = self.agent
    left = agent.session.time_left()
    if left is not None and left < REVIEW_MIN_LEFT_MIN * 60 + agent.finish_margin:
      await self.log(f"review skipped: {int(left // 60)} min left")
      return None
    budget = None if left is None else min(REVIEW_MAX_MIN * 60, left * REVIEW_SHARE)
    self.review_rounds += 1
    brief = (
        "TASK GIVEN TO YOUR COLLEAGUE:\n"
        + agent.session.instruction
        + ("\n\n" + checklist_text(self.contract) if self.contract else "")
        + "\n\nTHEIR SUMMARY OF WHAT THEY DELIVERED:\n"
        + (summary or "(none)")[:6000]
    )
    messages = [
        {
            "role": "system",
            "content": REVIEW_SYSTEM.format(workdir=agent.session.workdir, turns=REVIEW_TURNS),
        },
        {"role": "user", "content": brief},
    ]
    try:
      text = await agent.side_loop(messages, budget_sec=budget, max_calls=REVIEW_TURNS)
    except Exception as exc:  # pylint: disable=broad-except
      await self.log(f"review failed: {str(exc)[:200]}")
      return None
    verdict = parse_json(text) or {}
    defects = [
        d
        for d in verdict.get("defects") or []
        if isinstance(d, dict) and str(d.get("severity", "")).lower() in ("high", "medium")
    ]
    self.stats["review_defects"].append(defects)
    await self.log(f"review: verdict {verdict.get('verdict')!r}, {len(defects)} high/medium defect(s)")
    if not defects:
      return None
    lines = "\n".join(
        f"- [{d.get('severity')}] {d.get('what')} (evidence: {d.get('evidence')}; fix: {d.get('fix')})"
        for d in defects[:12]
    )
    return (
        "A checking engineer reviewed your deliverables cold and reports these defects:\n"
        f"{lines}\nVerify each one yourself (the reviewer can be wrong). Fix the real ones in the deliverables, "
        "re-run your checks, then give your final summary."
    )

  def persist(self) -> str | None:
    """Sends the agent back to audit its work while much time remains."""
    if not PERSIST or self.persist_rounds >= PERSIST_ROUNDS or not self.total_sec:
      return None
    left = self.agent.session.time_left()
    if left is None or left < PERSIST_LEFT * self.total_sec:
      return None
    self.persist_rounds += 1
    self.stats["persist_rounds"] = self.persist_rounds
    return PERSIST_PROMPT.format(
        minutes=int(left // 60), share=int(100 * left / self.total_sec)
    )

  async def on_done(self, summary: str) -> str | None:
    """Called when the agent stops; returns a message that sends it back."""
    feedback = await self.gate()
    if feedback:
      return feedback
    feedback = self.persist()
    if feedback:
      await self.log(f"persist: round {self.persist_rounds}")
      return feedback
    feedback = await self.review(summary)
    if feedback:
      return feedback
    await self.log("summary " + json.dumps(self.stats)[:1500])
    return None
