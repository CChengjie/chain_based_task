# WEB-RUNNER-PROFILE-004：当前运行浏览器夹具接口

2026-10-05。对应 `compressed-chains/08_WEB-CUMULATIVE/R/work-order.md` 与该节点 `R/contract-dag.yaml` 的120个 `late-web-*` current case。行为和原断言保持不变。

唯一入口仍为 `evaluation/run.sh`。每个WEBcase创建包含当前candidate、独立compose project、app service、实际loopback base、owned work_dir、当前scenario的context；调用 `runtime/provision_web_profile.py --base-url --context-json --scenario --output`。准备通过真实公开产品接口登录、创建隔离数据、取得实际标识，描述后续动作，不输出PASS。私有profile直接保存在ownedworkdir且0600，runner只在当前私有context的 `web_ui_profile` 中传给adapter。

成功仅保留去敏准备receipt（公开HTTP路径/状态/响应哈希、coverage_credit:false）。失败将真实去敏 `fixture_precondition_failure` 保留到context，由adapter记录BLOCKED；不能把缺乏真实前置换成成功。公开evidence不复制原profile、context、密码、session或动作内账号凭据。用户显式提供 `EVAL_WEB_UI_PROFILE` 时，runner保持该选择，不覆盖它。

浏览器运行沿用已有依赖环境；若只有通用 `PLAYWRIGHT_MODULE_PATH` / `PLAYWRIGHT_CHROMIUM_EXECUTABLE`，runner映射为WEBadapter既有 `EVAL_PLAYWRIGHT_MODULE` / `PLAYWRIGHT_CHROMIUM_PATH`（WEB模块路径须为可动态import的入口文件，例如 `playwright/index.mjs`；继承adapter的require入口可独立使用目录），不会猜测产品目录中的浏览器路径。没有真实依赖继续BLOCKED。

2026-10-05 修正真实配置分派：以step.adapter的精确allowlisted WEB路径识别，不以短scenario匹配 `late-web-*`。准备helper收到实际完整case ID（例如 `late-web-brand-publication`），browser仍收到原短scenario `publication`；context.env在依赖映射后生成，防止子进程缺少浏览器依赖。断言和matcher未修改。

新增 `tools/test_web_runner_profile.py` 五项接口回归通过（读取实际cases中的shell/publication配置、检查完整准备case ID与短执行scenario、非WEB adapter不误触发）；：成功profile只进入privatecontext、公开receipt没有privatecanary；准备失败保留实际reason；用户显式profile不被自动准备覆盖。它是runner接口回归，不是产品浏览器通过率。当前完整声明为3597、1033case、120currentcase含123current原子断言；独立最终核算工具在 `/tmp/web-final-score-audit.py`，正式评分需完整运行结束才计算。
