# -*- coding: utf-8 -*-
"""课题启动包管线（v8）——hermes oneshot 执行器（含 API 错误特征检测）。

继承 v6.8.46 防线：hermes CLI 配额耗尽/限流时以 returncode=0 退出且 stdout
为错误文本，必须识别为失败，防止错误文本被当产物落盘。
每次调用经 step_usage 入账（v6.10.55 全链计量，kind=hermes_agent）。

用法示例：
    from topic_pipeline.hermes_runner import run_hermes
    res = run_hermes("researcher", "请调研……", timeout=900)
"""
from __future__ import annotations

import os
import signal
import subprocess
import time
from typing import Any, Dict, List, Optional, Tuple

from common import hermes_subprocess_env

from .constants import PROJECT_ROOT

#: 墙钟硬顶倍数（v9.0.27）。subprocess 的 timeout 走单调时钟，机器休眠期间不走——一次卡死的
#: 调用因此能占住 topic-daily 锁十几个小时：2026-12-14 实测 background 一步挂了 813 分钟，
#: worker 空转 15 小时，09:30 与 15:30 两跑全被「已在运行」跳过（当日 26 小时内 4 次失败）。
#: 墙钟（time.time）照走：单次调用的墙钟超过「标称超时 × 本倍数」即判卡死，连进程组一起收掉。
HARD_WALL_FACTOR = 2.0
#: 收进程时给 SIGTERM 的宽限（秒），到点再 SIGKILL
_KILL_GRACE_S = 5.0
#: 轮询间隔（秒）：两个时钟的到期时间都要看，而 communicate 的 timeout 只认单调时钟
_POLL_S = 5.0

# v6.8.46 特征清单（照抄 proposal_lifecycle/optimize.py，单一语义两处实现
# 各自独立演进；>2000 字符输出不判错，防长文引用错误信息误判）
_API_ERROR_SIGNATURES = (
    "API call failed",
    "已达到 Token Plan 用量上限",
    "购买积分补充用量",
    "HTTP 429",
    "rate limit exceeded",
    "quota exceeded",
    "insufficient_quota",
    "API 调用失败",
    "余额不足",
    "账户已欠费",
)

#: v8.0.204：流式输出中途断掉（2026-12-02 实测：深研途中合盖休眠）时 hermes 同样以 returncode=0
#: 退出，只回一句「流卡死、动作未执行」。它不是产物，却不在上面的清单里，被当成了成功——
#: 那次没造成损失只因为 agent 一个字都没写；若它在写完半个文件之后才断，半个文件会被当成写完。
_STALL_SIGNATURES = (
    "Stream stalled mid tool-call",
)


#: 测试进程保险丝（v8.0.167）：环境变量置位后 run_hermes 一律拒绝启动真实 agent。
#: 由 self_test --module 在进程启动时设置。放在环境变量而不是「给测试里的模块对象打桩」，
#: 是因为回归套件里多个测试模块会 del sys.modules[...] 重载 topic_pipeline*，先加载的
#: 测试文件打到的桩会落在过期对象上——2026-11-27 副本回归实测：隔离失效 + 真实队列里
#: 有候选 → 对真实候选发起了真实深研（约 25 分钟 agent 时间）。环境变量与对象新旧无关。
NO_HERMES_ENV = "LINSAI_NO_HERMES"


def hermes_disabled_by_env() -> bool:
    return bool(os.environ.get(NO_HERMES_ENV, "").strip())


def detect_api_error(output: str) -> str:
    if not output:
        return ""
    if len(output) > 2000:
        return ""
    for sig in _API_ERROR_SIGNATURES + _STALL_SIGNATURES:
        if sig in output:
            return sig
    return ""


def is_transient_error(error: str) -> bool:
    """接口限流、配额、超时、断网等暂时性失败；不应消耗内容修复轮次。

    v9.0.27：关键字一律按小写比对——此前清单里混着 `nameResolution` 这种带大写的写法，
    而比对对象是 lower() 过的文本，那几条其实从来没命中过；另补 urlopen / 网络错误 / errno
    （12-14 provider 劣化窗的真实签名是 `网络错误: <urlopen error [Errno 8] ...>`）。
    """
    text = str(error or "")
    low = text.lower()
    return bool(detect_api_error(text)) or any(
        sig in low for sig in ("timeout", "timed out", "connection", "nameresolution", "offline",
                               "超时", "断网", "urlopen", "网络错误", "errno", "nodename",
                               "service not known", "temporary failure")
    )


def _kill_group(proc: "subprocess.Popen") -> None:
    """连同进程组收掉子进程（hermes 会派生工具子进程，只杀父进程会留下孤儿继续写文件）。"""
    try:
        os.killpg(os.getpgid(proc.pid), signal.SIGTERM)
    except (ProcessLookupError, PermissionError, OSError):
        try:
            proc.terminate()
        except OSError:
            pass
    try:
        proc.wait(timeout=_KILL_GRACE_S)
        return
    except subprocess.TimeoutExpired:
        pass
    try:
        os.killpg(os.getpgid(proc.pid), signal.SIGKILL)
    except (ProcessLookupError, PermissionError, OSError):
        try:
            proc.kill()
        except OSError:
            pass
    try:
        proc.wait(timeout=_KILL_GRACE_S)
    except subprocess.TimeoutExpired:
        pass


def _run_with_deadlines(cmd: List[str], env: Dict[str, str], cwd: str, timeout: int,
                        hard_wall_s: Optional[float] = None,
                        poll_s: float = _POLL_S) -> Tuple[int, str, str, str]:
    """跑子进程；标称超时（单调时钟）与墙钟硬顶两个时钟里先到期的算超时。

    标称超时与 subprocess.run(timeout=…) 同口径（休眠期间不走）；墙钟硬顶兜底卡死与休眠
    （缺省 = 标称超时 × HARD_WALL_FACTOR）。超时连同进程组一起收掉，不留孤儿进程。

    Returns:
        (returncode, stdout, stderr, timed_out)；timed_out ∈ {"", "timeout", "wall"}
    """
    hard = float(hard_wall_s) if hard_wall_s else float(timeout) * HARD_WALL_FACTOR
    t0_mono, t0_wall = time.monotonic(), time.time()
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                            env=env, cwd=cwd, start_new_session=True)
    try:
        while True:
            left = float(timeout) - (time.monotonic() - t0_mono)
            wall_left = hard - (time.time() - t0_wall)
            which = "timeout" if left <= wall_left else "wall"
            budget = min(left, wall_left)
            if budget <= 0:
                _kill_group(proc)
                try:
                    out, err = proc.communicate(timeout=_KILL_GRACE_S)
                except subprocess.TimeoutExpired:
                    out, err = "", ""
                rc = proc.returncode if proc.returncode is not None else -9
                return rc, out or "", err or "", which
            try:
                out, err = proc.communicate(timeout=min(budget, poll_s))
                return proc.returncode, out or "", err or "", ""
            except subprocess.TimeoutExpired:
                continue
    finally:
        if proc.poll() is None:      # 异常路径（KeyboardInterrupt 等）也不留孤儿进程
            _kill_group(proc)


def run_hermes(profile: str, prompt: str, timeout: int = 900, note: str = "") -> Dict[str, Any]:
    """执行一次 hermes oneshot（agent loop 自主执行），入账 step_usage。

    Args:
        note: 用途标记（如「深研 problem」「修复 scheme」），随调用记入计量账本——账本按 agent
            角色记账，而同一个角色会被不同流程使用；不标记就分不清「新包深研」与别的批处理
            （2026-11-28 实测：近 7 天 219 次 writer 调用里 213 次是 11-23 的一次性批处理）。
    环境变量 LINSAI_NO_HERMES 置位时不启动 agent，直接返回失败（测试进程保险丝）。
    v8.0.182：agent 运行前后包一道越界写入护栏（write_guard）——agent 改了课题目录以外的代码 / 配置，
    留底后回滚。
    v9.0.27：超时改双时钟（标称 + 墙钟硬顶），并连进程组一起收——卡死的调用不再占锁数小时。
    """
    if hermes_disabled_by_env():
        return {"success": False, "output": "", "blocked_by": NO_HERMES_ENV,
                "error": f"{NO_HERMES_ENV} 已置位：回归测试进程不得启动真实 hermes agent"
                         "（数据域隔离失效，或用例漏传 runner）",
                "elapsed_s": 0.0}
    cmd: List[str] = ["hermes", "--profile", profile, "-z", prompt]
    env = hermes_subprocess_env()
    t0 = time.time()
    from .write_guard import write_guard
    with write_guard(profile, note):
        try:
            rc, out, err, timed_out = _run_with_deadlines(cmd, env, str(PROJECT_ROOT), timeout)
        except FileNotFoundError:
            return {"success": False, "output": "", "error": "未找到 hermes 命令", "elapsed_s": 0.0}
        except Exception as e:  # noqa: BLE001
            return {"success": False, "output": "", "error": str(e), "elapsed_s": round(time.time() - t0, 2)}
    elapsed = round(time.time() - t0, 2)

    if timed_out:
        msg = (f"hermes agent 超时（{timeout}s）" if timed_out == "timeout" else
               f"hermes agent 超时（墙钟硬顶 {int(timeout * HARD_WALL_FACTOR)}s：标称 {timeout}s 的 "
               f"{HARD_WALL_FACTOR:g} 倍——机器休眠或调用卡死都会走到这里）")
        _record(profile, elapsed, False, 0, len(prompt), msg, note=note)
        return {"success": False, "output": "", "error": msg, "elapsed_s": elapsed, "timed_out": timed_out}

    output = (out or "").strip()
    if rc == 0:
        sig = detect_api_error(output)
        if sig:
            _record(profile, elapsed, False, len(output), len(prompt), f"API 错误特征: {sig}", note=note)
            return {"success": False, "output": output[:2000], "error": f"API 错误特征命中: {sig}",
                    "elapsed_s": elapsed}
        _record(profile, elapsed, True, len(output), len(prompt), "", note=note)
        return {"success": True, "output": output, "error": "", "elapsed_s": elapsed}
    _record(profile, elapsed, False, 0, len(prompt),
            (err or "").strip()[:200] or f"退出码 {rc}", note=note)
    return {
        "success": False,
        "output": output[:2000],
        "error": (err or "").strip()[:500] or f"退出码 {rc}",
        "elapsed_s": elapsed,
    }


def _record(profile: str, elapsed: float, success: bool, out_chars: int, in_chars: int, error: str,
            note: str = "") -> None:
    try:
        import step_usage
        step_usage.record_call(
            "hermes_agent", profile,
            elapsed_s=elapsed, success=success,
            prompt_chars=in_chars, output_chars=out_chars, error=error, note=note,
        )
    except Exception:
        pass  # 记账失败不阻塞主流程


def _self_check() -> None:
    """自检：双时钟超时收得掉进程（用 sleep 当替身，不碰真实 hermes）。"""
    import sys
    t0 = time.time()
    rc, out, err, timed_out = _run_with_deadlines([sys.executable, "-c", "import time; time.sleep(30)"],
                                                  dict(os.environ), ".", timeout=1, poll_s=0.2)
    assert timed_out == "timeout", timed_out
    assert time.time() - t0 < 10, "标称超时要在几秒内收场，不是等满 30 秒"
    rc, out, err, timed_out = _run_with_deadlines([sys.executable, "-c", "import time; time.sleep(30)"],
                                                  dict(os.environ), ".", timeout=60, hard_wall_s=0.5, poll_s=0.2)
    assert timed_out == "wall", timed_out
    rc, out, err, timed_out = _run_with_deadlines([sys.executable, "-c", "print('ok')"],
                                                  dict(os.environ), ".", timeout=10, poll_s=0.2)
    assert (rc, out.strip(), timed_out) == (0, "ok", ""), (rc, out, timed_out)
    assert is_transient_error("hermes agent 超时（墙钟硬顶 3600s：标称 1800s 的 2 倍）")
    print("✓ topic_pipeline.hermes_runner 自检通过")


if __name__ == "__main__":
    _self_check()
