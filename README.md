<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/banner-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="./assets/banner-light.svg" />
    <img alt="Hi, I'm Fusen (宁福森)" src="./assets/banner-light.svg" width="100%" />
  </picture>
</p>

```yaml
# whoami.yml
name:     Ning Fusen (宁福森)
role:     Backend / AI Infra & Agent Engineer · 2027 Grad
now:
  - Contributing to Apache ShenYu (AI Proxy / MCP / Routing Diagnostics)
  - Building high-throughput distributed services & exploring Agent Engineering
focus:
  - API Gateway & Credential Failover / Zero-Drop Key Rotation
  - Distributed Scheduling (MySQL + Redis ZSet + Sharding)
  - Agent Engineering (Function Calling / MCP / Dynamic Context)
motto:    "Read the source, trace the bottleneck, ship clean PRs."
fun_fact: "Will happily spend 2 hours guarding a 401 failover just so retries stay idempotent."
```

---

### Open Source · [Apache ShenYu](https://github.com/apache/shenyu)

> Contributor · **[6 Merged PRs ↗](https://github.com/apache/shenyu/pulls?q=is%3Apr+author%3Afusenning119+is%3Amerged)** · Focusing on AI Proxy, MCP integration & traffic diagnostics.

| PR | Area | What I Built |
| :--- | :--- | :--- |
| **[#8517](https://github.com/apache/shenyu/pull/8517)** | `AI Proxy` | Upstream credential failover on `401/403` by endpoint, protocol & status code, switching safely to authorized backups only when requests are replay-safe. |
| **[#8736](https://github.com/apache/shenyu/pull/8736)** | `AI Proxy` · `MCP` | Extracted shared upstream-bound credential loading for AI Proxy & remote MCP; zero-drop key rotation where new traffic picks up new keys while in-flight requests finish cleanly. |
| **[#8746](https://github.com/apache/shenyu/pull/8746)** | `Divide` | Extended routing diagnostics across service discovery, healthy instance pools & circuit-breaker state to explain why registered instances receive no traffic. |

---

### Engineering Notes & Highlights

- **Sun-Timer (Distributed Timer Service)** — Built at Yonyou Fintech with Spring Boot / Spring Cloud / MySQL / Redis / Nacos. Cold-hot separation (`MySQL` persistence + `Redis ZSet` 2h hot window, minute-bucketed & sharded by `TimerId`), async callback execution decoupled from trigger scanning, and DB connection pool tuning (`800 → 2000 QPS`).
- **Currently Exploring** — Agent runtime patterns (Function Calling, MCP tool integration, dynamic context construction & history compression).

---

### Toolbox

<p>
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://skillicons.dev/icons?i=java,spring,mysql,redis,kafka,docker,linux,git,idea&theme=dark" />
    <source media="(prefers-color-scheme: light)" srcset="https://skillicons.dev/icons?i=java,spring,mysql,redis,kafka,docker,linux,git,idea&theme=light" />
    <img alt="Tech Stack" src="https://skillicons.dev/icons?i=java,spring,mysql,redis,kafka,docker,linux,git,idea&theme=light" height="40" />
  </picture>
</p>

---

### Reach Out

- Email: [jxyqsc@qq.com](mailto:jxyqsc@qq.com)
- GitHub PRs: [apache/shenyu · author:fusenning119](https://github.com/apache/shenyu/pulls?q=is%3Apr+author%3Afusenning119+is%3Amerged)

<p align="right">
  <sub><i>"Simplicity is prerequisite for reliability." — Edsger W. Dijkstra</i></sub>
</p>
