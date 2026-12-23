"""Offline end-to-end test of the Stamp control flow (no Docker, no model key, no sockets).

Runs serve.Agent in-process with a scripted model (fake streamed chat
completions) and a fake session that runs exec/read/write in a temp folder.
It checks that: the contract is extracted (and a path the task never names is
dropped), the gate catches an empty deliverable, the cold reviewer runs with
bash and read_file only, its defect goes back to the agent, and the run ends.

Run: .venv/bin/python tests/mock_run.py
"""

import asyncio
import json
import os
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

TASK = (
    "Compute the factored load for a beam with dead load 2 kN/m and live load 3 kN/m "
    "(LRFD 1.2D + 1.6L) and write the result to out/report.md with the value in kN/m."
)

calls_seen = []


def script(body):
  """Decides the scripted model's next turn from the request body."""
  msgs = body["messages"]
  system = msgs[0]["content"] if isinstance(msgs[0]["content"], str) else json.dumps(msgs[0]["content"])
  last = msgs[-1]
  last_text = last.get("content") if isinstance(last.get("content"), str) else json.dumps(last.get("content"))
  tools = [t["function"]["name"] for t in body.get("tools") or []]
  if "Before any work, turn the task" in (last_text or ""):
    calls_seen.append("contract")
    return {"text": json.dumps({
        "deliverables": [{"path": "out/report.md", "format": "markdown", "must_contain": ["factored load in kN/m"]},
                         {"path": "/hallucinated/nowhere.xlsx", "format": "xlsx"}],
        "hard_constraints": ["use 1.2D + 1.6L"],
        "requirements": ["state value in kN/m"],
        "inputs_to_read": []})}
  if "checking engineer" in system:
    calls_seen.append("review:" + ",".join(sorted(tools)))
    if last["role"] == "user" and "Stop checking" not in (last_text or "") and not any(m["role"] == "tool" for m in msgs):
      return {"call": ("bash", {"command": "cat out/report.md"})}
    return {"text": json.dumps({"verdict": "fix", "defects": [
        {"severity": "high", "what": "units missing", "evidence": "out/report.md", "fix": "add kN/m"}]})}
  # main agent
  n_feedback = sum(1 for m in msgs if m["role"] == "user" and "harness checked your deliverables" in str(m.get("content")))
  n_persist = sum(1 for m in msgs if m["role"] == "user" and "Do not stop yet" in str(m.get("content")))
  n_review = sum(1 for m in msgs if m["role"] == "user" and "checking engineer reviewed" in str(m.get("content")))
  if last["role"] == "user" and "Checklist the harness extracted" in (last_text or ""):
    calls_seen.append("main:first")
    return {"call": ("write_file", {"path": "out/report.md", "content": ""})}
  if last["role"] == "tool":
    calls_seen.append("main:done-claim")
    return {"text": "Done: out/report.md holds the factored load."}
  if n_review:
    calls_seen.append("main:fix-review")
    return {"call": ("write_file", {"path": "out/report.md", "content": "# Factored load\n\nw_u = 1.2*2 + 1.6*3 = 7.2 kN/m (LRFD, ASCE 7 2.3.1 combination 2).\n"})}
  if n_feedback:
    calls_seen.append("main:fix-gate")
    return {"call": ("write_file", {"path": "out/report.md", "content": "# Factored load\n\nw_u = 1.2*2 + 1.6*3 = 7.2 (combination 2 of ASCE 7).\n"})}
  return {"text": "Done."}


def chunks(body):
  """Turns one scripted turn into ChatCompletionChunk objects."""
  from openai.types.chat import ChatCompletionChunk  # pylint: disable=import-outside-toplevel
  turn = script(body)
  base = {"id": "x", "object": "chat.completion.chunk", "created": 0, "model": body["model"]}
  if "call" in turn:
    name, args = turn["call"]
    events = [
        {**base, "choices": [{"index": 0, "delta": {"role": "assistant", "tool_calls": [
            {"index": 0, "id": f"c{time.time_ns()}", "type": "function",
             "function": {"name": name, "arguments": json.dumps(args)}}]}, "finish_reason": None}]},
        {**base, "choices": [{"index": 0, "delta": {}, "finish_reason": "tool_calls"}]},
    ]
  else:
    events = [
        {**base, "choices": [{"index": 0, "delta": {"role": "assistant", "content": turn["text"]},
                              "finish_reason": None}]},
        {**base, "choices": [{"index": 0, "delta": {}, "finish_reason": "stop"}]},
    ]
  events.append({**base, "choices": [], "usage": {"prompt_tokens": 100, "completion_tokens": 10,
                                                  "total_tokens": 110}})
  return [ChatCompletionChunk.model_validate(e) for e in events]


class FakeCompletions:

  async def create(self, **body):
    items = chunks(body)

    async def gen():
      for c in items:
        yield c
    return gen()


class FakeSession:
  """The parts of taskbridge.Session the agent uses, backed by a local folder."""

  def __init__(self, workdir):
    self.instruction, self.workdir, self.mcp_servers = TASK, workdir, []
    self.limits = {"agent_timeout_sec": 3600, "exec_timeout_sec": 600}
    self.final_message, self.logs, self.t0 = "", [], time.time()

  def time_left(self):
    return 3600 - (time.time() - self.t0)

  def _p(self, path):
    return path if path.startswith("/") else os.path.join(self.workdir, path)

  async def exec(self, command, timeout_sec=120):
    proc = await asyncio.create_subprocess_exec(
        "bash", "-c", command, cwd=self.workdir,
        stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.STDOUT)
    out, _ = await proc.communicate()
    return {"exit_code": proc.returncode, "output": out.decode(errors="replace"),
            "truncated": False, "timed_out": False}

  async def read_file(self, path):
    return open(self._p(path), "rb").read()

  async def write_file(self, path, data, append=False):
    path = self._p(path)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "ab" if append else "wb") as f:
      f.write(data.encode() if isinstance(data, str) else data)

  async def log(self, text):
    self.logs.append(text)

  async def usage(self, *args):
    pass


async def main():
  os.environ.update({"MODEL_NAME": "mock-model", "OPENAI_API_KEY": "x",
                     "OPENAI_BASE_URL": "http://unused.invalid/v1", "STAMP_REVIEW_MIN_LEFT_MIN": "1", "STAMP_PERSIST_ROUNDS": "1"})
  sys.path.insert(0, ROOT)
  import serve  # pylint: disable=import-outside-toplevel
  serve.client.chat.completions = FakeCompletions()
  with tempfile.TemporaryDirectory() as wd:
    session = FakeSession(wd)
    text = await asyncio.wait_for(serve.Agent(session).run(), 120)
    report = open(os.path.join(wd, "out/report.md")).read()
  stamp_logs = [l for l in session.logs if l.startswith("stamp:")]
  print("\n".join(stamp_logs))
  print("model turns:", calls_seen)
  print("final:", text)
  checks = {
      "contract extracted, hallucinated path dropped": any("1 deliverable path" in l for l in stamp_logs),
      "gate caught the empty file": any("1 problem" in l for l in stamp_logs),
      "reviewer had only bash and read_file": "review:bash,read_file" in calls_seen,
      "review defect sent back": "main:fix-review" in calls_seen,
      "run ended with a summary": bool(text),
      "persistence round sent once": any("persist: round 1" in l for l in stamp_logs)
                                     and not any("persist: round 2" in l for l in stamp_logs),
      "deliverable fixed": "kN/m" in report,
  }
  import stamp  # pylint: disable=import-outside-toplevel
  with tempfile.TemporaryDirectory() as wd2:
    open(os.path.join(wd2, "hello.txt"), "w").write("HELLO")
    sess = FakeSession(wd2)
    st = stamp.Stamp(type("A", (), {"session": sess})())
    st.paths = [os.path.join(wd2, "hello.txt")]
    checks["gate passes a short valid .txt (regression)"] = (await st.gate()) is None
  # anchor: the evaluator's exec runs in a parent folder, the task names a subfolder
  with tempfile.TemporaryDirectory() as parent:
    proj = os.path.join(parent, "proj_task")
    os.makedirs(proj)
    sess = FakeSession(parent)
    fixed = parent
    async def exec_in_parent(command, timeout_sec=120, _s=sess):
      proc = await asyncio.create_subprocess_exec(
          "bash", "-c", command, cwd=fixed,
          stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.STDOUT)
      out, _ = await proc.communicate()
      return {"exit_code": proc.returncode, "output": out.decode(), "timed_out": False}
    sess.exec = exec_in_parent
    sess.instruction = f"You are working in `{proj}`. Write `output/a.txt`."
    agent = serve.Agent(sess)
    agent.finish_margin = 0
    agent.anchor_dir = await stamp.anchor(agent)
    await agent.bash("mkdir -p output && echo hi > output/a.txt")
    checks["anchor: relative output lands in the named project folder"] = (
        agent.anchor_dir == proj and sess.workdir == proj
        and os.path.exists(os.path.join(proj, "output/a.txt"))
        and not os.path.exists(os.path.join(parent, "output")))
    sess.instruction = f"You are working in `{parent}/missing_dir`."
    sess.workdir = parent
    checks["anchor: a folder that does not exist is ignored"] = (await stamp.anchor(serve.Agent(sess))) is None
  # contract: a model that never returns JSON -> one retry, then the task's own output paths
  with tempfile.TemporaryDirectory() as wd3:
    sess = FakeSession(wd3)
    sess.instruction = "Write `output/submission.zip` and read `specs/a.docx`."
    replies = []
    class NoJson:
      session, messages = sess, [{"role": "system", "content": "s"}, {"role": "user", "content": sess.instruction}]
      async def side_call(self, messages, max_turn_share=0.05):
        replies.append(1)
        return "Sure, here is my plan."
    a = NoJson()
    st = stamp.Stamp(a)
    await st.make_contract()
    checks["contract: retries once, then falls back to the task's output paths"] = (
        len(replies) == 2 and st.paths == [os.path.join(wd3, "output/submission.zip")])
  # a malformed contract (bare path strings, braces inside strings) must not crash the run
  with tempfile.TemporaryDirectory() as wd4:
    sess = FakeSession(wd4)
    sess.instruction = "Write `output/submission.zip`."
    class BarePaths:
      session, messages = sess, [{"role": "system", "content": "s"}, {"role": "user", "content": sess.instruction}]
      async def side_call(self, messages, max_turn_share=0.05):
        return '{"deliverables": ["output/submission.zip"], "hard_constraints": "keep it short"}'
    a = BarePaths()
    st = stamp.Stamp(a)
    await st.make_contract()
    checks["contract: bare path strings are accepted, no crash"] = (
        st.paths == [os.path.join(wd4, "output/submission.zip")]
        and "keep it short" in stamp.checklist_text(st.contract))
  checks["parse_json: a brace inside a string does not hide the object"] = (
      stamp.parse_json('Plan: {"a": "}", "b": 1} done') == {"a": "}", "b": 1})
  checks["parse_json: fenced JSON still parses"] = (
      stamp.parse_json('```json\n{"verdict": "pass", "defects": []}\n```') == {"verdict": "pass", "defects": []})
  for k, v in checks.items():
    print(("PASS " if v else "FAIL ") + k)
  sys.exit(0 if all(checks.values()) else 1)


asyncio.run(main())
