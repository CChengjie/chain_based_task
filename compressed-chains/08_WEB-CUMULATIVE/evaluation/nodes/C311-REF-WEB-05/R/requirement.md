# C311-REF-WEB-05 原始需求

本文件只整理本节点对应的原始需求，不包含实现方案、代码、评测脚本或作者推导。
规范条款以下列来源中的原文为准；条款编号、MUST/SHOULD/MAY 及表格值均保留。

- 主规范：`corteza_document/implementer-specification-2dev-fe-be-zh.docx`（中文原文）
- 原始 RFP：`corteza_document/2021 311 CRM Software RFP.pdf`（用于背景和兼容性核对；当前节点以主规范的收窄条款为准）
- 节点追溯：`compressed-chains/08_WEB-CUMULATIVE/evaluation/nodes/C311-REF-WEB-05/source-clauses.md`（仅用于定位条款和标注来源缺口）

## 主规范原文摘录

本节点追溯到的条款编号：`7.1.1`、`7.1.6`、`12.4.1`、`12.4.2`、`6.7.1`、`6.7.3`、`8.4.1`、`15.1.1`、`6.2.1`、`6.2.5`、`6.3.1`、`6.3.2`、`6.4.1`、`6.4.4`、`8.4.2`、`8.4.3`、`12.5`、`13.1.2`。

> 7.1.1 平台管理员必须能够配置组织名称、徽标、图标、门户壁纸、登录页眉、公共页眉和页脚文本、原色、强调色和字体系列。

> 7.1.6 每个内容对象必须支持：
> (a) 征兵国；
> (b) 预览；
> (c) 出版；
> (d) 版本历史记录；
> (e) 回滚；和
> (f) 所选发布版本在公共门户上的可见性。

> 12.4.1 品牌预览必须在发布之前以移动设备、平板电脑和桌面宽度显示登录和公共门户表面。

> 12.4.2 发布的品牌必须：
> (a) 包含管理员提供的徽标替代文本；和
> (b) 确保主色和强调色满足 6.4.1 的对比度要求。

> 6.7.1 公共门户语言要求如下：
> (a) 门户必须支持英语、西班牙语和越南语；和
> (b) 英语是默认和后备语言。

> 6.7.3 翻译目录要求如下：
> (a) 提供的目录拥有此任务涵盖的标签、验证消息、状态标签、静态内容和上下文帮助；和
> (b) 缺失的翻译必须呈现相应的英文后备文本。
> 7 功能要求
> 以下功能是基线中所需的面向用户和系统的附加功能。

> 8.4.1 更改语言 更新显示语言时必须保留当前页面、服务器保存的状态和有效输入的表单值。

> 15.1.1 受控词汇必须使用表15.1.1-A中的值。
> 表 15.1.1-A ：受控词汇表
> 词汇
> 价值观
> 服务请求状态
> DRAFT、SUBMITTED、TRIAGED、ASSIGNED、IN_PROGRESS、RESOLVED、CLOSED、REOPENED
> 来源频道
> PORTAL_ANONYMOUS、PORTAL_AUTHENTICATED、STAFF_IN_PERSON、API
> 产地等级
> EXTERNAL, INTERNAL
> 构成关系
> PRIMARY_REQUESTER、AFFECTED_RESIDENT、PROPERTY_OWNER、REPORTER、ORGANISATION_CONTACT
> 提醒状态
> SCHEDULED、SNOOZED、COMPLETED、CANCELLED
> 提醒通道
> EMAIL, IN_APP
> 语言
> 英语、西班牙语、VI
> 自定义字段类型
> TEXT、INTEGER、DECIMAL、DATE、DATETIME、BOOLEAN、SINGLE_CHOICE、MULTI_CHOICE

> 6.2.1 该实现必须支持表 6.2.1-A 中的视口范围和相应的布局期望。
> 表 6.2.1-A ：支持的视口范围
> 班级
> CSS-像素宽度
> 所需行为
> 移动的
> 360-767
> 需要时采用单列布局；导航、表单、表格或卡片以及主要操作仍然可用。
> 药片
> 768-1023
> 自适应导航和多列布局使每个所需的操作都可见。
> 桌面
> 1024-1920
> 当文档视口保持在设备宽度内时，全体员工和公共工作流程仍然可用。

> 6.2.5 移动和平板电脑支持必须通过响应式 Web 应用程序提供。

> 6.3.1 该实现必须支持表6.3.1-A中的客户端和渲染引擎。
> 表 6.3.1-A ：支持的最少客户端
> 客户家属
> 最低版本
> 适用视口
> Windows 10 或更高版本上的 Microsoft Edge
> 128
> 桌面
> Windows 10 或更高版本上的 Google Chrome
> 128
> 桌面
> Windows 10 或 macOS 13 或更高版本上的 Firefox
> 128
> 桌面
> macOS 13 或更高版本上的 Safari
> 17 号
> 桌面
> iOS/iPadOS 上的 Safari
> 17 号
> 手机或平板电脑
> Android 上的 Chrome
> 128
> 手机或平板电脑

> 6.3.2 每个受支持的客户端必须完成相同的受支持工作流程，并具有等效的服务器可见结果。

> 6.4.1 登录、服务请求提交、请求状态查找和员工请求更新旅程必须符合 WCAG 2.2 AA 级。

> 6.4.4 状态更改和异步错误必须向辅助技术宣布，同时保留当前页面上下文。

> 8.4.2 在移动宽度下，宽员工数据集必须：
> (a) 使用响应式卡片、数据区域内的受控水平滚动或带有详细视图的精简列集；和
> (b) 将文档视口保持在设备宽度内。

> 8.4.3 主要操作必须通过键盘、指针和触摸交互支持的控件保持可访问。
> 9 数据、验证和持久性
> 本章包含实体形状、验证、词汇、保留和持久行为。

> 12.5 键盘和焦点

> 13.1.2 应用程序必须：
> (a) 可通过 APP_BASE_URL 联系；和
> (b) 将 GET /healthz 公开为公共健康端点。

## 来源缺口与适用性原文

以下内容逐字保留自节点追溯文件，用于防止把未定义的协议或作者推导扩展成需求：

> | Web console product, static asset topology, production build pipeline | PREREQUISITE / NO DIRECT SOURCE CLAUSE | No specific console, bundler, generated asset scheme or build command beyond source-defined Compose startup. |

## 来源状态

- 本文件中的引用块是来源文档原文摘录，不是重新表述。
- 具体适用性、继承关系和未解决缺口以同目录 `source-clauses.md` 为准；其中标记为 `AUTHOR-DERIVED`、`PREREQUISITE`、`INHERITED` 或 `SOURCE GAP` 的内容不应被当作新增客户需求。

