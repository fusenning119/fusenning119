<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/banner-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="./assets/banner-light.svg" />
    <img alt="Fusen Ning (@fusenning119)" src="./assets/banner-light.svg" width="100%" />
  </picture>
</p>

CS undergrad (Class of 2027), mostly writing **Java**, **API gateways**, and **distributed backend systems** — currently diving deeper into **AI Infra & Agent Engineering**.

- Contributing to [**Apache ShenYu**](https://github.com/apache/shenyu) on AI Proxy, MCP integration, and traffic diagnostics
- Interning at **Yonyou Fintech**, building distributed task scheduling (`Sun-Timer`)
- Interested in reactive gateways, high-concurrency backend systems, and practical LLM tooling

---

### Open Source · [Apache ShenYu](https://github.com/apache/shenyu)

> Contributor · **[6 Merged PRs ↗](https://github.com/apache/shenyu/pulls?q=is%3Apr+author%3Afusenning119+is%3Amerged)**

| PR | Area | Summary |
| :--- | :--- | :--- |
| **[#8517](https://github.com/apache/shenyu/pull/8517)** | `AI Proxy` | Upstream credential failover on `401/403` by endpoint, protocol & status code, switching to authorized backups only when requests are replay-safe. |
| **[#8736](https://github.com/apache/shenyu/pull/8736)** | `AI Proxy` · `MCP` | Extracted shared upstream-bound credential loading for AI Proxy & remote MCP, enabling zero-drop key rotation while in-flight requests finish cleanly. |
| **[#8746](https://github.com/apache/shenyu/pull/8746)** | `Divide` | Extended routing diagnostics across service discovery, healthy instance pools & circuit-breaker state to surface why registered instances receive no traffic. |

---

### Work & Focus

- **Sun-Timer (Distributed Timer Service)** — Spring Boot / Spring Cloud / MySQL / Redis / Nacos. Cold-hot separation (`MySQL` persistence + `Redis ZSet` 2h hot window, minute buckets sharded by `TimerId`), async callback execution decoupled from trigger scanning, and DB connection pool tuning (`800 → 2000 QPS`).
- **Agent Engineering** — Exploring Function Calling, MCP tool integration, session management, dynamic context construction, and history compression.

---

### Tech Stack

<p>
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://skillicons.dev/icons?i=java,spring,mysql,redis,kafka,docker,linux,git,idea&theme=dark" />
    <source media="(prefers-color-scheme: light)" srcset="https://skillicons.dev/icons?i=java,spring,mysql,redis,kafka,docker,linux,git,idea&theme=light" />
    <img alt="Tech Stack" src="https://skillicons.dev/icons?i=java,spring,mysql,redis,kafka,docker,linux,git,idea&theme=light" height="40" />
  </picture>
</p>

---

### Contact

- Email: [jxyqsc@qq.com](mailto:jxyqsc@qq.com)
- Apache ShenYu PRs: [author:fusenning119](https://github.com/apache/shenyu/pulls?q=is%3Apr+author%3Afusenning119+is%3Amerged)
