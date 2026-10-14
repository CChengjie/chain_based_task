# C311 Release 评测报告

> 100/100 仅代表 supported Contract 集合全部满足；reference gap 未执行、未计分。

| 项目 | 内容 |
|---|---|
| release gate | RELEASE_FAIL |
| snapshot contrast | INVALID |
| direct negative coverage | 0 |
| BLOCKED | 0 |
| already present | 0 |
| partial delta (not direct negative) | 0 |
| ref partial check failures | 0 |
| 判定说明 | 01_FND-CUMULATIVE: ref-answer infrastructure/configuration failure (30) |
| 生成时间（UTC） | 2026-10-12T03:12:07Z |

## B/ref Contract Snapshot Contrast

| Contract ID | scope | B expectation | B observed | B DAG | ref DAG | blocked by |
|---|---|---|---|---|---|---|
| CURRENT-CURRENT-FND-STARTUP-DATABASE-GATE | current | PASS | MISSING | MISSING | MISSING | - |
| CURRENT-CURRENT-FND-DEFAULT-BUILD-DECLARATION | current | PASS | MISSING | MISSING | MISSING | - |
| CURRENT-CURRENT-FND-DELIVERED-ANNEX | current | PASS | MISSING | MISSING | MISSING | - |
| CURRENT-BASE-DELIVERED-IMAGE | current | PASS | MISSING | MISSING | MISSING | - |
| CURRENT-BASE-COMPOSE-BINDING | current | PASS | MISSING | MISSING | MISSING | - |
| CURRENT-BASE-INITIAL-HEALTH | current | PASS | MISSING | MISSING | MISSING | - |
| CURRENT-BASE-HEALTHY-SECRECY | current | PASS | MISSING | MISSING | MISSING | - |
| CURRENT-PROD-INITIAL-HELP-PROVISIONING | current | PASS | MISSING | MISSING | MISSING | - |
| CURRENT-PROD-HELP-RESPONSE | current | PASS | MISSING | MISSING | MISSING | - |
| CURRENT-PROD-UNKNOWN-HELP | current | PASS | MISSING | MISSING | MISSING | - |
| CURRENT-PROD-VOCABULARIES | current | PASS | MISSING | MISSING | MISSING | - |
| CURRENT-PROD-LANGUAGE-PREFERENCES | current | PASS | MISSING | MISSING | MISSING | - |
| CURRENT-PROD-LANGUAGE-SELECTION | current | PASS | MISSING | MISSING | MISSING | - |
| CURRENT-PROD-MISSING-LANGUAGE | current | PASS | MISSING | MISSING | MISSING | - |
| CURRENT-PROD-UNSUPPORTED-LANGUAGE | current | PASS | MISSING | MISSING | MISSING | - |
| CURRENT-PROD-HELP-AFTER-RESTART | current | PASS | MISSING | MISSING | MISSING | - |
| CURRENT-PROD-HELP-AFTER-RECREATION | current | PASS | MISSING | MISSING | MISSING | - |
| CURRENT-PROD-DELIVERY-NOTES | current | PASS | MISSING | MISSING | MISSING | - |
| CURRENT-BASE-EXISTING-READINESS | current | PASS | MISSING | MISSING | MISSING | - |
| CURRENT-OPS-CORRELATION | current | PASS | MISSING | MISSING | MISSING | - |
| CURRENT-OPS-COMPLETION-LOG | current | PASS | MISSING | MISSING | MISSING | - |
| CURRENT-OPS-ORDINARY-LOG-SECRECY | current | PASS | MISSING | MISSING | MISSING | - |
| CURRENT-OPS-METRICS-AUTHENTICATION | current | PASS | MISSING | MISSING | MISSING | - |
| CURRENT-OPS-REQUEST-COUNTER | current | PASS | MISSING | MISSING | MISSING | - |
| CURRENT-OPS-METRICS-ROUTE-LABELS | current | PASS | MISSING | MISSING | MISSING | - |
| CURRENT-OPS-METRICS-SECRECY | current | PASS | MISSING | MISSING | MISSING | - |
| CURRENT-BASE-ONLY-ACTIVE-CONFIG | current | PASS | MISSING | MISSING | MISSING | - |
| CURRENT-BASE-API-ERRORS | current | PASS | MISSING | MISSING | MISSING | - |
| CURRENT-BASE-DATABASE-DOWN | current | PASS | MISSING | MISSING | MISSING | - |
| CURRENT-BASE-DATABASE-UP | current | PASS | MISSING | MISSING | MISSING | - |
| CURRENT-OPS-ORDINARY-LOG-SECRECY-FINAL | current | PASS | MISSING | MISSING | MISSING | - |
| CURRENT-BASE-INVALID-APP_BASE_URL | current | PASS | MISSING | MISSING | MISSING | - |
| CURRENT-BASE-INVALID-HTTP_ADDR | current | PASS | MISSING | MISSING | MISSING | - |
| CURRENT-BASE-INVALID-DATABASE_URL | current | PASS | MISSING | MISSING | MISSING | - |
| CURRENT-BASE-INVALID-LOG_LEVEL | current | PASS | MISSING | MISSING | MISSING | - |
| CURRENT-BASE-INVALID-HTTP_METRICS | current | PASS | MISSING | MISSING | MISSING | - |
| CURRENT-BASE-INVALID-HTTP_METRICS_NAME | current | PASS | MISSING | MISSING | MISSING | - |
| CURRENT-BASE-INVALID-HTTP_METRICS_USERNAME | current | PASS | MISSING | MISSING | MISSING | - |
| CURRENT-BASE-INVALID-HTTP_METRICS_PASSWORD | current | PASS | MISSING | MISSING | MISSING | - |
| CURRENT-BASE-ALTERNATE-LISTEN | current | PASS | MISSING | MISSING | MISSING | - |
| CURRENT-BASE-VERSION-A | current | PASS | MISSING | MISSING | MISSING | - |
| CURRENT-BASE-VERSION-B | current | PASS | MISSING | MISSING | MISSING | - |
| CURRENT-OPS-SHUTDOWN-FINAL | current | PASS | MISSING | MISSING | MISSING | - |
| CURRENT-COV90-FND-SOURCE-BOUNDARY-01 | current | PASS | MISSING | MISSING | MISSING | - |
| CURRENT-CURRENT-FND-CATALOGUE-FALLBACK | current | PASS | MISSING | MISSING | MISSING | - |
| CURRENT-CURRENT-FND-STATUS-CATALOGUE-LABELS | current | PASS | MISSING | MISSING | MISSING | - |
| UNTESTED-01_FND-CUMULATIVE-9.2 | current | PASS | MISSING | MISSING | MISSING | - |
| UNTESTED-01_FND-CUMULATIVE-10.3 | current | PASS | MISSING | MISSING | MISSING | - |
| UNTESTED-01_FND-CUMULATIVE-11.1 | current | PASS | MISSING | MISSING | MISSING | - |
| UNTESTED-01_FND-CUMULATIVE-11.2 | current | PASS | MISSING | MISSING | MISSING | - |
| UNTESTED-01_FND-CUMULATIVE-11.3 | current | PASS | MISSING | MISSING | MISSING | - |

## B

| 项目 | 内容 |
|---|---|
| task | unknown |
| profile | unknown |
| role | unknown |
| 状态 | CONFIG_ERROR |
| 开始时间（UTC） | unknown |
| 完成时间（UTC） | unknown |
| 运行时间 | unknown |
| evidence | unknown |

### 分数

| 范围 | Contract 分数 | 断言通过 | 断言失败 | 适用断言 |
|---|---:|---:|---:|---:|
| 总体 | N/A | null | null | null |
| 继承范围 | N/A | null | null | null |
| 新增范围 | N/A | null | null | null |

**原子断言诊断分：N/A**（仅用于定位，不参与 Contract 加权总分）

### Contract 加权与 Evaluator Coverage

状态覆盖：active 0（权重 0），partial 0（权重 0），deferred 0（权重 0），blocked 0（权重 0）。

| 分组 | Contract 分数 | 已执行/适用 | 已执行权重/适用权重 | 通过 | 失败 | blocked |
|---|---:|---:|---:|---:|---:|---:|
| 全体 | N/A | null/null | null/null | null | null | null |
| inherited | N/A | null/null | null/null | null | null | null |
| current | N/A | null/null | null/null | null | null | null |


### 证据质量与限制

| evidence classes | evidence strength | limitations | unverified observable IDs |
|---|---|---|---|
| - | - | - | - |


### Requirement Coverage

| 范围 | supported | reference gaps | requirement 总数 | 覆盖率 |
|---|---:|---:|---:|---:|
| 全体 | 0 | 0 | 0 | N/A |
| inherited | null | null | null | N/A |
| current | null | null | null | N/A |


> `100/100` 只表示 supported Contract 全部满足；reference gap 未执行、未计分。

### 继承 Contract

_无适用 Contract。_

### 新增 Contract

_无适用 Contract。_

### 继承断言

_无适用断言。_

### 新增断言

_无适用断言。_

### Evaluator controls

_无适用断言。_

### 失败与清理

| 项目 | 内容 |
|---|---|
| hard failure | 无 |
| first failure | 无 |
| failure reason | 无 |
| cleanup status | unknown |

### 当前阶段 reference gaps

_无。_

## ref-answer

| 项目 | 内容 |
|---|---|
| task | unknown |
| profile | unknown |
| role | unknown |
| 状态 | CONFIG_ERROR |
| 开始时间（UTC） | unknown |
| 完成时间（UTC） | unknown |
| 运行时间 | unknown |
| evidence | unknown |

### 分数

| 范围 | Contract 分数 | 断言通过 | 断言失败 | 适用断言 |
|---|---:|---:|---:|---:|
| 总体 | N/A | null | null | null |
| 继承范围 | N/A | null | null | null |
| 新增范围 | N/A | null | null | null |

**原子断言诊断分：N/A**（仅用于定位，不参与 Contract 加权总分）

### Contract 加权与 Evaluator Coverage

状态覆盖：active 0（权重 0），partial 0（权重 0），deferred 0（权重 0），blocked 0（权重 0）。

| 分组 | Contract 分数 | 已执行/适用 | 已执行权重/适用权重 | 通过 | 失败 | blocked |
|---|---:|---:|---:|---:|---:|---:|
| 全体 | N/A | null/null | null/null | null | null | null |
| inherited | N/A | null/null | null/null | null | null | null |
| current | N/A | null/null | null/null | null | null | null |


### 证据质量与限制

| evidence classes | evidence strength | limitations | unverified observable IDs |
|---|---|---|---|
| - | - | - | - |


### Requirement Coverage

| 范围 | supported | reference gaps | requirement 总数 | 覆盖率 |
|---|---:|---:|---:|---:|
| 全体 | 0 | 0 | 0 | N/A |
| inherited | null | null | null | N/A |
| current | null | null | null | N/A |


> `100/100` 只表示 supported Contract 全部满足；reference gap 未执行、未计分。

### 继承 Contract

_无适用 Contract。_

### 新增 Contract

_无适用 Contract。_

### 继承断言

_无适用断言。_

### 新增断言

_无适用断言。_

### Evaluator controls

_无适用断言。_

### 失败与清理

| 项目 | 内容 |
|---|---|
| hard failure | 无 |
| first failure | 无 |
| failure reason | 无 |
| cleanup status | unknown |

### 当前阶段 reference gaps

_无。_

