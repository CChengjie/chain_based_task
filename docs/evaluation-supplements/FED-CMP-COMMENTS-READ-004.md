# FED-CMP-COMMENTS-READ-004

依据 specification-first/episodes/C311-REF-CMP/R/work-order.md 14.6、annexes/compose-api.md 4.15：拥有parent record read authority的staff可以读取或添加INTERNAL/SHARED评论，不要求update权限，也不要求是record creator。

05/06 ref修复两道权限校验：comments POST不再归为record update；handler检查当前module read规则（含creator/department/district condition）。撤销read后即时403。空评论列表返回items数组[]。

新增测试CMPCommentsUseReadPermissionNotUpdateOrCreator覆盖：非creator、read-only service_agent添加SHARED comment成功并能读取；撤销read后403。对应DAG节点 `COV90-COV90-CMP-PERMISSION-COMMENT-SCOPE`、`COV90-COV90-CMP-COMMENT-FIXTURE`，evaluation case `cov90-cmp-permission-comment-scope`、`cov90-cmp-comment-fixture` 受此真实权限修复影响；该测试补充此前仅creator/admin正向路径未覆盖的边界，不修改workorder。
