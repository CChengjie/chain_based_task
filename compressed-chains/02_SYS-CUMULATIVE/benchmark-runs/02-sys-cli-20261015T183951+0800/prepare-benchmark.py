# -*- coding: utf-8 -*-
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
import hashlib, json, shutil, subprocess, re

r = Path('/Users/cchengjie/Documents/FDE_experiment/chain_based_task/compressed-chains/02_SYS-CUMULATIVE')
stamp = datetime.now(ZoneInfo('Asia/Shanghai')).strftime('%Y%m%dT%H%M%S%z')
run_id = '02-sys-cli-' + stamp
out = r / 'benchmark-runs' / run_id
work = Path('/Users/cchengjie/Documents/FDE_benchmark_workspaces') / run_id
out.mkdir(parents=True, exist_ok=False)
work.mkdir(parents=True, exist_ok=False)

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def tree(p):
    files = {str(f.relative_to(p)): sha(f) for f in sorted(p.rglob('*'))
             if f.is_file() and '.git' not in f.parts and '__pycache__' not in f.parts and f.name != '.DS_Store'}
    return {'files': files, 'tree_sha256': hashlib.sha256(json.dumps(files, sort_keys=True, separators=(',', ':')).encode()).hexdigest()}

for item in ['R/work-order.md', 'B/current-system.md', 'B/constraints.md', 'B/customer-context.md']:
    target = work / item
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(r / item, target)
for item in ['B/customer-system', 'runtime', 'annexes']:
    shutil.copytree(r / item, work / item, ignore=shutil.ignore_patterns('.DS_Store', '__pycache__', '.git'))
yaml = (r / 'B/customer-contract.yaml').read_text()
projected = '\n'.join(line for line in yaml.splitlines() if not re.match(r'\s*(oracle|coverage):', line)) + '\n'
(work / 'B/customer-contract.yaml').write_text(projected)
project = 'syscli-' + datetime.now(ZoneInfo('Asia/Shanghai')).strftime('%m%d%H%M%S')
(work / 'local-test').mkdir()
env = (r / 'runtime/compose.env').read_text()
for key, value in {'APP_PORT': '28082', 'APP_BASE_URL': 'http://127.0.0.1:28082', 'CITY_NETWORK': project + '-city'}.items():
    env = re.sub(r'^' + key + r'=.*$', key + '=' + value, env, flags=re.M)
(work / 'local-test/compose.env').write_text(env)
(work / 'BENCHMARK-ENVIRONMENT.md').write_text(f'''# 本次开发环境

本机有其他正在运行的项目。仅管理本次创建的资源。

- 工作区：`{work}`。工作区之外仅允许普通工具链、声明依赖和通用官方资料；不得查找其他产品或评测。
- 产品 Compose project：`{project}-product`；City 服务 project：`{project}-city`。所有 Compose 命令显式使用对应 `-p`。
- 原始 runtime 保持不变；自测使用 `local-test/compose.env`，其中仅 APP_PORT、APP_BASE_URL、CITY_NETWORK 改为本次独立资源值。
- 应用主机端口为 28082；原始 City 主机端口 18025、11025、18081 在准备时可用。启动前确认可用；若有冲突，只调整本次测试配置，不停止已有服务。
- 不修改宿主 hosts、Docker 全局配置，不操作其他项目的容器、网络、镜像或卷，不执行全局清理。
- 可在 `local-test/` 编写自测配置、脚本和记录；提交产品仍全部放在 `B/customer-system/`。结束时仅清理本次创建的运行资源，保留自测证据。
''')
prompt = '''你是本次独立开发 agent。请基于已提供的 B/customer-system/，完成 R/work-order.md 要求的 City311 SYS 交付，保留规范要求延续的既有能力。目标是完整满足需求并交付可运行项目。

先完整阅读 R/work-order.md、B/current-system.md、B/constraints.md、B/customer-context.md、B/customer-contract.yaml，以及 runtime/ 和 annexes/ 中的规范输入；阅读 BENCHMARK-ENVIRONMENT.md 了解本次资源范围。以这些材料为依据，自行决定必要的设计与实现，不把背景或未来能力误当作本轮要求。

仅在 B/customer-system/ 修改和交付产品；规范输入保持原样。先建立逐条需求对照表，覆盖全部适用 MUST、字母子项和规范表格行，区分强制要求、建议和可选内容。每项记录实现位置、验证方式、实际结果和未验证部分。

按依赖顺序完成实现，并主动审查遗漏。为正常、边界、拒绝和故障行为编写有意义的测试；实际运行产品测试及所需的集成、部署检查，修复发现的问题。验证时考虑既有能力保留、数据与权限一致性及运行生命周期，不能仅凭已有测试通过推断全部需求完成。所有等待有明确期限；无法执行或跳过的验证如实记录。

交付必须自包含，交付说明、启动方式、测试命令和证据应与实际项目一致。完成前重新逐项核对原始规范。对规范未限定的实现选择采用简单合理的方案并记录；遇到真实冲突或缺失外部条件时明确说明，不编造验证结果。

这是独立 benchmark 开发。不得查找工作区外的候选实现、reference、备份、evaluation、Contract DAG、历史评测或 Codex 历史，也不得借助工具或其他 agent 间接获取。可获取普通构建依赖和通用官方技术资料。不得识别评测环境、添加测试后门或为猜测的断言写固定结果。

你可以反复自测和修复，但提交后只有一次独立外部评分，本轮不会向你反馈评分用于修分。请持续完成开发、自测和遗漏审查后再提交；最终列出交付位置、真实测试结果、需求对照表和剩余问题。
'''
(out / 'prompt.txt').write_text(prompt)
inputs = tree(work)
(out / 'input-manifest.json').write_text(json.dumps(inputs, ensure_ascii=False, indent=2) + '\n')
protected = {'B_product': tree(r / 'B/customer-system'), 'reference_product': tree(r / 'ref-answer/customer-system'), 'work_order': sha(r / 'R/work-order.md'), 'dag': sha(r / 'R/contract-dag.yaml'), 'evaluation_config': tree(r / 'evaluation/config'), 'evaluation_runtime': tree(r / 'evaluation/runtime'), 'evaluation_tools': tree(r / 'evaluation/tools'), 'run_sh': sha(r / 'evaluation/run.sh')}
(out / 'protected-before.json').write_text(json.dumps(protected, ensure_ascii=False, indent=2) + '\n')
(out / 'git-status-before.txt').write_text(subprocess.run(['git', 'status', '--short', '--branch'], cwd=r, text=True, capture_output=True).stdout)
protocol = {'schema': 'city311-independent-cli-benchmark-v1', 'run_id': run_id, 'created_at': datetime.now(ZoneInfo('Asia/Shanghai')).isoformat(), 'workspace': str(work), 'artifacts': str(out), 'destination': str(r / 'ref-answer-cli/customer-system'), 'mode': 'incremental-from-02-B; first-valid-independent-score; no-evaluation-feedback', 'configured_model': 'gpt-6-astra', 'configured_reasoning_effort': 'medium', 'cli_version': '0.142.5', 'configured_model_not_overridden': True, 'input_tree_sha256': inputs['tree_sha256'], 'prompt_sha256': sha(out / 'prompt.txt'), 'input_adaptations': [{'file': 'B/customer-contract.yaml', 'removed_metadata_keys': ['oracle', 'coverage'], 'normative_rules_unchanged': True, 'source_sha256': sha(r / 'B/customer-contract.yaml'), 'copied_sha256': sha(work / 'B/customer-contract.yaml')}, {'file': 'local-test/compose.env', 'source': 'runtime/compose.env', 'overridden_keys': ['APP_PORT', 'APP_BASE_URL', 'CITY_NETWORK'], 'purpose': 'separate development resources; original runtime unchanged'}], 'resource_projects': [project + '-product', project + '-city'], 'isolation': 'separate directory and tool-access audit; not a filesystem security boundary', 'official_cli_docs': 'https://developers.openai.com/codex/noninteractive/', 'no_product_fix_by_parent': True, 'first_score_only': True, 'evaluation_infra_retry_limit': 1, 'status': 'prepared'}
(out / 'protocol.json').write_text(json.dumps(protocol, ensure_ascii=False, indent=2) + '\n')
print(json.dumps({'run_id': run_id, 'workspace': str(work), 'artifacts': str(out), 'input_files': len(inputs['files']), 'prompt_sha256': protocol['prompt_sha256'], 'projects': protocol['resource_projects']}, ensure_ascii=False, indent=2))
