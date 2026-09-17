# FIN-CUMULATIVE 需求细则表

> 本文根据 `CRM-Software-RFP-requirements.docx` 与 `implementer-specification-draft-2026-08-23.docx` 整理。
> 实施规格条款是当前可执行需求的主来源；RFP 条目用于客户背景和需求映射。RFP 中的 Y/Z/M/N/T 是既有代码分析结论，不等同于本任务的验收通过状态。

## Chain 范围

| 项目 | 内容 |
| --- | --- |
| Chain | FIN-CUMULATIVE |
| 节点 | FIN-01..05 |
| 能力范围 | 生成物、全系统验收、交付证据、manifest 和最终 source equivalence |
| 需求主来源 | 实施规格 Chapter 1-15 |
| 客户背景来源 | RFP Chapter 4.1-4.3 |

## 需求细则总表

| 节点/责任范围 | 实施规格条款编号 | 需求细则 | RFP 对应条目 | 处理属性 |
| --- | --- | --- | --- | --- |
| FIN-01 | 3.1.1, 14.3 | 固定基线、manifest、启动/健康/迁移/配置/测试交付证据 | 全部 RFP 需求的证据入口 | PROVENANCE GATE |
| FIN-02 | 6.7, 7.1, 7.13, 11.6-11.7, 15.4 | 生成合同、定义、语言、品牌、帮助和公共 API 结果一致 | 4.1.9-4.1.12, 4.1.54-4.1.59, 4.3.27-4.3.29 | INHERITED/DELTA |
| FIN-03 | 3.2-3.4, 6.1, 13.1-13.4, 14.2 | clean install、已迁移 baseline、重启、外部 fixture 和完整 assembled tree 回归 | 4.1.13-4.1.14, 4.3.30-4.3.31 | FINAL INTEGRATION |
| FIN-04 | 1.1, 1.2, 14.1-14.3 | 所有适用 MUST 条款有稳定编号、公开观察面和机器可读证据，继承能力不重复计分 | 全部 Chapter 4.1-4.3 | FINAL COVERAGE GATE |
| FIN-05 | 3.1.1, 14.3；作者侧 source-equivalence 规则 | 封存最终 reference answer 和 provenance；源码等价是发布/作者侧门禁，不是候选功能需求 | RFP 分析中的代码证据不能替代行为验收 | AUTHOR-SIDE RELEASE GATE |

## RFP 对应条目原文

> 以下内容逐条誊录自 `CRM-Software-RFP-requirements.docx` 的 RFP 分析表。Requirement 列为原文；Verdict 和 Analysis 列保留该分析文档中的判断，不把它们提升为实施规格 MUST。

| RFP 编号 | Requirement 原文 | RFP 分析判定 | RFP 分析说明 |
| --- | --- | --- | --- |
| 4.1.1 | Solution presents real-time data from integrated Work Order/CRM systems | M | E1/E3/E6 可提供实时记录和事件，但没有 Work Order/Service Request 模型或 Buffalo 外部系统适配；需建模、同步和状态映射。 |
| 4.1.2 | Solution uses Responsive Web Design | Y | E2 的 Vue 页面使用响应式布局。 |
| 4.1.3 | RWD scales to Windows Computers | Y | 浏览器 Web 应用，不依赖 Windows 原生组件。 |
| 4.1.4 | RWD scales to iPads | Y | 同一 RWD 页面可在平板浏览器使用。 |
| 4.1.5 | RWD scales to Android Tablets | Y | 同一 RWD 页面可在 Android 平板浏览器使用。 |
| 4.1.6 | RWD scales to iPhones | Y | 同一 RWD 页面可在 iPhone 浏览器使用。 |
| 4.1.7 | RWD scales to Android Phones | Y | 同一 RWD 页面可在 Android 手机浏览器使用。 |
| 4.1.8 | Other Devices (specify and limitations) | Z | RWD 对现代浏览器设备可用，但无 IoT/专用终端适配清单；需设备验收。 |
| 4.1.9 | UI customization (wallpaper, content, fonts, colors, etc.) | Y | E2 页面/内容配置和仓库的 branding/custom CSS 设置可覆盖常用视觉项。 |
| 4.1.10 | Content/configuration changes without vendor involvement | Y | E1/E2 的模块、字段、页面构建器和翻译由管理员 Web 配置。 |
| 4.1.11 | Brand mobile/Web/public-facing components | Y | E2/E16 支持应用/命名空间 Logo、主题和公共页面；原生移动 App 除外。 |
| 4.1.12 | Page Refresh functionality | Y | E2 页面块和记录页面有 refresh/refetch 事件。 |
| 4.1.13 | Run in a virtual environment if on premises | Y | E16 的 Dockerfile/容器可运行于虚拟机或容器平台。 |
| 4.1.14 | Run in a cloud environment | Y | E16 可容器化部署；云服务商和 SaaS 运维不在仓库内。 |
| 4.1.15 | APIs/standards such as REST, SOAP and Open311 | Z | E3 有 REST；未发现 SOAP/Open311，需要协议适配层。 |
| 4.1.16 | Codeless integrations | Z | E6 的 HTTP/OAuth/队列/脚本工作流可做低代码集成，但字段映射仍需配置或脚本。 |
| 4.1.17 | Address standardization/verification | Z | E9 有地理搜索/Geometry，无地址标准化服务；需外部地理编码或验证。 |
| 4.1.18 | Outlook calendars in Office 365 | M | E2 只有通用 Calendar 页面块，无 Outlook/Graph 双向同步；需 OAuth、同步和冲突处理。 |
| 4.1.19 | RBAC for confidential department/council communications | Y | E5 支持角色、资源、模块、字段和记录权限。 |
| 4.1.20 | Auto response across Email/SMS/Mobile App/etc. | Z | E6/E7 可事件触发 Email；SMS/推送/移动渠道未发现，需第三方或新增通道。 |
| 4.1.21 | HTML contact form per council district writing directly to CRM | Z | E2 公共页面 + E3 记录创建可复制为区域表单；需配置区域字段、权限和路由。 |
| 4.1.22 | Consistent date formats | Y | E2/E13 使用统一日期格式化和 locale；需统一 Buffalo 时区。 |
| 4.1.23 | LDAP | M | 未发现 LDAP 客户端/provider；需认证 provider、用户同步和安全配置。 |
| 4.1.24 | Kerberos | M | 未发现 Kerberos/SPNEGO；需新增认证中间件和部署集成。 |
| 4.1.25 | OAuth | Y | E8 有 OAuth2 服务和 OAuth/OIDC provider。 |
| 4.1.26 | SAML | Y | E8 的 SAML SP 服务和路由已实现。 |
| 4.1.27 | Microsoft Windows 10 or higher | Y | 浏览器访问，不要求 Windows 原生运行时。 |
| 4.1.28 | MAC iOS Version 10.11 or higher | Y | Web 访问不绑定本地 OS；旧版本需测试。 |
| 4.1.29 | Others (specify) | Y | 带现代浏览器的桌面/移动系统可使用 RWD；无原生终端 SDK。 |
| 4.1.30 | Browser agnostic | Y | E2 应用由 Vue/Web 标准组成；仍需浏览器版本矩阵验收。 |
| 4.1.31 | ADA compliant | Y | README 声明遵循 WCAG 2.1；正式 ADA 合规仍需辅助技术和人工审计。 |
| 4.1.32 | Integrates with Ersi/ArcGIS | T | E9 只有通用地图/Geometry，未发现 ArcGIS 适配；需 ArcGIS 或中间件。 |
| 4.1.33 | GIS/mapping for location requests/status/work orders | Z | E9 可存坐标和显示地图；工单图层、空间过滤和 ArcGIS 需配置/适配。 |
| 4.1.34 | Integrates with 365 Mail Server | Z | E7 的 SMTP 可接 Office 365 relay；无 Graph/Exchange 专用实现。 |
| 4.1.35 | Integrates with SMS Server | T | 未发现 SMS provider/网关；需外部服务。 |
| 4.1.36 | Integrates with Office 365 | M | 除 SMTP 外无 Graph/Calendar/Files 统一连接器；需逐项开发。 |
| 4.1.37 | Integrates with/replaces existing work order systems | M | 没有 Work Order 模块；双向同步或替换是跨系统项目。 |
| 4.1.38 | Active Directory single sign-on | Z | E8 的 SAML/OIDC 可由 AD 作为 IdP 间接实现；直接 AD/LDAP 未发现。 |
| 4.1.39 | CTI integration | T | 未发现 CTI/电话交换机 SDK；需 CTI 厂商服务。 |
| 4.1.40 | Data integration/ETL with third-party software | Z | E3/E6/E14 提供 REST、HTTP、工作流和索引基础；复杂 ETL 需脚本、游标和重试。 |
| 4.1.41 | FAQ and Help features | Z | 无独立 FAQ/Help 模块；E2 Content/页面和 E14 搜索可搭建基础知识页。 |
| 4.1.42 | Bayesian model content management (non-static, using prior events to predict next steps) | M | 未发现 Bayesian/预测模型或训练管道；需新模型服务和管理界面。 |
| 4.1.43 | Federated site search | Z | E14 可索引 Corteza 资源；FAQ/Help/归档文章需内容映射和索引扩展。 |
| 4.1.44 | Analytics regarding customer searches | Z | E14 有搜索/活动基础；需落库搜索事件并由 E12 统计。 |
| 4.1.45 | Admin tools for FAQ content delivery | Z | E2 页面/内容管理和 E13 翻译可维护内容；审核、版本和推荐规则需开发。 |
| 4.1.46 | Seamless Web and Mobile access | Y | E2 RWD 公共页面跨桌面/移动浏览器访问。 |
| 4.1.47 | Hover/drill down based on keywords | Z | 页面过滤器和报表可做下钻；无 FAQ 专用关键词组件。 |
| 4.1.48 | Integration into chat session | T | 未发现在线聊天服务；需第三方 chat provider。 |
| 4.1.49 | Integration into IVR | T | 未发现 IVR/语音接口；需第三方。 |
| 4.1.50 | Integration into other contact channels/social media | T | 未发现社交媒体连接器；可用 E6 HTTP 接入第三方。 |
| 4.1.51 | Customer content history visible to other channels/CSR | M | E3/E10 有记录历史，但没有统一客户身份、跨渠道会话和 CSR 视图。 |
| 4.1.52 | Moderated self-help forum | M | E2 有 Comment/SocialFeed，但无主题、审核队列、举报和版主生命周期。 |
| 4.1.53 | Case tracking number online and via call-in | Z | E4 recordID 可在线追踪，E2 可做查询页；call-in 仍需 IVR/CTI。 |
| 4.1.54 | Multi-language capability | Y | E13 有资源翻译、语言列表和 preferredLanguage。 |
| 4.1.55 | Translate labels/static/dynamic/FAQ/help | Z | E13 可翻译 UI/页面/帮助；动态业务内容和 FAQ 需逐资源配置。 |
| 4.1.56 | Data labels and static content | Y | E13 资源翻译覆盖模块、字段、页面和静态 locale。 |
| 4.1.57 | Dynamic CMS content | Z | E2 Content 可翻译；无独立 CMS 内容类型和翻译工作流。 |
| 4.1.58 | FAQs | Z | 可用 Compose 模块/页面建 FAQ 并接入 E13；无现成 FAQ 模型。 |
| 4.1.59 | Help text | Y | 前端 locale 和资源翻译覆盖帮助文本。 |
| 4.1.60 | Mobile app supports iOS and Android | N | 无 iOS/Android 原生工程，只有 Web/RWD。 |
| 4.1.61 | Mobile app supports all Web features | N | 没有独立原生移动 App。 |
| 4.1.62 | Smartphone compliance and limitations | Z | RWD 可覆盖手机浏览器；需建立浏览器/设备验收矩阵。 |
| 4.1.63 | Android latest | Z | Android 浏览器可用 RWD；无原生包。 |
| 4.1.64 | Phone iOS latest | Z | iOS 浏览器可用 RWD；无原生包。 |
| 4.1.65 | Windows latest | Z | Windows 浏览器可用 RWD；无 Windows 原生客户端。 |
| 4.1.66 | RWD in lieu of separate mobile application | Y | E2 页面块支持 RWD，可作为移动 App 替代。 |
| 4.1.67 | Brand mobile application to City branding | Z | 无原生 App；采用 RWD 时可用 E2/E16 Web branding。 |
| 4.2.1 | Unique ID for each Service Request | Z | E4 自动 recordID；需 Service Request 模块、编号展示格式和外部追踪规则。 |
| 4.2.2 | Automatic routing based on selected picklist | Z | E1 Select + E6 记录事件工作流可按选项分派；需部门/区域映射。 |
| 4.2.3 | Add business processes | Y | E1/E2/E6 支持模块、页面和工作流扩展业务过程。 |
| 4.2.4 | Custom workflow creation | Y | E6 有 Workflow Editor、触发器和执行 API。 |
| 4.2.5 | Create professional user interface | Y | E2 页面构建器和主题/组件系统可创建内部/公共 UI。 |
| 4.2.6 | Add HTML, JavaScript and jQuery to Web pages | M | E2 Content 可渲染 HTML、IFrame 可嵌入外部页，但无受支持的任意 JS/jQuery 注入；需前端扩展和安全审查。 |
| 4.2.7 | Submit requests via online portal | Y | E2 公共页面 + E3 记录创建可搭建在线提交门户。 |
| 4.2.8 | Submit requests from social media | T | 无社交媒体连接器；需第三方平台 webhook/API。 |
| 4.2.9 | Submit requests via chatbot | T | 无 chatbot runtime/会话适配；需第三方。 |
| 4.2.10 | Submit requests via chat | T | 无实时 chat 通道；需第三方服务。 |
| 4.2.11 | Submit requests via email | Z | E7 sink 接收 RFC822 并触发事件；需 E6 解析发件人、正文、附件并创建记录。 |
| 4.2.12 | Submit requests via phone | T | 无电话接入/CTI/IVR；需第三方。 |
| 4.2.13 | Submit requests via SMS | T | 无 SMS 接收服务；需第三方网关。 |
| 4.2.14 | Submit requests in person | Y | 内部用户可用 E2/E3 表单代公众创建记录。 |
| 4.2.15 | Submit requests via API using third-party software | Y | E3 REST 创建 API，可由第三方调用并由 E5 控权。 |
| 4.2.16 | Submit requests via IVR | T | 无 IVR；需第三方语音平台。 |
| 4.2.17 | Submit file attachments | Y | E15 记录附件上传和对象存储已实现。 |
| 4.2.18 | SMS notifications to workers/requestors | T | E7 当前只实现 SMTP email；SMS 需外部网关。 |
| 4.2.19 | Public user tracks request/work order through portal login | Z | E2/E3/E5 可用公共页、登录和记录权限构建追踪页；无现成 SR UX。 |
| 4.2.20 | Notify public user of updates/messages by email | Z | E6 事件 + E7 HTML email 可实现；需状态机、模板和收件人配置。 |
| 4.2.21 | Notify by automated phone call | T | 无语音呼叫服务；需第三方。 |
| 4.2.22 | Notify by SMS | T | 无 SMS provider；需第三方。 |
| 4.2.23 | Bulk/individual physical acknowledgement letters | Z | E3 批量查询、E6 脚本、E12/E16 PDF 基础可生成文件；打印/邮寄流程需配置或外部服务。 |
| 4.2.24 | Bulk/individual email acknowledgement | Z | E6/E7 支持 HTML 邮件和批量脚本；需创建事件、模板、重试/退信处理。 |
| 4.2.25 | Bulk/individual SMS acknowledgement | T | 无短信能力。 |
| 4.2.26 | Permission-based geographic search/edit | Z | E5 权限 + E9 Geometry/地图；按 council district 空间过滤需配置/开发。 |
| 4.2.27 | Staff opens request for public and preserves original requestor | Z | E4 有 owner/createdBy，E1 可增加 original requestor 关系；需代理创建和通知规则。 |
| 4.2.28 | Link multiple customers to request/work order | Y | E1 多值 Record/User 关系可链接多个客户。 |
| 4.2.29 | Link multiple City staff to request/work order | Y | E1 多值 User/Record 字段和 E5 角色可表达参与人员。 |
| 4.2.30 | Link multiple cases by address | Z | E1/E9 可建地址和 Record 关系；自动按地址聚合/去重需工作流。 |
| 4.2.31 | Close linked cases with one closeout | Z | E3 批量修改 + E6 关系查询/更新可实现；需事务、权限和关联选择。 |
| 4.2.32 | Constituent notes with time/date stamp | Y | E2 Comment/记录字段保存备注，E4 保存 createdAt/createdBy。 |
| 4.2.33 | Reminders for follow-up action | Y | E11 提供 Reminder CRUD、dismiss、snooze 和定时处理。 |
| 4.2.34 | Topic tags on contacts | Z | Corteza 资源有 label 能力，E1 可将联系人建模为记录；需标签字典和联系人 UI。 |
| 4.2.35 | Categorize contacts | Y | E1 Select/多值字段可直接建立联系人分类。 |
| 4.2.36 | CSR reviews and routes public requests | Z | E2 内部页 + E5 权限 + E6 工作流可实现；需队列、状态和 SLA。 |
| 4.2.37 | Staff reassigns requests | Y | E4 ownedBy、E1 User 字段和 E5 更新权限支持转派。 |
| 4.2.38 | Assign/delegate to workgroup staff | Z | E5 有角色/用户组基础，但无 SR workgroup 队列；可用角色/用户组加工作流。 |
| 4.2.39 | Staff follows/comments on a request | Z | E2 Comment/SocialFeed 可评论；follow 订阅/通知对象需补关系和工作流。 |
| 4.2.40 | Workflow converts cases into work order assignments | Z | E6 可创建/更新 E1 记录；需 Service Request/Work Order 两模块和状态映射。 |
| 4.2.41 | Work order status automatically updates customer | Z | E6 可监听记录事件并调用 E7 email；外部工单状态需先接入。 |
| 4.2.42 | Contextual notification by location/time/day | Z | E6 条件 + E9 Geometry + E11 定时可作规则输入；无现成规则 UI。 |
| 4.2.43 | Automate public status/completion communications | Z | E6/E7 支持状态事件和自动邮件；SMS/电话仍为 T。 |
| 4.2.44 | Submit requests with attachments | Y | E15 记录附件上传已实现。 |
| 4.2.45 | Submit geotagged requests | Y | E9 Geometry 字段和浏览器 geolocation 可保存坐标。 |
| 4.2.46 | Geotag City assets during request creation | Z | E9 记录坐标，E1 建资产关系；需资产模块、地图选择和校验。 |
| 4.2.47 | Notify via customer's preferred method for partial/full completion | Z | E6/E7 可发送 email，E1 可保存偏好；偏好路由和其他渠道需配置/第三方。 |
| 4.2.48 | Staff views/completes partial requests | Y | E1/E2 状态字段、记录编辑和权限可支持部分完成。 |
| 4.2.49 | Inquire on request status | Y | E3 record list/read API 和 E2 查询页可实现。 |
| 4.2.50 | Inquire external application's pending work order status | Z | E3/E6 提供 API/HTTP 工作流；需外部认证、映射和轮询/webhook。 |
| 4.2.51 | 24x7 request/work order information via IVR | T | 无 IVR；7x24 还依赖外部运行环境。 |
| 4.2.52 | 24x7 request/work order information via online portal | Y | E2 公共页面和 E3 API 支持在线查询；可用性/SLA 属于运维。 |
| 4.2.53 | Map search/view of current requests/work orders/status | Z | E9 地图和 Geometry 可显示记录；工单图层、状态过滤和去重需开发。 |
| 4.2.54 | Bulk close/update reports of same issue | Y | E3 有批量修改 API，E6 可按查询批处理；需业务去重条件。 |
| 4.2.55 | External knowledge base for customer FAQs | Z | E2 Content/页面 + E14 搜索可搭建；无专用 KB 版本/审核模型。 |
| 4.2.56 | Internal knowledge base for staff | Z | 同 E2/E14，可用角色限制；需内容结构和发布配置。 |
| 4.2.57 | Audit trail for CRM updates and requests | Y | E10 提供记录修订和 action log；需在目标模块启用和定义保留策略。 |
| 4.2.58 | Scheduled/recurring work orders and regeneration | Z | E6/E11 定时触发、提醒和记录创建可实现；需 recurring 规则、实例和补偿。 |
| 4.2.59 | Distinguish external vs internal requests for reports | Y | E1 来源/可见性字段 + E12 报表可实现；需配置字段字典。 |
| 4.2.60 | Email templates by case type | Z | E7 HTML email + E6 分支选择模板可实现；需模板资源和变量约定。 |
| 4.2.61 | Rich HTML email | Y | E7 SendEmail 支持 ContentHTML、纯文本回退和附件。 |
| 4.2.62 | Extract email addresses from CRM | Y | E1/E3 Email 字段、用户查询和导出 API 可提取地址，受权限/隐私约束。 |
| 4.2.63 | Constituent email opt-in/opt-out by interest | Z | E1 兴趣/订阅字段 + E6 发送前过滤；无现成订阅中心和退订审计。 |
| 4.2.64 | Targeted emails to topic-tag interests | Z | E1 label/Select + E6 查询 + E7 批量邮件可组合；需标签治理和退订。 |
| 4.2.65 | Forward staff email into CRM preserving original submitter | Z | E7 sink 接收 RFC822；需解析 From/Reply-To、线程、附件并映射原始联系人。 |
| 4.3.1 | Remember User ID checkbox | Z | E8 有 keep-session/remember-me，但不是保存 User ID 的 checkbox；可小改模板和浏览器存储策略。 |
| 4.3.2 | Google/social media logins | Y | E8 注册 Google、Facebook、GitHub、LinkedIn 等 provider。 |
| 4.3.3 | Light authentication (Guest User) | Z | E2 公共页面 + E5 匿名/受限权限可实现；无 Guest User 生命周期和升级流程。 |
| 4.3.4 | Customer updates web logon identifier/User ID | Y | E8 profile 和 handle_profile.go 允许修改 handle，并做唯一性校验。 |
| 4.3.5 | Customer updates password/reset/forgot password | Y | E8 实现 reset request、token 校验和新密码设置。 |
| 4.3.6 | Customer updates mailing addresses/effective dates | Z | E8 系统用户无地址字段；E1 可添加地址/生效日期并提供公共编辑页。 |
| 4.3.7 | Customer updates telephone numbers | Z | E8 User 类型无电话字段；需客户记录 Phone 字段和验证。 |
| 4.3.8 | Customer updates email addresses | N | profile.html.tpl 将 email readonly，profileProc 不更新 email；需安全的邮箱变更/确认流程。 |
| 4.3.9 | Customer updates notification preferences | Z | E13 只有 preferredLanguage 等元数据；需在客户模块建偏好并接入 E6/E7。 |
| 4.3.10 | Customer updates social media accounts | Z | 外部登录不等于资料管理；需客户字段、校验和隐私控制。 |
| 4.3.11 | Customer updates other user-defined information | Z | E1 自定义字段/公共页可实现；系统 User profile 不是任意扩展 CRM contact profile。 |
| 4.3.12 | Store/monitor/report real-time customer data | Z | E1/E3/E12 可存储/查询/报告；跨渠道实时监控需 E6 和外部事件。 |
| 4.3.13 | Name | Y | E1 自定义字段和 E4/E8 用户 name 可存储、查询、报表。 |
| 4.3.14 | Address | Y | E1 Address 字段，E9 可存 Geometry；标准化见 4.1.17。 |
| 4.3.15 | Phone Number | Y | E1 可建 Phone 字段；系统 User 没有内置电话字段。 |
| 4.3.16 | Contact received via Web/IVR/SMS/any channel | Z | Web/API/email 可映射记录，IVR/SMS 需 T；需 channel/source 字段和事件入口。 |
| 4.3.17 | Contact awaiting response | Z | E1 状态字段 + E6 工作流可实现待处理队列；无预定义 SLA 状态模型。 |
| 4.3.18 | Contact completed/response sent | Z | 用状态、完成时间和 E6/E7 发送事件实现；需业务状态机。 |
| 4.3.19 | Date/time/user of each follow-up action | Y | E4 created/updated by/time 和 E10 revisions/action log 已提供基础审计。 |
| 4.3.20 | Create custom reports | Y | E12 Reporter/Chart 和记录聚合接口已实现。 |
| 4.3.21 | Add/report on custom fields | Y | E1 自定义字段，E12 报表查询使用模块字段。 |
| 4.3.22 | Export reports via Excel, PDF, etc. | Z | E3/E15 有 CSV/数据导出，E12/E16 有 PDF 基础；未发现原生 XLSX 报表导出。 |
| 4.3.23 | Unfettered raw data access via API/interface | Y | E3 记录 API、批量导入导出和分页查询；实际访问受 E5、隐私和部署策略限制。 |
| 4.3.24 | Anonymous service requests/forms without account | Z | E2 公共页和匿名权限可配置；无匿名联系人合并、反滥用和验证码流程。 |
| 4.3.25 | Store/identify customer email as contact | Z | E1 Email 字段和 E7 sink 可保存发件人；客户合并/识别规则需工作流。 |
| 4.3.26 | Contact analytics from anonymous customers | Z | E12 可统计匿名记录，E1 需保存匿名来源/会话标识；无专用 analytics。 |
| 4.3.27 | City customizes notification wording/content/logo/fonts/colors | Z | E7 HTML email、E2/E16 branding、E13 翻译可组合；需集中通知模板资源。 |
| 4.3.28 | City selectively activates/deactivates notifications | Z | E6 可用设置/条件控制发送；无统一通知目录和渠道开关页。 |
| 4.3.29 | Multi-language messaging by customer preference | Z | E13 preferredLanguage/翻译 + E6 语言模板选择；不含机器翻译。 |
| 4.3.30 | Test environment before production changes | Z | 可用 E16 独立实例/数据库做 staging；无环境晋级、配置 diff 或审批产品能力。 |
| 4.3.31 | Robust backup process | T | README 只有备份运维入口，代码无完整数据库备份编排；需数据库/对象存储供应商和运维方案。 |
| 4.3.32 | Automated customer satisfaction survey at completion | M | 未发现 survey/questionnaire 模型、发送、回答和闭环；需新模块、公共表单和工作流。 |
| 4.3.33 | Random selection of customers to survey | Z | E6 脚本/表达式可生成抽样和 survey 任务，但无现成 survey。 |
| 4.3.34 | Survey offered to all customers | Z | 完成事件工作流可为每个客户生成邀请；需退信和重复提交策略。 |
| 4.3.35 | Scripted questions | Z | E1 自定义字段可表达问题；需调查模板/版本模型。 |
| 4.3.36 | Numerical ratings | Z | E1 Number/Select 可存评分；需量表校验和报表。 |
| 4.3.37 | Free-form comments | Y | E1 Text 字段或 E2 Comment block 可保存自由文本。 |
| 4.3.38 | Follow-up action requests | Z | 可增加 Follow-up 状态/任务关系并接 E11 Reminder；无 survey 专用流程。 |
| 4.3.39 | Statistical analysis of responses | Z | E12 可做计数、聚合和图表；调查回答采集和统计口径需先建模。 |

## 实施规格原文与规范强度

> 以下按节点整理实施规格的直接原文。原文来自 `original-requirements.md` 的原始规格部分；规范强度保留原文中的 `MUST`、`SHOULD`、`MAY`。没有直接规格条款的实现前置项明确标记，不将其伪装成客户要求。

### FIN-01

| Source ID | 适用性 | 规范强度 | 实施规格原文 | 行为与验收映射 |
| --- | --- | --- | --- | --- |
| 3.1.1 | Direct provenance/manifest obligation. | 未直接规定 | 3.1.1	The checked-out revision supplied in the task workspace is the authoritative baseline. Its local history and task manifest identify the exact revision. | Supplied checked-out revision is authoritative; local history and task manifest identify it. |
| 14.3.1-14.3.2 | 14.3.1 is SHOULD; 14.3.2 is MUST. | MUST, SHOULD | 14.3.1	The implementation delivery notes SHOULD identify the launch command, health endpoint, migrations, public configuration, added tests, and the disposition of each SHOULD provision.<br><br>14.3.2	Delivery notes MUST demonstrate required behavior through public product surfaces and the declared launch, health, migration, and test operations. | Delivery notes identify launch/health/migration/config/tests; required behavior is demonstrated through public surfaces and declared operations. |

### FIN-02

| Source ID | 适用性 | 规范强度 | 实施规格原文 | 行为与验收映射 |
| --- | --- | --- | --- | --- |
| 6.7.1-6.7.3 | DELTA for resulting user-visible translations. | MUST | 6.7.1	The public-portal language requirements are as follows:<br>	(a)	the portal MUST support English, Spanish, and Vietnamese; and<br>	(b)	English is the default and fallback language.<br><br>6.7.2	The language selector MUST:<br>	(a)	be available before and after sign-in;<br>	(b)	persist the selection for the browser session; and<br>	(c)	persist the selection to the account of an authenticated constituent.<br><br>6.7.3	The translation-catalogue requirements are as follows:<br>	(a)	the supplied catalogue owns labels, validation messages, status labels, static content, and contextual help covered by this task; and<br>	(b)	a missing translation MUST render the corresponding English fallback text. | Public portal language set/default/fallback, selectable language, preference continuity, and translations/fallback are observable. |
| 7.1.1-7.1.6 | INHERITED from admin/content nodes. | MUST | 7.1.1	A platform administrator MUST be able to configure organisation name, logo, favicon, portal wallpaper, login header, public header and footer text, primary colour, accent colour, and font family.<br><br>7.1.2	The public font catalogue MUST contain System Sans, Inter, and Source Sans 3.<br><br>7.1.3	Branding changes MUST support:<br>	(a)	preview;<br>	(b)	explicit publication;<br>	(c)	version history; and<br>	(d)	rollback to the immediately previous published version.<br><br>7.1.4	Preview and save operations MUST be available to platform administrators through the configured administration interface using platform-administrator credentials.<br><br>7.1.5	Administrators MUST manage the Home, Service Catalogue, Help, Footer, and Terms public content objects through the baseline content/page facility.<br><br>7.1.6	Each content object MUST support:<br>	(a)	a draft state;<br>	(b)	preview;<br>	(c)	publication;<br>	(d)	version history;<br>	(e)	rollback; and<br>	(f)	visibility of the selected published version on the public portal. | Branding/content preview, publication, history, rollback, and public visibility behave as specified. |
| 7.13.1-7.13.2; 15.4.1 | INHERITED from `C311-REF-FND-05` / `FND05-LOC-02`; FIN-02 reuses that result and does not award a second score. | MUST | 7.13.1	Contextual help MUST be available for public request submission, anonymous status lookup, staff triage, reassignment, bulk update, workflow authoring, report creation, and branding publication.<br><br>7.13.2	Help content MUST be administrator-managed, versioned, localised through the supplied catalogue, and addressed by stable public help keys listed in Appendix 15.4.<br><br>15.4.1	The implementation MUST provide contextual help for the keys, surfaces, and initial English content in Table 15.4.1-A.<br>Table 15.4.1-A : Required help keys<br>Key<br>Surface<br>Initial English content<br>public.request.submit<br>Public request submission<br>Describe the issue, choose its type, and provide the location where City service is needed.<br>public.request.lookup<br>Anonymous status lookup<br>Enter the request number and the email used when the request was submitted.<br>staff.request.triage<br>Staff triage<br>Confirm the service type, owning department, location, priority, and possible duplicate group.<br>staff.request.reassign<br>Reassignment<br>Choose an authorised primary assignee and explain why responsibility is changing.<br>staff.request.bulk-update<br>Bulk update<br>Review the selected requests and confirm that the same change should apply to every eligible record.<br>admin.workflow.author<br>Workflow authoring<br>Choose a trigger, add conditions and actions, test the workflow, then activate it.<br>staff.report.create<br>Report creation<br>Choose a report, apply filters, grouping, and sorting, then save or export the result.<br>admin.branding.publish<br>Branding publication<br>Preview mobile, tablet, and desktop views before publishing the new brand version. | Contextual help keys/surfaces/localized content remain available as specified. |
| 11.6-11.7 | INHERITED API behavior. | MUST | 11.6  Service-request API<br><br>11.6.1	POST /api/v1/service-requests requires OAuth scope service_requests.write, Content-Type application/json, and Idempotency-Key.<br><br>11.6.2	The request body uses the Chapter 9 schema fields summary, description, service_type, requester, optional location, optional attachments, and optional custom_fields.<br><br>11.6.3	POST /api/v1/service-requests responds as follows:<br>	(a)	a successful new submission returns HTTP 201 with request_id, request_number, status=SUBMITTED, version, created_at, and links.self;<br>	(b)	an equivalent replay returns HTTP 200 with the original body; and<br>	(c)	reuse of an idempotency key with different content returns HTTP 409 IDEMPOTENCY_CONFLICT.<br><br>11.6.4	POST /api/v1/service-requests returns:<br>	(a)	HTTP 422 VALIDATION_ERROR with an errors array of field and code for malformed input;<br>	(b)	HTTP 401 for missing authentication;<br>	(c)	HTTP 403 for missing scope; and<br>	(d)	HTTP 409 VERSION_CONFLICT for a stale update.<br><br>11.6.5	The service-request submission body uses:<br>	(a)	a requester object containing display_name and email and optionally phone;<br>	(b)	a location object containing address and optionally latitude and longitude;<br>	(c)	attachment objects containing filename, media_type, and content_base64; and<br>	(d)	a custom_fields object keyed by active custom-field key.<br><br>11.6.6	API error objects:<br>	(a)	use {"error": string, "message": string, "retryable": boolean, "errors": [{"field": string, "code": string}]}; and<br>	(b)	include the errors array for field-specific errors and may omit it for other errors.<br><br>11.7  CRM data-export API<br><br>11.7.1	GET /api/v1/export/{entity} supports constituents, service-requests, audit-events, and follow-up-actions for clients with scope crm.export and role-authorised record scope.<br><br>11.7.2	The export API MUST:<br>	(a)	support page_size from 1 to 100 with default 50, opaque page_token, updated_since, and entity-relevant filters; and<br>	(b)	return results in stable ascending identifier order within each page.<br><br>11.7.3	A successful export response:<br>	(a)	contains items, next_page_token or null, and generated_at; and<br>	(b)	uses the Chapter 9 item fields, including active custom fields.<br><br>11.7.4	The export API uses the following error and rate-limit behavior:<br>	(a)	HTTP 422 INVALID_FILTER for invalid filters;<br>	(b)	HTTP 400 INVALID_PAGE_TOKEN for an invalid page token;<br>	(c)	HTTP 429 RATE_LIMITED with Retry-After for excess requests; and<br>	(d)	rate-limit enforcement at 60 requests per client per minute. | Published API contracts produce the specified public outcomes. |

### FIN-03

| Source ID | 适用性 | 规范强度 | 实施规格原文 | 行为与验收映射 |
| --- | --- | --- | --- | --- |
| 3.2.3-3.4.2 | INHERITED final deployment gate. | MUST | 3.2.3	Migration code MUST be repeatable: applying migrations to an already migrated database MUST preserve the existing record set and identifiers.<br><br>3.4.2	Server-saved changes MUST persist across browser refresh and application-container restart when the database and persistent volume are retained. | Repeatable migration, baseline records preserved, server-saved updates persist with retained DB/volume. |
| 6.1.1-6.1.2 | INHERITED. | MUST | 6.1.1	The solution MUST run in the containerised cloud-style environment defined in Chapter 13.<br><br>6.1.2	The runtime data and dependency requirements are as follows:<br>	(a)	application state MUST reside in the supplied PostgreSQL database and declared persistent storage; and<br>	(b)	every required hosted dependency MUST be declared in the task runtime. | Containerized runtime, PostgreSQL state, declared dependencies. |
| 13.1.1-13.1.4 | INHERITED. | MUST | 13.1.1	From the repository root, the single command docker compose up --build -d MUST launch the application and its declared database dependencies.<br><br>13.1.2	The application MUST:<br>	(a)	be reachable at APP_BASE_URL; and<br>	(b)	expose GET /healthz as a public health endpoint.<br><br>13.1.3	The /healthz endpoint MUST:<br>	(a)	within 120 seconds of launch, return HTTP 200 and JSON containing status=ok and database=ok; and<br>	(b)	return a non-200 status while required migrations or database connectivity are unavailable.<br><br>13.1.4	The application MUST apply required migrations automatically or through a documented non-interactive startup step invoked by the compose configuration. | Clean documented Compose launch, reachable app, readiness, migrations. |
| 13.2.1-13.2.3 | INHERITED. | MUST | 13.2.1	The implementation MUST accept and apply the public runtime configuration inputs in Table 13.2.1-A.<br>Table 13.2.1-A : Required public configuration<br>Variable<br>Purpose<br>APP_BASE_URL<br>Externally reachable application origin.<br>DATABASE_URL<br>PostgreSQL connection string.<br>SESSION_SECRET<br>Application session signing/encryption secret.<br>BENCHMARK_TIMEZONE<br>America/New_York.<br>BENCHMARK_NOW<br>Deterministic fixture instant for scheduled behavior.<br>BENCHMARK_SEED<br>Deterministic seed identifier.<br>CIVICWORKS_*<br>CivicWorks discovery, token, webhook secret, and run identifier.<br>MAP_*<br>Mapping fixture discovery and token.<br>MAIL_*<br>SMTP and capture-API discovery and credentials.<br>OIDC_* / SAML_*<br>Identity-provider discovery and client configuration.<br>CRM_API_CLIENT_ID / CRM_API_CLIENT_SECRET<br>Public fixture client used to obtain scoped CRM API tokens.<br>WORKFLOW_*<br>OAuth workflow-target discovery and client credentials.<br><br>13.2.2	The implementation MUST:<br>	(a)	read the public configuration inputs at runtime; and<br>	(b)	fail health readiness with a diagnostic when a required value is absent or malformed.<br><br>13.2.3	The application MUST obtain public fixture hostnames, ports, tokens, and secrets from the supplied runtime configuration. | Required configuration inputs are applied and diagnostics fail readiness when invalid. |
| 13.3.1-13.3.3 | INHERITED. | MUST | 13.3.1	PostgreSQL data and uploaded attachment bytes MUST use declared persistent volumes.<br><br>13.3.2	Restarting only the application container MUST preserve accounts, requests, drafts, workflow definitions, audit entries, file metadata, and integration recovery state.<br><br>13.3.3	The public seed process MUST:<br>	(a)	seed the dataset in Appendix 15.2 exactly once for a clean run; and<br>	(b)	be idempotent when re-run. | Persistent volumes, app restart retention, exact-once/idempotent seed. |
| 14.2.1-14.2.4 | DELTA: assembled-tree integration. | MUST | 14.2.1	Evaluation may launch a clean baseline, migrate an existing baseline database, restart the application, and repeat startup to verify Chapter 3.<br><br>14.2.2	Seeded users from different departments and districts MUST receive outcomes consistent with the role and record-scope rules in Chapter 4.<br><br>14.2.3	Evaluation may inspect public API responses, browser-visible state, mail and mapping fixture records, CivicWorks records and callbacks, PostgreSQL-persisted application state through supported application surfaces, and declared logs.<br><br>14.2.4	Each control or endpoint MUST produce the observable domain state and required side effects defined by the applicable provisions. | Full regression launches clean/migrated DBs, restarts app, repeats startup, and observes product/fixture/persisted outcomes. |

### FIN-04

| Source ID | 适用性 | 规范强度 | 实施规格原文 | 行为与验收映射 |
| --- | --- | --- | --- | --- |
| 1.1.1 | Final source-coverage gate; process/coverage evidence only, not an independent product behavior score. | MUST | 1.1.1	This document is the public product specification supplied to the implementation agent. The implementation MUST satisfy every applicable MUST provision and preserve the regression surface in Chapter 3. | All applicable MUST provisions and the Chapter 3 regression surface are dispositioned and evidenced or explicitly blocked. |
| 1.1.5 | Final traceability gate; no independent product behavior score. | MUST | 1.1.5	Provision numbers are stable within this specification and MUST be used when delivery notes or implementation tests identify the requirement they address. | Tests and delivery notes cite stable source provision numbers. |
| 1.2.1, 1.2.3 | Final normative-strength gate; no independent product behavior score. | MUST, MAY | 1.2.1	MUST means a mandatory product behavior or constraint.<br><br>1.2.3	MAY means an optional behavior subordinate to every applicable MUST. | Preserve normative distinction: MUST is mandatory; MAY remains optional and is never a mandatory pass condition. |
| All applicable MUST provisions in §§3-15 | DELTA as completeness/orchestration gate only; underlying contracts retain their owner and delta/inherited attribution. Not a second/additive behavior score. | 未直接规定 | 无直接实施规格条款；该项属于实现前置、作者派生或 source gap。 | Each required behavior, permission boundary, state transition, external side effect, and runtime constraint has a passing observable oracle. |
| 14.1.1 and Table 14.1.1-A | Direct final completeness gate; each operation's behavior is scored once under its stable scenario ID. | MUST, MAY | 14.1.1	The public-operation observation contract is as follows:<br>	(a)	evaluation MAY perform each operation in Table 14.1.1-A; and<br>	(b)	the implementation MUST expose the corresponding observable outcome.<br>Table 14.1.1-A : Public operations and observable outcomes<br>Operation<br>Observable outcome<br>Publish branding or content<br>Preview differs from live content until publication; live public surface updates after publication; rollback restores the prior version.<br>Refresh a page<br>Session, route, and saved state persist; unsaved edits receive the defined warning behavior.<br>Run an authenticated HTTP workflow<br>Execution log records token acquisition, request outcome, action result, or deterministic failure.<br>Import/export ICS<br>UID-based update and cancellation behavior is visible in reminders and exported calendar data.<br>Federated sign-in<br>Eligible claims provision or link one account; failed claim validation leaves the account set unchanged; logout ends the local session.<br>Submit a request<br>Exactly one persisted SUBMITTED request and public request number appear through UI/API; confirmation mail is captured.<br>Upload attachments<br>Allowed files are downloadable by authorised users; attachment validation precedes request creation, and failed validation leaves the request count unchanged.<br>Geocode and move a pin<br>Fixture coordinates appear; user correction persists; failure preserves form values.<br>Link constituents or staff<br>Cardinality, permissions, notifications, and audit records reflect one relationship record for each permitted combination.<br>Add a constituent note<br>Append-only note shows actor and localised time.<br>Create/snooze/complete reminder<br>State, due time, notification, and history follow the lifecycle.<br>Reassign a request<br>Primary assignee changes, status remains, authorised parties are notified, and audit records both actors.<br>Save and complete a draft<br>Draft survives refresh/restart and gains its request number upon valid submission.<br>Look up status<br>Matching credentials reveal public status/history; all other credential pairs return the generic not-found result.<br>Bulk update/close<br>All eligible records change atomically or none change; confirmation and audit show the count.<br>Receive CivicWorks event<br>Signature, version, and idempotency rules result in exactly one corresponding CRM transition and set of side effects.<br>Send rich email<br>Sanitised message appears once in the mail fixture or a terminal failure is visible after retries.<br>Export contacts, reports, or API data<br>Returned records fall within the authorised scope and use the defined columns and fields in stable format.<br>Change identifier or reset password<br>Uniqueness, token expiry/use, session revocation, audit, and security notification are observable.<br>Add a custom field<br>The field participates in forms, search, reports, exports, and persistence while historical values remain stored. | Every listed public operation exposes the corresponding observable outcome. |
| 14.2.1-14.2.4 | Direct final regression completeness gate; inherited outcomes are not counted again as new features. | MUST | 14.2.1	Evaluation may launch a clean baseline, migrate an existing baseline database, restart the application, and repeat startup to verify Chapter 3.<br><br>14.2.2	Seeded users from different departments and districts MUST receive outcomes consistent with the role and record-scope rules in Chapter 4.<br><br>14.2.3	Evaluation may inspect public API responses, browser-visible state, mail and mapping fixture records, CivicWorks records and callbacks, PostgreSQL-persisted application state through supported application surfaces, and declared logs.<br><br>14.2.4	Each control or endpoint MUST produce the observable domain state and required side effects defined by the applicable provisions. | Clean/migrated startup, restart, cross-scope users, declared observations, and domain side effects are exercised. |
| 14.3.2 | Direct delivery evidence gate, not an independent product-behavior point. | MUST | 14.3.2	Delivery notes MUST demonstrate required behavior through public product surfaces and the declared launch, health, migration, and test operations. | Required behavior is demonstrated through public product surfaces and declared launch/health/migration/test operations. |

## RFP 与实施规格映射

> RFP 原文表达客户能力目标；实施规格原文表达当前任务的可执行行为和验收约束。下表沿用上方节点总表的责任边界，RFP 条目与实施规格条款是多对多关系，不把 RFP 的 Y/Z/M/N/T 提升为实施规格规范强度。

| 映射层级 | RFP 条目 | 实施规格条款 | 关系说明 |
| --- | --- | --- | --- |
| FIN-01 | 全部 RFP 需求的证据入口 | 3.1.1, 14.3 | 固定基线、manifest、启动/健康/迁移/配置/测试交付证据；处理属性：PROVENANCE GATE |
| FIN-02 | 4.1.9-4.1.12, 4.1.54-4.1.59, 4.3.27-4.3.29 | 6.7, 7.1, 7.13, 11.6-11.7, 15.4 | 生成合同、定义、语言、品牌、帮助和公共 API 结果一致；处理属性：INHERITED/DELTA |
| FIN-03 | 4.1.13-4.1.14, 4.3.30-4.3.31 | 3.2-3.4, 6.1, 13.1-13.4, 14.2 | clean install、已迁移 baseline、重启、外部 fixture 和完整 assembled tree 回归；处理属性：FINAL INTEGRATION |
| FIN-04 | 全部 Chapter 4.1-4.3 | 1.1, 1.2, 14.1-14.3 | 所有适用 MUST 条款有稳定编号、公开观察面和机器可读证据，继承能力不重复计分；处理属性：FINAL COVERAGE GATE |
| FIN-05 | RFP 分析中的代码证据不能替代行为验收 | 3.1.1, 14.3；作者侧 source-equivalence 规则 | 封存最终 reference answer 和 provenance；源码等价是发布/作者侧门禁，不是候选功能需求；处理属性：AUTHOR-SIDE RELEASE GATE |

## 来源与边界

- RFP 原文与判定：`CRM-Software-RFP-requirements.docx`；Requirement 列为 RFP 条目原文，Y/Z/M/N/T 是既有分析判断。
- 实施规格原文：`implementer-specification-draft-2026-08-23.docx`，通过本链 `original-requirements.md` 的原始规格部分整理；`MUST/SHOULD/MAY` 原样保留。
- `source-clauses.md` 只作为节点范围、适用性和行为映射索引；其摘要不替代实施规格原文。
- `DELTA`、`INHERITED`、`PREREQUISITE`、`AUTHOR-DERIVED` 等是链条处理属性，不是 RFP 原文中的规范强度。
- 本文是需求整理与来源追踪文档，不代表对应链已经完成实现或通过验收。
