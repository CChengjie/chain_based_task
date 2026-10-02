# Workorder pipeline 核查

Task: `C311-REF-SYS`；门禁：**FAIL**。

来源定位点 417，case 86。完整覆盖声明 39.33%，已有可执行 case 关联 88.01%。

以上为声明/关联统计，不是已核实的完整需求覆盖率。

| 报告 | Case 结果 | 定义一致 | 执行指纹核实 |
| --- | --- | --- | --- |
| SYS-reference-final.json | {'pass': 83, 'fail': 3} | True | False |
| SYS-baseline-final.json | {'fail': 71, 'blocked': 5, 'pass': 7} | False | False |

## 错误

- report SYS-baseline-final.json: case inventory differs from current registries; case definition differs: SYS-MAIL-PREVIEW-SANITIZATION

## 证据限制

- Not all cases declare depends_on; implicit file order/shared-state prerequisites are not audited.
- SYS-reference-final.json: legacy report has no executable/fixture execution receipt; freshness is checked only against source and case definitions
- SYS-baseline-final.json: legacy report has no executable/fixture execution receipt; freshness is checked only against source and case definitions
- The locator denominator is the configured main work order only; inherited and annex documents need separate reviewed inventories/adapters.
- Inventory adapter agreement is not independent proof that unnumbered/multiline obligations and annex requirements were all extracted.
- Callable bodies, assertion-set closure, fixture recovery and negative discrimination are not certified by this structural audit.
- Coverage states are registry declarations; full semantic assertion coverage requires a reviewed obligation/assertion matrix.
