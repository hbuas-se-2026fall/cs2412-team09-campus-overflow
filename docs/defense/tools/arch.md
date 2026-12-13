```mermaid
%%{init: {"flowchart": {"useMaxWidth": false, "htmlLabels": true, "curve": "basis"}, "themeVariables": {"fontSize": "26px"}}}%%
flowchart TB
  B["浏览器 · React + TypeScript SPA"] -->|"REST /api/v1 · 写请求带 CSRF 令牌"| IF["interfaces 层 · 14 个控制器"]
  IF --> APP["application 层 · 用例编排与事务边界"]
  APP --> DOM["domain 层 · 聚合与业务规则（零框架依赖）"]
  APP --> API["api 层 · 上下文间事件与查询契约"]
  DOM --> INF["infrastructure 层 · JPA / Redis / JDBC 适配"]
  APP --> OB["平台层 · 事务性发件箱 outbox_event"]
  OB -->|"中继每 500 ms 轮询"| ASYNC["异步消费者 · 声誉记账 / 通知 / 索引"]
  INF --> DB[("MySQL 8 · 19 张表 · ngram 全文索引")]
  INF --> RD[("Redis · 会话与登录限流")]
  ASYNC --> DB
```
