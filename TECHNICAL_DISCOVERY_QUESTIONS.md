# Deep Technical Discovery Questions
## For OTLP/Observability Customer Conversations

---

## 🎯 Purpose of These Questions

Good discovery questions serve three purposes:
1. **Qualify the technical fit** (can Sentry solve their problem?)
2. **Uncover hidden complexity** (what will make this migration hard?)
3. **Build credibility** (show you understand their world)

**Golden Rule:** Ask questions you don't know the answer to. Listen more than talk.

---

## 🏗️ ARCHITECTURE & INFRASTRUCTURE

### **1. "Walk me through your current architecture - how do services communicate?"**

**What you're listening for:**
- ✅ Microservices → Good fit (distributed tracing shines)
- ⚠️ Monolith → Still works, but less value from distributed tracing
- 🔍 Service mesh (Istio, Linkerd) → Ask about sidecar instrumentation
- 🔍 Event-driven (Kafka, SQS) → Ask about async trace propagation
- 🔍 gRPC vs REST → Different instrumentation approaches

**Follow-up questions:**
- "Are you using a service mesh? Which one?"
- "How do you handle async communication (queues, events)?"
- "Do you have any services that are hard to instrument (3rd party, legacy)?"

---

### **2. "What languages and frameworks power your core services?"**

**What you're listening for:**
- ✅ Python, JavaScript, Java, Go, .NET → All have mature OTel SDKs
- ⚠️ Ruby, PHP, Elixir → OTel support varies (check maturity)
- 🚩 COBOL, legacy languages → May need custom instrumentation
- 🔍 Mix of languages → Multi-language tracing complexity

**Follow-up questions:**
- "Are you using any frameworks we haven't covered (FastAPI, Django, Express, Spring Boot)?"
- "Do you have any services in languages that are hard to instrument?"
- "Are you planning to introduce new languages in the next 6-12 months?"

---

### **3. "How are you currently deploying services? Kubernetes, ECS, Lambda, VMs?"**

**What you're listening for:**
- ✅ Kubernetes → OTel Collector deployment patterns (daemonset, sidecar, gateway)
- ✅ ECS/Fargate → Task-level instrumentation, collector as sidecar
- ✅ Lambda → Cold start concerns, layers vs container images
- ⚠️ VMs/Bare metal → Need host-level collectors

**Follow-up questions:**
- "Are you using any auto-scaling? How does that impact instrumentation?"
- "Do you have multiple clusters/regions? How do you aggregate traces?"
- "What's your deployment frequency? (Daily, weekly, monthly?)"

---

### **4. "What's your data egress situation? Are you multi-cloud, hybrid, or on-prem?"**

**What you're listening for:**
- 🚩 High egress costs → Sentry SaaS may be expensive from on-prem
- 🔍 Multi-cloud → Need regional collectors to reduce cross-cloud traffic
- 🔍 Strict network policies → May need private link or VPC peering
- ⚠️ Air-gapped environments → Self-hosted Sentry may be required

**Follow-up questions:**
- "Do you have data residency requirements (GDPR, HIPAA, etc.)?"
- "Are there any network restrictions between services and external endpoints?"
- "What's your current observability data volume per day?"

---

## 📊 CURRENT OBSERVABILITY SETUP

### **5. "What observability tools are you using today, and what do you like/dislike about them?"**

**What you're listening for:**
- 🎯 **Pain points** → Your selling opportunity
  - "Too expensive at scale" → Emphasize Sentry pricing model
  - "Poor error grouping" → Show Sentry's fingerprinting
  - "Disconnected tools" → Pitch unified errors + performance
  - "Vendor lock-in" → Highlight OTel flexibility
- 🔍 Competitors (Datadog, New Relic, Dynatrace, Splunk, Elastic)
- 🔍 Open-source (Jaeger, Zipkin, Prometheus, Grafana)

**Follow-up questions:**
- "What's your approximate monthly spend on observability?"
- "Which tool do your developers actually use day-to-day?"
- "Are there any tools you're planning to phase out?"
- "What would make you switch? (Cost, features, UX?)"

---

### **6. "Are you already using OpenTelemetry, and if so, which SDKs and where?"**

**What you're listening for:**
- ✅ Already using OTel → Fast migration path, just change export endpoint
- ⚠️ Not using OTel → Need to discuss migration effort (SDK swap vs dual-run)
- 🔍 Partial OTel adoption → Good candidate for hybrid approach
- 🔍 OTel Collector deployed → Can fan-out to Sentry + existing tools

**Follow-up questions:**
- "What's your OTel SDK version? (Some older versions have breaking changes)"
- "Are you using auto-instrumentation or manual spans?"
- "Do you have any custom OTel processors or exporters?"
- "Is there a platform team managing OTel, or is it per-team?"

---

### **7. "How are you currently handling distributed tracing? What propagation format do you use?"**

**What you're listening for:**
- ✅ W3C Trace Context (`traceparent`) → Standard, works with Sentry
- ⚠️ B3 (Zipkin) → Supported but may need propagator config
- ⚠️ Jaeger format → Can be converted, but needs attention
- 🚩 Custom format → May be incompatible, need bridge

**Follow-up questions:**
- "Do you have any services that don't propagate trace context?"
- "How do you handle trace propagation across async boundaries (queues, jobs)?"
- "Are you sampling at the edge or per-service?"

---

### **8. "What's your current sampling strategy? Head-based, tail-based, or no sampling?"**

**What you're listening for:**
- 🔍 No sampling → High volume, likely expensive with competitors
- 🔍 Head-based → Simple, but may miss important traces
- 🔍 Tail-based → Sophisticated, using OTel Collector likely
- 🎯 Pain point: "We sample too aggressively and miss errors"

**Follow-up questions:**
- "What's your current trace volume per day?"
- "Do you sample errors differently than successful requests?"
- "Have you ever missed a critical issue because of sampling?"
- "Are different teams using different sampling rates?"

---

## 🔐 SECURITY & COMPLIANCE

### **9. "Do you have any data privacy or compliance requirements (GDPR, HIPAA, SOC 2)?"**

**What you're listening for:**
- 🚩 PII in traces → Need to discuss data scrubbing
- 🚩 HIPAA → Requires BAA with Sentry (enterprise)
- 🚩 Data residency → May need EU region
- 🔍 SOC 2 requirements → Sentry is SOC 2 compliant

**Follow-up questions:**
- "What types of data flow through your services? Any PII, PHI, PCI?"
- "Do you currently scrub data before sending to observability tools?"
- "Are there any services that can't send data to external vendors?"
- "Do you need on-prem or self-hosted Sentry?"

---

### **10. "How do you handle secrets and credentials? Are DSNs a concern?"**

**What you're listening for:**
- 🔍 HashiCorp Vault, AWS Secrets Manager → How will they inject DSNs?
- 🔍 Kubernetes secrets → Standard pattern, easy integration
- 🚩 Hardcoded secrets → Red flag, need to educate on best practices
- 🔍 Rotation policies → How often do they rotate credentials?

**Follow-up questions:**
- "How are you currently managing API keys for other tools?"
- "Do you have a centralized secrets management system?"
- "How often do you rotate credentials?"

---

## 🧪 DEVELOPMENT & DEPLOYMENT PRACTICES

### **11. "How do developers currently debug production issues? What's your mean time to resolution (MTTR)?"**

**What you're listening for:**
- 🎯 Pain point: "We spend hours correlating logs and traces"
- 🎯 Pain point: "We can't reproduce errors locally"
- 🎯 Pain point: "We don't know which service caused the issue"
- 🔍 Current MTTR → Can we improve it? (Baseline for ROI)

**Follow-up questions:**
- "Walk me through the last production incident - how did you debug it?"
- "Do developers have access to production observability tools?"
- "How often do you have 'mystery bugs' that are hard to track down?"

---

### **12. "What's your deployment pipeline? CI/CD tool, release frequency, environments?"**

**What you're listening for:**
- 🔍 GitHub Actions, GitLab CI, Jenkins → Sentry release tracking integration
- 🔍 High frequency (daily+) → Need automated release tracking
- 🔍 Canary/blue-green deployments → Sampling per-release useful
- 🔍 Multiple environments → How to separate dev/staging/prod data?

**Follow-up questions:**
- "Do you currently track releases in your observability tools?"
- "How do you know if a new deployment introduced errors?"
- "Do you use feature flags? Which tool?"

---

### **13. "How do you handle local development? Do developers run all services locally?"**

**What you're listening for:**
- 🔍 Docker Compose → Similar to this demo!
- 🔍 Minikube/Kind → Local Kubernetes development
- 🔍 Remote dev environments → Cloud-based dev
- 🎯 Pain point: "Local debugging is painful"

**Follow-up questions:**
- "Do developers instrument locally, or only in staging/prod?"
- "How do you test observability changes before deploying?"
- "Do you have a dev/sandbox Sentry project?"

---

## 🔄 MIGRATION & ADOPTION

### **14. "If you decided to adopt Sentry + OTLP, what would your migration plan look like?"**

**What you're listening for:**
- ✅ Phased approach → Realistic, less risky
- ⚠️ "All at once" → Need to discuss risks
- 🔍 Pilot service selection → Which service to start with?
- 🔍 Validation criteria → What success looks like

**Follow-up questions:**
- "Which service would you pilot with? (High traffic? Critical path? Newest?)"
- "How long would you want to dual-run before cutting over?"
- "Who needs to approve a tooling change like this?"

---

### **15. "Do you have a platform or DevEx team that manages shared infrastructure?"**

**What you're listening for:**
- ✅ Platform team → Centralized rollout, easier adoption
- ⚠️ Decentralized → Need to convince multiple teams
- 🔍 Instrumentation libraries/SDKs → Can we integrate with their internal tools?

**Follow-up questions:**
- "Does the platform team provide instrumentation templates?"
- "How do you ensure consistency across services?"
- "What's your internal developer experience (DevEx) like?"

---

### **16. "What's your testing strategy for observability? Do you test instrumentation in CI?"**

**What you're listening for:**
- 🚩 No testing → Instrumentation often breaks silently
- ✅ Smoke tests → Basic validation
- ✅ Contract tests → Validates trace structure
- 🔍 Load testing → How they'll validate performance impact

**Follow-up questions:**
- "Have you ever had instrumentation break and not notice?"
- "How do you validate that spans are being exported correctly?"
- "Do you load test with instrumentation enabled?"

---

## 📈 SCALE & PERFORMANCE

### **17. "What's your transaction volume? Requests per second at peak?"**

**What you're listening for:**
- 🔍 Low volume (<100 RPS) → Cost not a concern, full sampling
- 🔍 Medium volume (100-10K RPS) → Standard sampling needed
- 🔍 High volume (>10K RPS) → Need sophisticated sampling strategy
- 🎯 Pricing estimate → Can you ballpark their monthly cost?

**Follow-up questions:**
- "What's your transaction volume per day/month?"
- "Do you have traffic spikes (Black Friday, end-of-month)?"
- "What percentage of requests do you currently trace?"

---

### **18. "Have you experienced performance issues with instrumentation before?"**

**What you're listening for:**
- 🚩 "Yes, we had to disable tracing in prod" → Bad experience, need to address
- 🔍 "Latency increased by X ms" → Set expectations on overhead
- 🎯 Performance requirements → "We can't add more than 1ms p99 latency"

**Follow-up questions:**
- "What's your current instrumentation overhead?"
- "Do you have strict SLAs? What are your latency budgets?"
- "Have you used BatchSpanProcessor to reduce overhead?"

---

### **19. "How do you handle high-cardinality data (user IDs, trace IDs, etc.)?"**

**What you're listening for:**
- 🔍 Millions of unique users → Need to discuss cardinality limits
- 🚩 Storing full user IDs in spans → May hit cardinality limits
- 🔍 Sensitive to cardinality costs → Competitors charge per unique dimension

**Follow-up questions:**
- "Do you currently face cardinality issues with metrics?"
- "How do you handle PII in high-cardinality fields?"
- "Are you familiar with Sentry's dynamic sampling?"

---

## 🤝 TEAM & PROCESS

### **20. "Who owns observability in your organization? DevOps, SRE, platform team, or individual teams?"**

**What you're listening for:**
- ✅ Centralized → Easier to sell, one decision-maker
- ⚠️ Decentralized → Need to convince multiple teams
- 🔍 SRE team → May care more about infra than app errors
- 🔍 Individual teams → Need bottom-up adoption strategy

**Follow-up questions:**
- "How do you make decisions about tooling? (Top-down or bottom-up?)"
- "Who would need to approve a budget for this?"
- "Are different teams using different tools?"

---

### **21. "What's your on-call process? How are alerts configured?"**

**What you're listening for:**
- 🎯 Pain point: "Too many alerts / alert fatigue"
- 🎯 Pain point: "We don't get alerted on real issues"
- 🔍 PagerDuty, Opsgenie, Slack → Sentry integrations available

**Follow-up questions:**
- "How many alerts do you get per day?"
- "What percentage are false positives?"
- "Do you alert on errors, or just performance degradation?"

---

### **22. "How technical is your team? Comfortable writing code vs preferring UI/config?"**

**What you're listening for:**
- ✅ Technical → Will appreciate OTel flexibility
- ⚠️ Prefer UI → May find OTel intimidating, pitch Sentry SDK instead
- 🔍 Mix of skill levels → Hybrid approach (SDK for simple, OTel for advanced)

**Follow-up questions:**
- "Do your developers write custom instrumentation, or just use auto-instrumentation?"
- "How do you onboard new engineers to observability?"

---

## 🔬 ADVANCED / EDGE CASES

### **23. "Do you have any polyglot services (multiple languages in one service)?"**

**What you're listening for:**
- 🚩 Go service calling embedded Python → Complex instrumentation
- 🚩 Node.js with native C++ modules → May need manual spans
- 🔍 FFI, CGI, JNI → Trace context may break

**Follow-up questions:**
- "How do you propagate trace context across language boundaries?"
- "Have you instrumented the native/embedded components?"

---

### **24. "Any services using WebSockets, GraphQL, or gRPC streaming?"**

**What you're listening for:**
- 🔍 WebSockets → Long-lived connections, different span model
- 🔍 GraphQL → N+1 query problems, need resolver-level tracing
- 🔍 Streaming gRPC → Bi-directional streams, complex spans

**Follow-up questions:**
- "How do you currently trace WebSocket messages?"
- "Do you track GraphQL resolver performance?"
- "Are you using gRPC unary or streaming RPCs?"

---

### **25. "Do you use serverless functions? If so, which provider and how often do they get invoked?"**

**What you're listening for:**
- 🔍 AWS Lambda → Cold start overhead, Sentry layers available
- 🔍 High invocation rate → Cost sensitive, need careful sampling
- 🔍 Event-driven → Trace context propagation from SQS/SNS

**Follow-up questions:**
- "How do you currently instrument Lambda functions?"
- "Do you trace through async queues (SQS, EventBridge)?"
- "What's your cold start performance like?"

---

### **26. "Any legacy services that you can't easily instrument?"**

**What you're listening for:**
- 🚩 3rd party services → May need black box monitoring
- 🚩 Vendor APIs → Can't instrument, need to infer from client spans
- 🚩 Legacy code → May not support modern instrumentation

**Follow-up questions:**
- "How do you currently monitor these black box services?"
- "Can you add instrumentation at the network layer (service mesh)?"
- "Are there any services you'd skip instrumenting?"

---

### **27. "Do you have any services that process sensitive data that can't leave your network?"**

**What you're listening for:**
- 🚩 PCI, HIPAA, classified data → May need self-hosted Sentry
- 🚩 On-prem only → SaaS Sentry won't work
- 🔍 Scrubbing requirements → Sentry's data scrubbing features

**Follow-up questions:**
- "Have you evaluated self-hosted observability tools?"
- "What data scrubbing policies do you have in place?"
- "Can you send metadata (URLs, headers) without payload?"

---

### **28. "How do you handle multi-tenancy? Are trace IDs tenant-aware?"**

**What you're listening for:**
- 🔍 SaaS product → May need per-tenant sampling or isolation
- 🔍 Noisy tenants → Can they filter/isolate tenant data?
- 🔍 Tenant context → Should propagate in baggage

**Follow-up questions:**
- "Do you need to isolate observability data per tenant?"
- "How do you handle noisy tenants in monitoring?"
- "Is tenant ID propagated in trace context?"

---

## 🎯 CLOSING QUALIFICATION QUESTIONS

### **29. "On a scale of 1-10, how happy are you with your current observability setup?"**

**What you're listening for:**
- 1-5: High dissatisfaction → Great opportunity
- 6-7: Neutral → Need to find pain point
- 8-10: Very happy → Tough sell, but ask "What would make it a 10?"

---

### **30. "If we could solve [pain point they mentioned], what would that be worth to your team?"**

**What you're listening for:**
- Time savings → Can quantify ROI
- Cost savings → Direct financial value
- Avoiding incidents → Risk mitigation value

---

### **31. "What would need to be true for you to move forward with a proof of concept?"**

**What you're listening for:**
- Decision criteria → What they'll evaluate
- Timeline → How urgent is the need?
- Stakeholders → Who else is involved?
- Budget → Is there allocated budget?

---

## 🧠 HOW TO USE THESE QUESTIONS

### **During the Demo:**
- Sprinkle in 3-5 questions during the demo (don't interrogate!)
- Ask when relevant (e.g., "What languages do you use?" when showing Products service)
- Listen for pain points and take notes

### **After the Demo:**
- Reserve 10-15 minutes for deeper discovery
- Focus on questions related to their expressed interests
- Follow-up questions are more valuable than the scripted ones

### **Follow-Up Call:**
- Use a subset of these for a dedicated discovery call
- Bring a solutions engineer or architect for deep technical questions
- Come prepared with answers based on their stack

---

## 📝 DISCOVERY CALL TEMPLATE

**If you're doing a dedicated 30-minute technical discovery:**

**Phase 1: Current State (10 min)**
- Questions #1, #2, #5, #6, #7
- Goal: Understand their stack and pain points

**Phase 2: Requirements (10 min)**
- Questions #9, #11, #14, #17
- Goal: Understand constraints and success criteria

**Phase 3: Qualification (10 min)**
- Questions #20, #29, #30, #31
- Goal: Determine fit and next steps

---

## 🎯 RED FLAGS TO WATCH FOR

**Signs this may not be a good fit:**
- 🚩 "We don't instrument anything in production" → Not ready
- 🚩 "We have zero budget for tools" → No opportunity
- 🚩 "We're locked into a 3-year contract with [competitor]" → Timing issue
- 🚩 "We need full infrastructure monitoring" → Sentry isn't infra-focused
- 🚩 "We can't send any data to external vendors" → Self-hosted only (different sale)

**Don't waste time on deals that won't close. Qualify early and hard.**

---

## ✅ GREEN FLAGS TO LOOK FOR

**Signs this is a great fit:**
- ✅ "We're using OTel already" → Fast migration
- ✅ "Our current tool is too expensive" → Budget motivation
- ✅ "We can't figure out what's causing errors" → Sentry strength
- ✅ "We have mixed instrumentation" → Hybrid approach sells well
- ✅ "We're planning to migrate to microservices" → Future-proofing

**When you see green flags, dig deeper and accelerate the sales cycle.**

---

**Remember: The best sales engineers listen 70% of the time and talk 30%. Ask questions, take notes, and genuinely try to understand their problems before pitching solutions.** 🎯

