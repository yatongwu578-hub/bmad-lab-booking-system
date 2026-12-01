---
name: 实验室设备预约管理系统
description: 面向学生、教师和管理员的高校实验室设备预约界面
status: approved
updated: 2026-11-30
baseline: 49f0b94b236a70073e20e5fe10f883ed6e11f62c
sources:
  - ../../../../docs/ui-optimization-handoff.md
  - ../../PRD.md
colors:
  primary: '#14365D'
  primary-hover: '#0D2848'
  on-primary: '#FFFFFF'
  brand-soft: '#EAF1FA'
  background: '#F4F6F9'
  surface: '#FFFFFF'
  surface-subtle: '#F8FAFC'
  ink: '#182638'
  muted: '#4B5D72'
  border: '#D5DFEA'
  control-border: '#718399'
  focus: '#1D5DA8'
  focus-on-dark: '#FFFFFF'
  success: '#176343'
  success-soft: '#E7F5ED'
  warning: '#79501A'
  warning-soft: '#FFF1D9'
  danger: '#9C2930'
  danger-hover: '#7C2026'
  danger-soft: '#FCECEE'
  neutral: '#4B5D72'
  neutral-soft: '#EEF2F6'
typography:
  title:
    fontFamily: 'system-ui, "Microsoft YaHei UI", "Microsoft YaHei", "PingFang SC", sans-serif'
    fontSize: 1.75rem
    fontWeight: 700
    lineHeight: 1.35
  heading:
    fontSize: 1.125rem
    fontWeight: 650
    lineHeight: 1.45
  body:
    fontFamily: 'system-ui, "Microsoft YaHei UI", "Microsoft YaHei", "PingFang SC", sans-serif'
    fontSize: 1rem
    lineHeight: 1.6
  label:
    fontSize: 0.875rem
    fontWeight: 600
    lineHeight: 1.5
rounded:
  sm: 6px
  md: 8px
  lg: 12px
  full: 9999px
spacing:
  '1': 4px
  '2': 8px
  '3': 12px
  '4': 16px
  '5': 24px
  '6': 32px
  margin-mobile: 16px
  margin-desktop: 32px
  touch-target: 44px
  wide: 1280px
  form: 720px
  login: 440px
components:
  app-header:
    backgroundColor: '{colors.primary}'
    textColor: '{colors.on-primary}'
  page-header:
    textColor: '{colors.ink}'
  panel:
    backgroundColor: '{colors.surface}'
    rounded: '{rounded.lg}'
  button-primary:
    backgroundColor: '{colors.primary}'
    textColor: '{colors.on-primary}'
    rounded: '{rounded.sm}'
  button-secondary:
    backgroundColor: '{colors.surface}'
    textColor: '{colors.primary}'
    rounded: '{rounded.sm}'
  button-danger:
    backgroundColor: '{colors.danger}'
    textColor: '{colors.on-primary}'
    rounded: '{rounded.sm}'
  field:
    borderColor: '{colors.control-border}'
    rounded: '{rounded.sm}'
  table:
    backgroundColor: '{colors.surface}'
    headerBackgroundColor: '{colors.surface-subtle}'
  status-badge:
    rounded: '{rounded.full}'
  feedback:
    rounded: '{rounded.md}'
---

# 实验室设备预约管理系统 · 视觉设计

**状态：负责人已批准实施。** 批准的是高校实验室平台的设计方向与范围，不是运行效果验收。[交互与页面清单](EXPERIENCE.md) · [实施验收方案](IMPLEMENTATION.md) · [批准记录 D-068](../../../../decision-log.md#d-068-2026-11-30-负责人批准全系统-ui-设计与隔离实施)

## Brand & Style

以校内工作台的秩序感为准。深蓝横栏是共同身份，白底工作区优先显示当前对象和下一步。品牌只有正式系统名，不膨胀成虚构学校、校徽、设备照片或统计面板。登录页用窄栏品牌文字、细分隔线与输入区构成，不用宣传横幅。所有页面遵循“识别对象 → 理解状态 → 找到下一步”。

## Colors

背景、面板和表头由浅灰到白拉开层次。深蓝用于导航、主操作和文字链接，红色强调拒绝和取消的最终提交，不给所有管理按钮上色。状态标签使用明文和以下成对色值。两类状态分别带字段标题，不能靠同色推断业务含义。

| 对象 | 状态 | 前景／底色 |
| --- | --- | --- |
| 设备 | 可用 | success / success-soft |
| 设备 | 维修 | warning / warning-soft |
| 设备 | 停用 | danger / danger-soft |
| 预约 | 待审核 | warning / warning-soft |
| 预约 | 已批准 | success / success-soft |
| 预约 | 已拒绝 | danger / danger-soft |
| 预约 | 已取消、已失效 | neutral / neutral-soft，保留各自文字 |
| 反馈 | 提交结果待核查 | warning / warning-soft，不套成功样式 |

验收以实际渲染色值为准，正文、状态标签、按钮和错误文案至少 4.5:1，必要控件边界和焦点至少 3:1。浅底使用 {colors.focus}，深蓝导航使用 {colors.focus-on-dark}，用带偏移的实线确保可见。候选色值静态计算中，状态标签最低 6.01:1，表单边界对白底 3.88:1，焦点对白底 6.60:1、对白字深蓝导航所用的深蓝底 12.24:1。浅分隔线只用于非必要的视觉分组。

## Typography

系统字库，不下载字体。正文 16px、标签与表格辅助信息 14px。大标题不超过 28px，移动端 24px；行距给中文和错误提示留足空间。编号与时间用等宽数字特性，不把编号强行本地化。日期或短状态尽量完整，长设备名、说明、原因和用户名可换行，不用省略号藏内容。说明保留输入换行，长串仍可断行。

## Layout & Spacing

宽屏工作区最大 {spacing.wide}，桌面页边距 {spacing.margin-desktop}，表单收于 {spacing.form}，登录约 {spacing.login}。页头本身不装进巨型卡片，顺序为回链、页面标题及必要说明、主区与局部动作。设备及预约详情在宽屏可为摘要与动作双区，窄屏按阅读顺序叠放。表单、反馈和时间区间不横向滚动；高密表格由具名容器独立横向滚动。窄屏页边为 {spacing.margin-mobile}。

布局草图（信息位置示意，不是实跑页面）：

```text
登录               目录或预约列表                       操作确认或结果
系统名             系统名 · 业务菜单 · 我的身份          系统名 · 业务菜单 · 我的身份
登录               返回链接 / 标题        主操作          回链 / 操作名
账号               说明 · 搜索或已有筛选                 对象 · 时段 · 当前状态
密码               表格 / 空态 / 错误                    影响说明或明确反馈
错误（如有）       少量行内操作                         需要时填写原因
登录按钮                                               放弃 / 确认，或合法核查回链
```

## Elevation & Depth

优先使用间距、表头底色和细边框。登录面板可有低强度阴影，正文面板默认平面。无渐变背景、玻璃拟态或大面积装饰。

## Shapes

输入框和按钮使用 {rounded.sm}，反馈 {rounded.md}，区块 {rounded.lg}。只有状态标签用胶囊圆角。不要把多个相邻字段分别做成卡片。

## Components

| 组件 | 视觉规范 |
| --- | --- |
| app-header / page-header | 深蓝全宽区域，活跃 nav 使用底线或外框及文字，身份靠右或下一行。页头一个主标题，对象标识完整可见。 |
| panel | 白底有细边框，内距 16–24px。身份用定义列表；确认摘要和错误区不过度嵌套。 |
| button-primary / button-secondary / button-danger | 同高、同字号。白字深蓝为主、白底描边为次、白字深红为危险动作。次操作可用有下划线的回链。常用操作目标至少 {spacing.touch-target}。 |
| field | 关联标签置上，帮助与错误分行；边框、焦点和错误文字一起区分，保留原生日期时间控件、选择状态和密码自动填充。 |
| table | HTML 原生表格，必要列保持表头/行关联。短状态可独立标签，长原因换行，行操作空白不伪造占位按钮。 |
| status-badge | 紧凑但不挤压文字；使用正式状态名称。占用区间另外显示“未开始 / 进行中 / 已结束”的区间语义。 |
| feedback | 正文宽度内、高可读。标题、原因、下一步分开。空态使用中性色，不用失败图标；回滚和待核查清楚区分。 |

## Do's and Don'ts

- 保留熟悉的中文词汇、手动提交和明确回链。当前处理、状态历史、只读摘要不要做成同一层。
- 桌面、窄屏、键盘和高对比设置共用结构。不得靠悬停才发现主要动作。
- 不引入远程资源、真实账号数据、虚构素材、统计或未经需求批准的导航。
- 线框仅示意结构。发生冲突时以本文件的视觉约束及 EXPERIENCE.md 的交互约束为准。
