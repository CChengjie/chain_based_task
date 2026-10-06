# FIN 来源与可执行 case 对应清单

本清单统计直接断言关联，不把 parent 关联、文件存在、旧 PASS 或源代码一致当产品行为通过。完整语义闭包未认证。

| 范围 | 有直接 case | 全量定位点 | 关联率 |
|---|---:|---:|---:|
| current_main | 28 | 31 | 90.32% |
| cumulative_main | 1835 | 2015 | 91.07% |
| fin_annex | 40 | 42 | 95.24% |

annex 使用独立命名空间，42 项均有 source → DAG；有执行断言的项再映射至 case。原始 requirement_source_refs/annex_refs 可逆查。具体剩余条件、当前节点及所有累计 case 的判断方式与期望见 JSON 清单。

| Current case | Contract | Expected observed outcome |
|---|---|---|
| fin-manifest.exists | invariant | Delivery manifest exists and is nonempty |
| fin-manifest.encoding | exact | UTF-8 tab separated fields, one header |
| fin-manifest.header | exact | Exact path/sha256/classification column order |
| fin-manifest.paths | invariant | Relative unique forward-slash paths without escape |
| fin-manifest.order | exact | Ascending UTF-8 byte order |
| fin-manifest.complete | relational | One row per actual regular delivered file excluding manifest itself |
| fin-manifest.digests | relational | Each lower-case SHA-256 equals actual file bytes |
| fin-manifest.classification | exact | Only source/generated/runtime/documentation classifications |
| fin-generated.published | normalized | Served API document agrees with generated artefact |
| fin-generated.operations | relational | Independent known public method/path inventory matches active operation sample |
| fin-generated.no_phantoms | invariant | Reject absent static methods; documented typed resource 404 requires actual wrong-method 405 distinct from unknown-route same-method 404; auth-only/dynamic routes partial |
| fin-generated.client | relational | Client path/method types match public definition; regeneration provenance separately checked |
| fin-generated.vocabularies | normalized | Actual values equal generated vocabularies after sorting only |
| fin-generated.help | relational | Generated help catalogue contains real context/help keys; running published content has valid locales and actual English fallback relation; source default content need not equal legal publication |
| fin-generated.translations | relational | Public/system translation catalogues agree with help source; actual browser checks additionally required |
| fin-notes.exists | invariant | Nonempty root delivery notes |
| fin-notes.commands | invariant | Build/test/launch/health/migration commands all declared |
| fin-notes.trace | invariant | Verification declarations cite stable current FIN provision numbers |
| fin-notes.inputs | invariant | Required public input sample appears; exhaustive input closure partial |
| fin-notes.limitations | invariant | Explicit remaining operational limitation inventory |
| fin-notes.privacy | invariant | No raw private-key/JWT in delivery notes, real credentials separately scanned |
| fin-notes.should | invariant | Every applicable SHOULD has disposition; none invented |
| fin-regeneration.check | relational | Real generate check agrees with delivered outputs |
| fin-regeneration.stable | normalized | Five generated artifact byte hashes unchanged after two real regenerations from unchanged source definitions; default adapter strict determinism, semantic normalization not implemented |
| fin-regeneration.negative | exact | Corrupted generated artefact produces nonzero check exit |
| fin-verification.positive | relational | Noninteractive actual delivery check against declared running product |
| fin-verification.negative | exact | Invalid required product endpoint yields nonzero verification exit |
| fin-verification.privacy | invariant | Verification stdout/stderr scanned before hash-only evidence |
| fin-browser.languages | normalized | Actual browser offered locale values equal generated language catalogue |
| fin-browser.translations | relational | Actual browser visible translated help equals this actual live API content; legal publication overrides accepted |
| fin-browser.help | relational | Actual browser-used help/context keys exist in both generated catalogues and agree with real API mapping |
