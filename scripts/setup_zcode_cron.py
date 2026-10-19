#!/usr/bin/env python3
"""setup_zcode_cron.py — 注册 lc-zcode-worker 每日 21:00（v7.2.32）。

接 P0-1 ZCode worker：scripts/zcode_worker.py 已有完整实现 + 30 断言测试，
但未接入 cron。`input_pipeline_broken` 告警持续触发（连续 2 周 ideas=0），
根因是 worklist 0 消费。本 cron 每日 21:00 跑 `consume all --batch 5`（v7.2.34 修复
：原 `--consume all` 与 zcode_worker.py argparse subparsers 模式不兼容导致 cron 持续 exit code 2）：
  - 不与微调度器 18:00-23:59 高峰重叠
  - 与周末 input 阶段不冲突
  - 单次 5 条保守（不烧 LLM 配额）
"""
import sys
from pathlib import Path

ROOT = Path("/Users/ll/Desktop/LinSai-CoPilot")
HERMES_SCRIPTS = Path.home() / ".hermes" / "profiles" / "linsai" / "scripts"
HERMES_SCRIPTS.mkdir(parents=True, exist_ok=True)

# 1. 写 wrapper
wrapper = HERMES_SCRIPTS / "lc_zcode_worker.sh"
wrapper.write_text(f"""#!/bin/bash
set -e
cd {ROOT}
python3 scripts/zcode_worker.py consume all --batch 5 >> logs/zcode-worker.log 2>&1
""", encoding="utf-8")
wrapper.chmod(0o755)
print(f"✓ Wrapper: {wrapper}")

# 2. 注册 cron
sys.path.insert(0, str(ROOT / "scripts"))
import hermes_bridge as hb
result = hb.cron_create_no_agent(
    script_name="lc_zcode_worker.sh",
    name="lc-zcode-worker",
    schedule="0 21 * * *",  # 每日 21:00
    workdir=str(ROOT),
    profile="linsai",
)
print(f"✓ Cron 注册: {result}")
