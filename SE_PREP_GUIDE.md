# Sales Engineering Prep Guide: Sentry OTLP Support Demo
*Questions to Anticipate & Key Talking Points by Persona*

---

## 🎯 Executive Summary (30-second pitch)

**The Value Prop:**
Sentry now supports OpenTelemetry Protocol (OTLP), letting you:
- Keep your existing OTel instrumentation investments
- Get vendor-neutral observability with Sentry's superior UX
- Avoid vendor lock-in while getting best-in-class error tracking
- Migrate gradually - mix Sentry SDK and OTel in the same trace

---

## 👨‍💻 DEVELOPERS

### Technical Implementation Questions

#### Q: "Do I need to rip out my existing OpenTelemetry instrumentation?"
**A:** NO! That's the beauty of OTLP support:
- Keep 100% of your existing OTel code
- Just change the OTLP exporter endpoint to Sentry
- No code rewrites, no SDK swaps
- **Demo shows:** Products service uses pure OTel, zero Sentry SDK

**Value:** Protects existing investment, reduces migration risk

---

#### Q: "What's the authentication mechanism for OTLP?"
**A:** Simple and secure:
```python
# Just use your Sentry DSN's public key
headers = {
    "x-sentry-auth": f"sentry sentry_key={public_key}"
}

OTLPSpanExporter(
    endpoint="https://o{org}.ingest.sentry.io/api/{project}/envelope/",
    headers=headers
)
```

**Demo shows:** Real working config in `services/products/telemetry.py`

---

#### Q: "Does distributed tracing work across Sentry SDK and pure OTel services?"
**A:** YES! W3C Trace Context (traceparent header) connects everything:
- Sentry SDK services: Use `SentryPropagator`
- Pure OTel services: Use `TraceContextTextMapPropagator`
- Works bi-directionally

**Demo shows:** 
- Frontend (Sentry SDK) → Products (Pure OTLP) ✅
- Gateway (Sentry+OTel) → Products (Pure OTLP) ✅
- Full checkout flow spans 4 services in ONE trace ✅

---

#### Q: "What about context propagation? Do I lose baggage/metadata?"
**A:** No, full W3C Baggage support:
- Dynamic sampling context propagates
- Custom baggage preserved
- Sentry metadata flows through OTel services

**Demo shows:** Check baggage header in Products logs - includes:
- sentry-environment
- sentry-release
- sentry-trace_id
- Custom sampling decisions

---

#### Q: "Can I use Sentry SDK AND OTel instrumentation in the same service?"
**A:** YES! Hybrid approach (recommended for best of both worlds):
```python
# Gateway service example
sentry_sdk.init(
    dsn=dsn,
    instrumenter="otel",  # Use OTel under the hood
    integrations=[...],   # Get Sentry's smart integrations
)

# Add OTel-specific processors
provider.add_span_processor(SentrySpanProcessor())
```

**Benefits:**
- Sentry's automatic error grouping
- OTel's vendor-neutral instrumentation
- Best of both worlds!

**Demo shows:** Gateway service uses this hybrid approach

---

#### Q: "What OTel SDKs/languages are supported?"
**A:** ANY language that supports OTLP HTTP export:
- Python ✅ (demo)
- JavaScript/TypeScript ✅
- Go ✅
- Java ✅
- .NET ✅
- Ruby ✅
- Rust ✅
- PHP ✅

**Key:** If it can send OTLP over HTTP, Sentry can ingest it.

---

#### Q: "What about auto-instrumentation libraries?"
**A:** Full support! All OTel auto-instrumentation works:
- `opentelemetry-instrumentation-flask`
- `opentelemetry-instrumentation-fastapi`
- `opentelemetry-instrumentation-requests`
- `opentelemetry-instrumentation-sqlalchemy`
- Database clients (Postgres, MySQL, etc.)
- AWS SDK, gRPC, Redis, etc.

**Demo shows:** Products service uses FastAPI + SQLite auto-instrumentation

---

#### Q: "Does this work with Kubernetes/service meshes?"
**A:** YES:
- **OpenTelemetry Collector:** Point collector to Sentry OTLP endpoint
- **Istio/Linkerd:** Works with their OTel integration
- **Dapr:** Native OTLP support works with Sentry
- **AWS X-Ray/CloudWatch:** Can bridge via OTel Collector

**Pattern:** OTel Collector → Sentry OTLP Endpoint

---

#### Q: "What about sampling? Can I use OTel sampling rules?"
**A:** Multiple options:
1. **Head-based sampling** (OTel SDK): Set before spans created
2. **Tail-based sampling** (OTel Collector): Intelligent decisions
3. **Sentry Dynamic Sampling**: Automatic optimization
4. **Hybrid**: OTel sampler + Sentry override

**Recommendation:** Start with Sentry's dynamic sampling (it's smart!)

---

#### Q: "Performance overhead - how does OTLP compare to native Sentry SDK?"
**A:** Minimal difference:
- OTLP uses protobuf (efficient binary format)
- BatchSpanProcessor amortizes cost
- HTTP/2 multiplexing available
- Async export (non-blocking)

**Typical overhead:** < 1ms per trace in production

---

#### Q: "What if Sentry is down? Do I lose traces?"
**A:** Multiple strategies:
1. **OTel Collector fan-out:** Send to Sentry + backup (S3, etc.)
2. **Local queue:** BatchSpanProcessor buffers spans
3. **Graceful degradation:** App continues, traces dropped

**Best practice:** Use OTel Collector for resiliency

---

## 👔 ENGINEERING MANAGERS

### Team & Process Questions

#### Q: "How long does migration take?"
**A:** Phased approach, minimal disruption:

**Phase 1 (Day 1):** One service
- Change OTLP endpoint: 5 lines of code
- Deploy and verify: 1 hour
- No downstream impact

**Phase 2 (Week 1):** Critical path services
- Repeat for key services: 1 day per service
- Run dual-export during validation

**Phase 3 (Month 1):** Full migration
- Remaining services
- Decommission old tooling

**Demo takeaway:** Show how little code changes (compare before/after)

---

#### Q: "Can we run dual-export during migration?"
**A:** YES! Common pattern:
```python
# Export to both Sentry AND existing tool
provider.add_span_processor(
    BatchSpanProcessor(OTLPSpanExporter(sentry_endpoint))
)
provider.add_span_processor(
    BatchSpanProcessor(OTLPSpanExporter(old_tool_endpoint))
)
```

**Benefits:**
- Zero-risk validation
- Compare data quality
- Gradual team migration

---

#### Q: "What's the learning curve for the team?"
**A:** Minimal - depends on current state:

**If using Sentry SDK already:**
- No change for existing services
- New services: Choose OTel or SDK (both work)

**If using OTel already:**
- Just change exporter config
- UI learning curve (Sentry's interface)

**If starting fresh:**
- OTel is vendor-neutral standard
- Sentry docs cover both paths

**Typical onboarding:** 1-2 hours

---

#### Q: "How do we handle multi-project setups?"
**A:** Sentry has first-class support:
- Each service → Separate Sentry project
- Cross-project distributed tracing ✅
- Unified search across projects
- Per-project alerting & ownership

**Demo shows:** 4 Sentry projects in one distributed trace:
- ecommerce-frontend
- gateway-service
- products-service
- payment-service

---

#### Q: "What about monorepo vs microservices?"
**A:** Works for both:

**Monorepo:**
- One trace spans multiple modules
- Logical service names via attributes
- One or multiple Sentry projects (your choice)

**Microservices:**
- Natural service boundaries
- One Sentry project per service
- Unified trace view

**Demo shows:** Microservices architecture (most complex case)

---

#### Q: "How do we debug production issues with this setup?"
**A:** Enhanced debugging:
1. **Distributed trace view:** See entire request flow
2. **Span details:** Attributes, events, errors
3. **Related errors:** Linked to traces automatically
4. **User context:** Flows through entire trace
5. **Release tracking:** Know which version

**Demo highlight:** Show trace view in Sentry UI (visual!)

---

#### Q: "What about alerting? Does it work with OTLP?"
**A:** Full alerting support:
- Performance thresholds (p95, p99)
- Error rate monitoring
- Custom metrics (via spans)
- Anomaly detection

**Setup:** Same as native Sentry SDK

---

#### Q: "Can we use this with our existing observability tools?"
**A:** YES - OTel Collector enables multi-destination:
```
Your App → OTel Collector → Sentry (errors, performance)
                         → Prometheus (metrics)
                         → Elasticsearch (logs)
                         → S3 (archive)
```

**Benefit:** Best tool for each job, unified instrumentation

---

#### Q: "What's the team's confidence level in OpenTelemetry?"
**A:** OTel is production-ready:
- CNCF Graduated Project (like Kubernetes)
- Used by: Uber, Microsoft, Splunk, Datadog
- Mature SDKs (stable APIs)
- 100+ integrations

**Sentry commitment:** Full OTLP support, not experimental

---

## 💼 DECISION-MAKERS / LEADERSHIP

### Business & Strategic Questions

#### Q: "Why should we care about OTLP support?"
**A:** Three strategic benefits:

1. **Avoid Vendor Lock-in**
   - OpenTelemetry is vendor-neutral standard
   - Switch tools without code changes
   - Future-proof instrumentation investment

2. **Reduce Total Cost of Ownership**
   - Sentry: Best-in-class errors + performance
   - OTel: Commodity instrumentation
   - No dual instrumentation needed

3. **Accelerate Migration**
   - Keep existing OTel code (sunk cost protection)
   - Gradual migration (reduce risk)
   - Faster time-to-value

**ROI:** Migrate 10x faster than rewriting instrumentation

---

#### Q: "What's the business case vs staying with our current tool?"
**A:** Compare on key metrics:

| Dimension | Current Tool | Sentry + OTLP |
|-----------|-------------|---------------|
| **Cost** | $$$$$ (high volume pricing) | $$ (error-first pricing) |
| **Developer Productivity** | Fragmented tools | Unified workflow |
| **Time to Resolution** | Multiple UIs | Single pane of glass |
| **Vendor Lock-in** | Proprietary SDK | Open standard |
| **Migration Risk** | High (rewrite) | Low (config change) |

**Typical savings:** 40-60% cost reduction with better UX

---

#### Q: "What's the pricing model for OTLP?"
**A:** Same as Sentry's standard pricing:
- Charged on **events** (errors, transactions)
- OTLP spans = transactions (for pricing)
- No data egress fees
- No per-host fees

**Benefit:** Predictable, usage-based pricing

**Ask:** "What's your current observability spend?" (Discovery)

---

#### Q: "Is this production-ready or experimental?"
**A:** Production-ready:
- GA (Generally Available)
- Supported by Sentry SLAs
- Used by enterprise customers
- Full documentation & support

**Not a beta feature** - core product capability

---

#### Q: "What happens if OpenTelemetry changes?"
**A:** Sentry tracks OTel releases:
- OTLP is stable spec (v1.0+)
- Backward compatibility guaranteed
- Automatic upgrades (server-side)

**Risk:** Very low - OTel is CNCF graduated standard

---

#### Q: "How does this compare to competitors (Datadog, New Relic, Dynatrace)?"
**A:** Honest comparison:

**Sentry strengths:**
- ✅ Best error tracking (superior grouping)
- ✅ Developer-first UX
- ✅ Cost-effective (error-first pricing)
- ✅ Full-stack visibility (frontend + backend)
- ✅ Open source roots (community trust)

**Competitor strengths:**
- Infrastructure monitoring (APM-first)
- Log management (mature)
- Enterprise support (large orgs)

**Sentry sweet spot:** Engineering teams that prioritize error resolution + performance

---

#### Q: "What's the long-term strategy? Is this a bridge or the future?"
**A:** Long-term commitment:
- OpenTelemetry is the future of observability
- Sentry will maintain both SDK and OTLP paths
- OTLP enables Sentry to integrate with broader ecosystem

**Vision:** Be the best destination for OTel data (errors + performance)

---

#### Q: "What about security & compliance?"
**A:** Enterprise-grade security:
- **Data residency:** US, EU regions available
- **Encryption:** TLS 1.3 in transit, AES-256 at rest
- **Compliance:** SOC 2 Type II, GDPR, HIPAA (BAA available)
- **Data scrubbing:** PII redaction built-in
- **Access control:** SSO, RBAC, audit logs

**OTLP-specific:** Same security as native SDK (HTTPS + auth token)

---

#### Q: "What's the support model?"
**A:** Tiered support:
- **Community:** Free (GitHub, Discord)
- **Business:** Email support, SLA
- **Enterprise:** Dedicated SE, Slack channel, TAM

**For OTLP:** Same support as core product (not second-class)

---

#### Q: "Can you show me a customer success story?"
**A:** (Prepare 2-3 case studies):

**Example talking points:**
- "Company X migrated 50 microservices in 2 weeks"
- "Company Y saved $200K/year switching from Tool Z"
- "Company Z improved MTTR by 40% with unified errors + traces"

**Ask:** "What similar companies should I reference?"

---

## 🔥 COMMON OBJECTIONS & RESPONSES

### "We're already invested in [Competitor]"
**Response:**
- "I understand the investment. That's exactly why OTLP matters!"
- "You can keep your OTel instrumentation and just change the export destination"
- "Run dual-export for validation - no risk"
- "Sunk cost fallacy vs future opportunity"

### "OpenTelemetry is too complex"
**Response:**
- "Fair concern. That's where Sentry adds value:"
- "We handle the complexity of OTel on the backend"
- "You get simple instrumentation (OTel) + powerful UX (Sentry)"
- "Demo shows: 5 lines of config for OTLP export"

### "We need more than errors and performance (logs, infra, etc.)"
**Response:**
- "Sentry focuses on what developers need most: errors + performance"
- "Use OTel Collector to fan out to other tools for logs/infra"
- "Best-of-breed approach: Sentry for errors, [Tool] for logs"
- "One instrumentation layer, multiple destinations"

### "This sounds like lock-in to Sentry"
**Response:**
- "Actually the opposite! OpenTelemetry is the key:"
- "Your code uses OTel (vendor-neutral)"
- "Export destination is config (5 lines)"
- "Switch anytime - that's the point of OTel"

### "Our team doesn't know OpenTelemetry"
**Response:**
- "Good news: You don't have to!"
- "Sentry SDK is still fully supported (nothing changes)"
- "OTLP is for teams already using OTel OR vendor flexibility"
- "You can mix both approaches (demo shows this)"

---

## 🎬 DEMO FLOW (Recommended)

### 1. Start with the "Why" (2 min)
- Show mixed instrumentation challenge
- Explain vendor lock-in problem
- Position OTLP as solution

### 2. Show the Code (5 min)
**Three service patterns:**
```
Frontend → Sentry SDK (traditional)
Gateway → Hybrid (Sentry + OTel)
Products → Pure OTLP (zero Sentry SDK!)
Payments → Native Sentry SDK
```

**Key code snippets:**
- Products OTLP config (5 lines)
- Gateway hybrid setup
- Frontend propagateTraceparent

### 3. Live Demo (10 min)
- Load frontend
- Do a checkout (creates full trace)
- **Show Sentry UI:**
  - Distributed trace view (wow factor!)
  - Span details from OTLP service
  - Error linking
  - Performance waterfall

### 4. Direct Test (5 min)
- Click purple test button
- Show browser DevTools (headers!)
- Verify Products logs (received traceparent)
- Show trace in Sentry (prove it worked)

### 5. Q&A (10 min)
- "What questions do you have?"
- Address specific use cases

---

## 📊 KEY METRICS TO TRACK

**During Call:**
- Engagement level (questions, objections)
- Use case fit (monolith vs microservices)
- Current tool satisfaction (0-10)
- Timeline (immediate, 3 months, 6 months+)

**After Call:**
- Next steps agreed?
- Decision criteria identified?
- Technical champion identified?
- Budget/authority confirmed?

---

## 🎯 QUALIFICATION QUESTIONS TO ASK

**Before diving into demo:**

1. "Are you currently using any observability/APM tools?"
   - *(Establish baseline, identify competitors)*

2. "Have you explored or adopted OpenTelemetry?"
   - *(Gauge OTel maturity - adjust technical depth)*

3. "What's your biggest pain point with your current setup?"
   - *(Find the hook - cost? complexity? vendor lock-in?)*

4. "How many services/applications would this cover?"
   - *(Scope the opportunity, estimate pricing)*

5. "What's your decision-making process for tools like this?"
   - *(Understand timeline, stakeholders, budget)*

6. "Are you looking to consolidate observability vendors?"
   - *(Opportunity for larger deal)*

---

## 💡 PRO TIPS

### Do:
✅ Lead with problems, not features
✅ Show code (builds credibility)
✅ Use their language (match technical level)
✅ Admit when Sentry isn't the best fit
✅ Offer trial/POC (remove risk)

### Don't:
❌ Bash competitors (looks desperate)
❌ Over-promise (OTel isn't magic)
❌ Assume they know OpenTelemetry
❌ Ignore their current investments
❌ Rush to pricing (discover needs first)

---

## 🔗 FOLLOW-UP RESOURCES

**Send after call:**
- Link to this demo repo
- Sentry OTLP docs: https://docs.sentry.io/product/performance/getting-started/
- OpenTelemetry getting started: https://opentelemetry.io/docs/
- Relevant case study/blog post
- Trial signup link

**Offer:**
- Custom demo with their use case
- Technical deep-dive with their team
- Architecture review (async)

---

## 📞 EMERGENCY CHEAT SHEET

**If you forget everything else, remember:**

1. **OTLP = Vendor neutrality** (no lock-in)
2. **Keep existing OTel code** (protect investment)
3. **5 lines of config** (easy migration)
4. **Distributed tracing works** (proven in demo)
5. **Production-ready** (not experimental)

**The one-liner:**
*"Sentry's OTLP support lets you use industry-standard OpenTelemetry instrumentation while getting the best error tracking and performance monitoring UX in the market - with zero vendor lock-in."*

---

**Good luck! 🚀**

