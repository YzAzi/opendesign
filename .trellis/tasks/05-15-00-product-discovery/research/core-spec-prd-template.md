# OpenDesign Core Spec: prd.md 模板

---

## 格式规范

prd.md 使用 Markdown，原子需求作为结构化章节存在，每个需求有稳定 REQ ID。

```markdown
# <项目名称> 产品需求文档

状态：Draft | Confirmed | In-Progress | Done
更新时间：YYYY-MM-DD

## 1. 产品定位

<一句话定位 + 核心价值>

## 2. 目标用户

<主要用户 + 次要用户>

## 3. 核心问题

<用户痛点>

## 4. MVP 功能

<MVP 范围概述>

## 5. 功能需求

### REQ-001 <需求标题>

**优先级**: P0 | P1 | P2 | P3
**状态**: Draft | Confirmed | In-Progress | Done
**负责人**: <owner>
**模块**: <module>

<需求描述>

**验收标准**:
1. <可测试标准>
2. <可测试标准>

### REQ-002 <需求标题>

...

## 6. 非功能需求

<性能、安全、可维护性等>

## 7. 非目标范围

<明确不做什么>

## 8. 待确认问题

<未决问题列表>
```

---

## REQ ID 规则

- 格式：`REQ-NNN`（三位数字，不足补零）
- 一旦分配不重命名
- 在 index.yaml、context/current.json、change record 中统一引用
- prd.md 中的 `### REQ-NNN` 标题即为该需求的权威定义位置
