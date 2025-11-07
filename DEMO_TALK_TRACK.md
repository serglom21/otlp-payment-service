# Demo Talk Track: Sentry OTLP Support
## Opening Script for Sales Engineers

---

## 🎬 THE HOOK (30 seconds)
*Start with the problem, not the feature*

---

### **Option A: For Teams Using OpenTelemetry**

> "Quick question before we start: **How many of you are already using OpenTelemetry?**"
> 
> *[Pause for response]*
> 
> "Great! So you've already made the investment in vendor-neutral instrumentation. That's smart. But here's the challenge I hear constantly: **you're stuck choosing between OpenTelemetry's vendor neutrality and Sentry's incredible error tracking UX.**
> 
> Most teams think it's an either/or decision. Today I'm going to show you how to have **both** - keep 100% of your OTel code while getting Sentry's best-in-class error and performance monitoring."

---

### **Option B: For Teams Using Proprietary SDKs (Datadog, New Relic, etc.)**

> "Quick question: **How many of you have proprietary vendor SDKs baked into your code right now?**"
> 
> *[Pause for response]*
> 
> "And here's the uncomfortable part - if you wanted to switch vendors tomorrow, how much code would you have to rewrite?"
> 
> *[Let that sink in]*
> 
> "That's vendor lock-in. And it's expensive. Today I'm going to show you how **OpenTelemetry + Sentry** eliminates that lock-in. You'll see a real application where I can swap observability backends by changing 5 lines of config - **no code rewrites.**"

---

### **Option C: For Teams with Mixed Instrumentation**

> "Let me paint a picture I see all the time: **Your frontend team uses Sentry because it's great for browser errors. Your backend team uses OpenTelemetry because they want vendor flexibility. And now you can't trace a request end-to-end.**
> 
> Sound familiar?"
> 
> *[Pause]*
> 
> "Today I'm going to show you how to solve that. This demo has **four services**: Sentry SDK, pure OpenTelemetry, and hybrid approaches - **all connected in one distributed trace.** No magic, just standards."

---

### **Option D: For Decision-Makers (Shorter Version)**

> "Two questions: 
> 
> **1) Are you happy with your current observability spend?**
> **2) Could you switch vendors tomorrow without rewriting code?**
> 
> If you answered 'no' to either, you're going to love this. Sentry now supports OpenTelemetry Protocol, which means you get vendor-neutral instrumentation **with** the best error tracking UX in the market. 
> 
> Let me show you what that looks like in production."

---

## 🎯 SET EXPECTATIONS (1 minute)

> "Here's what we're going to cover in the next 20 minutes:
> 
> **First**, I'll show you the **architecture** - a realistic e-commerce app with 4 microservices, each using a different instrumentation approach. This isn't a toy demo - it's the kind of hybrid environment you probably have today.
> 
> **Second**, we'll look at **code** - specifically how little code it takes to send OTel spans to Sentry. I'm talking 5-10 lines. If you're skeptical, good - you should be. That's why I'm showing you the actual code.
> 
> **Third**, the **live demo** - we'll make a real checkout request, and I'll show you the distributed trace in Sentry. You'll see spans from a pure OpenTelemetry service (zero Sentry SDK) connected to frontend React spans in one unified view.
> 
> **Finally**, we'll do a **direct test** - proving that you can call an OTel-instrumented service directly from a browser and maintain trace context. This matters for SPAs and microservices.
> 
> **And throughout**, I want you to interrupt with questions. Seriously. If something doesn't make sense or you're thinking 'this won't work with my stack,' just ask. Deal?"

---

## 🏗️ ARCHITECTURE WALKTHROUGH (2 minutes)
*Use a diagram or draw on whiteboard if possible*

> "Let me show you what we built. This is a **simple e-commerce checkout flow** - nothing fancy, but realistic:
> 
> **[Show architecture diagram or open repo README]**
> 
> We have **four services**:

### **1. Frontend (React + Sentry SDK)**
> "Standard React app using Sentry's JavaScript SDK - what most teams use today for browser error tracking. Configured in about 10 lines in `main.jsx`."

### **2. Gateway Service (Hybrid: Sentry SDK + OpenTelemetry)**
> "Python Flask service that uses **both** Sentry SDK and OpenTelemetry instrumenters. This is a great migration path - you get Sentry's automatic error grouping PLUS OTel's vendor-neutral tracing. Best of both worlds."

### **3. Products Service (Pure OpenTelemetry - NO SENTRY SDK!)**
> "**This is the key one.** Python FastAPI service with **zero Sentry SDK code**. It uses pure OpenTelemetry - `opentelemetry-sdk`, `opentelemetry-instrumentation-fastapi`, standard auto-instrumenters. The only Sentry-specific part is the OTLP export endpoint. That's it."

### **4. Payments Service (Native Sentry SDK)**
> "Traditional Sentry integration for comparison. Shows that all these approaches play nicely together."

---

> "Now here's what's interesting: **all four services report to different Sentry projects.**
> 
> - Frontend → `ecommerce-frontend`
> - Gateway → `gateway-service`  
> - Products → `ecommerce-backend` (OTLP only!)
> - Payments → `payment-service`
> 
> **Four separate projects, one unified distributed trace.** Cross-project tracing just works."

---

## 🔗 THE DISTRIBUTED TRACING CHALLENGE (1 minute)

> "Before we dive into code, let me explain the **technical challenge** we solved here, because it's probably your challenge too:
> 
> **The Problem:** Different instrumentation approaches use different header formats:
> 
> - Sentry SDK sends `sentry-trace` header (proprietary)
> - OpenTelemetry uses `traceparent` header (W3C standard)
> - You need both for hybrid environments
> 
> **The Solution:** Composite propagators - send both header types:
> 
> ```python
> # In Gateway (Sentry SDK)
> CompositePropagator([
>     SentryPropagator(),              # sentry-trace + baggage
>     TraceContextTextMapPropagator(), # traceparent (W3C)
> ])
> ```
> 
> **Result:** Pure OTel services extract `traceparent`, Sentry services extract `sentry-trace`, and the trace stays connected. It's not magic - it's just standards."

---

## 💻 CODE WALKTHROUGH (3 minutes)
*This is where you build credibility*

> "Alright, let's look at code. I know some of you are thinking 'this sounds too good to be true.' So let's see the actual implementation.
> 
> **[Open `services/products/telemetry.py` in editor]**
> 
> This is the Products service - remember, pure OpenTelemetry, zero Sentry SDK."

### **Point out key sections:**

#### **1. Standard OTel Setup (lines ~50-80)**
> "Standard OpenTelemetry boilerplate - `TracerProvider`, `Resource`, service name. Nothing Sentry-specific yet. If you've used OTel before, this should look familiar."

#### **2. The OTLP Exporter (lines ~120-140)**
> "**Here's the important part.** Look at this:
> 
> ```python
> otlp_endpoint = "https://o{org_id}.ingest.sentry.io/api/{project_id}/envelope/"
> public_key = "your-public-key-here"  # Extracted from DSN
> 
> otlp_exporter = OTLPSpanExporter(
>     endpoint=otlp_endpoint,
>     headers={"x-sentry-auth": f"sentry sentry_key={public_key}"}
> )
> ```
> 
> **That's it.** That's the Sentry-specific code. We're taking a standard OTel OTLP exporter and pointing it at Sentry's ingest endpoint with an auth header.
> 
> **Everything else** - the auto-instrumentation, the span creation, the context propagation - that's all standard OpenTelemetry."

#### **3. The Propagator (lines ~160-170)**
> "One more thing - propagation:
> 
> ```python
> propagator = CompositePropagator([
>     TraceContextTextMapPropagator(),  # W3C traceparent
>     W3CBaggagePropagator(),           # W3C baggage
> ])
> set_global_textmap(propagator)
> ```
> 
> This service **extracts** W3C headers from incoming requests. So when the Gateway sends `traceparent`, we extract the trace ID and parent span ID. That's how distributed tracing works."

---

### **Compare to Gateway (Hybrid Approach)**

> "**[Open `services/gateway/telemetry.py`]**
> 
> For contrast, here's the Gateway service - hybrid approach:
> 
> ```python
> sentry_sdk.init(
>     dsn=gateway_dsn,
>     instrumenter="otel",  # ← Use OTel under the hood!
>     traces_sample_rate=1.0,
> )
> 
> # Add Sentry span processor
> provider.add_span_processor(SentrySpanProcessor())
> 
> # Propagate BOTH header formats
> set_global_textmap(CompositePropagator([
>     SentryPropagator(),              # sentry-trace
>     TraceContextTextMapPropagator(), # traceparent
> ]))
> ```
> 
> **What this gives you:**
> - Sentry's automatic error grouping and context enrichment
> - OpenTelemetry's auto-instrumentation for Flask, Requests, etc.
> - Compatibility with both Sentry SDK and pure OTel services downstream
> 
> **My recommendation:** Use this hybrid approach for new services. You get the best of both worlds."

---

## 🎬 LIVE DEMO (5 minutes)
*This is the wow moment*

> "Okay, enough theory. Let's see this work in production.
> 
> **[Open browser to `http://localhost:5000`]**
> 
> Here's our e-commerce frontend. Simple React app - three products."

### **1. The Checkout Flow**

> "I'm going to:
> 1. Add a laptop to cart
> 2. Go to checkout
> 3. Complete the purchase
> 
> Behind the scenes, this creates a distributed trace across all four services:
> - Frontend (React) → Gateway (Flask) → Products (FastAPI) → Payments (Flask)
> 
> **[Do the checkout]**
> 
> Great. Order placed. Notice I got an order ID back: `ORD-1234` and a trace ID. Let's find that trace in Sentry."

---

### **2. The Sentry Trace View**

> "**[Open Sentry → Performance → Search for trace ID or use direct link]**
> 
> **Here's the payoff.** Look at this distributed trace:
> 
> **[Point to waterfall view]**
> 
> - Top span: Frontend `checkout.button.click` (React)
> - Next: `POST /api/checkout` (Gateway - Sentry SDK)
> - Nested: `GET /api/products` (Products - **Pure OTLP!**)
> - Nested: `POST /api/payments` (Payments - Sentry SDK)
> 
> See that Products span? **That came from a service with zero Sentry SDK code.** It's sending raw OTLP spans, and Sentry is ingesting them and connecting them to the broader trace."

---

### **3. Drill into OTLP Span**

> "Let me click into the Products span:
> 
> **[Click on Products span → Show details]**
> 
> Look at the attributes:
> - `http.method: GET`
> - `http.route: /api/products`
> - `http.status_code: 200`
> - `service.name: products-service`
> 
> These are **OpenTelemetry semantic conventions** - standard attributes that any OTel tool understands. Sentry is reading them and rendering them beautifully.
> 
> And if there was an error in this span, Sentry would automatically link it to an Issue. Let me show you..."

---

### **4. (Optional) Trigger an Error**

> "**[Trigger a planned error if you have one, e.g., try to checkout an out-of-stock item]**
> 
> Now look - Sentry created an Issue for this error, AND it's linked to the trace. I can see:
> - The full stack trace
> - The distributed trace that led to the error
> - User context that propagated through the entire flow
> 
> This is what I mean by 'best of both worlds' - OTel's instrumentation flexibility with Sentry's error tracking UX."

---

## 🧪 THE DIRECT TEST (3 minutes)
*Proving it works without Gateway*

> "Some of you might be thinking: 'Okay, but what about direct frontend-to-backend calls? SPAs don't always go through a gateway.'
> 
> Fair question. Let me prove it works.
> 
> **[Open browser DevTools → Network tab]**
> 
> See this purple button: 'Test Direct Frontend → Products'? This bypasses the Gateway entirely - React directly calls the Products service (pure OTel).
> 
> **[Click the button]**
> 
> Look at the Network tab:
> - Request to `http://localhost:5002/api/products`
> - Headers include `sentry-trace` and `traceparent`
> - Frontend is propagating trace context
> 
> **[Open terminal showing Products logs]**
> 
> And look at the Products logs:
> ```
> DEBUG: Incoming request to /api/products
> DEBUG: Headers received: traceparent=00-f889daab500d4913937966637ba0621f-...
> DEBUG: Extracted trace context: trace_id=f889daab500d4913937966637ba0621f
> ```
> 
> It extracted the trace ID! Let's find this in Sentry...
> 
> **[Search for trace ID in Sentry]**
> 
> And there it is - a trace starting from the frontend React span, directly connected to the Products OTLP span. No gateway needed.
> 
> **This proves:** Browser SDK → Pure OTel backend works. Your SPA can talk directly to microservices and maintain trace context."

---

## 💡 THE VALUE PROPOSITION (1 minute)
*Bring it home*

> "So let's recap what you just saw:
> 
> **✅ Vendor Neutrality**
> - Products service uses zero Sentry SDK code
> - Could switch backends by changing OTLP endpoint (5 lines)
> - No lock-in
> 
> **✅ Gradual Migration**
> - Mixed Sentry SDK and pure OTel in same trace
> - Migrate service-by-service at your pace
> - No 'rip and replace'
> 
> **✅ Best-in-Class UX**
> - Sentry's superior error grouping and triage
> - Distributed tracing that actually works
> - Developer-friendly interface
> 
> **✅ Standards-Based**
> - W3C Trace Context (traceparent)
> - OpenTelemetry Protocol (OTLP)
> - Future-proof instrumentation
> 
> **The bottom line:** You don't have to choose between vendor flexibility and great UX anymore. You can have both."

---

## ❓ TRANSITION TO Q&A (30 seconds)

> "That's the core demo. Before we go deeper, I want to pause for questions.
> 
> **Specific things I can show you:**
> - OTel Collector fan-out (dual-export to multiple backends)
> - Sampling strategies (head vs tail)
> - Error linking and session replay integration
> - Multi-project setup (org-level configuration)
> - Migration patterns (dual-run validation)
> 
> **What questions do you have? And what would be most useful to see given your specific setup?**"

---

## 🎯 DISCOVERY QUESTIONS TO ASK
*After initial demo, before diving deeper*

1. **"What observability tools are you using today?"**
   - *(Map competitors, identify pain points)*

2. **"Are any of your services already using OpenTelemetry?"**
   - *(Gauge OTel maturity, adjust messaging)*

3. **"What's your biggest frustration with your current setup?"**
   - *(Find the hook - cost? complexity? vendor lock-in?)*

4. **"Do you have a mix of instrumentation approaches across teams?"**
   - *(Qualify for hybrid scenario)*

5. **"What would it take for you to seriously consider switching?"**
   - *(Understand decision criteria, objections)*

6. **"Who else should be in this conversation?"**
   - *(Identify other stakeholders, expand opportunity)*

---

## 🎨 VISUAL AIDS CHECKLIST

**Before the demo, prepare:**

- [ ] Architecture diagram (4 services, header formats)
- [ ] Code snippets on separate slides (backup if live demo fails)
- [ ] Sentry trace screenshot (backup)
- [ ] Comparison table (Sentry SDK vs Pure OTel vs Hybrid)
- [ ] Pricing calculator (if discussing costs)
- [ ] Customer logos (social proof)

---

## 🚨 COMMON OBJECTIONS & PIVOTS

### "We're not ready to migrate yet"
**Pivot:** "That's perfect. This demo shows you can start small - one service - and validate before committing. Would a POC with your real services make sense?"

### "This seems complicated"
**Pivot:** "I hear you. That's why I showed code - it's actually just 5-10 lines. Want me to walk through exactly what you'd change in YOUR stack?"

### "What about logs and metrics?"
**Pivot:** "Great question. Sentry focuses on errors and performance traces. For logs/metrics, you'd use OTel Collector to fan out to Prometheus, Elasticsearch, etc. Best tool for each job."

### "How is this different from Datadog/New Relic?"
**Pivot:** "Honest answer: Sentry is developer-first, not infra-first. We're best at error tracking and resolution. If your priority is application reliability and MTTR, we win. If you need full infra monitoring, you might need multiple tools."

---

## 📏 SUCCESS METRICS

**After the demo, you should know:**

- [ ] Their current observability spend
- [ ] Number of services/transactions per month
- [ ] Decision timeline (immediate, 3 months, 6+ months)
- [ ] Decision-making process (who, budget, criteria)
- [ ] Agreed next steps (POC, technical deep-dive, pricing call)
- [ ] Champion identified (technical advocate)

---

## 📞 CLOSING & NEXT STEPS

> "This has been great. Here's what I'd love to do next:
> 
> **Option 1: Technical Deep-Dive** (for developers)
> - 1-hour session with your backend team
> - Walk through your specific stack (Python? Go? Java?)
> - Architecture review and migration plan
> 
> **Option 2: Proof of Concept** (for serious prospects)
> - Pick one service to instrument with OTLP
> - Run dual-export for 2 weeks (Sentry + current tool)
> - Compare data quality and UX
> 
> **Option 3: Executive Briefing** (for decision-makers)
> - 30-minute call with your VP Eng
> - Business case and ROI discussion
> - Customer reference intros
> 
> **What makes the most sense for you?**"

---

**[Send follow-up email with:]**
- Link to this demo repo (GitHub)
- Sentry OTLP docs
- Recording of this demo (if recorded)
- Relevant case study
- Calendar link for next call

---

## 🎤 PRESENTER TIPS

### Energy & Pacing
- **Fast for architecture** (they can read diagrams later)
- **Slow for code** (build credibility with details)
- **Engaging for live demo** (this is the wow moment)

### Body Language
- **Stand up** if presenting (more energy)
- **Point at screen** when highlighting (focus attention)
- **Pause after big reveals** (let them absorb)

### Handling Questions
- **"Great question!"** (even if it's challenging)
- **Repeat the question** (ensures everyone heard)
- **Answer concisely** (don't go down rabbit holes)
- **Defer if needed** ("Let me show you after the demo")

### Technical Credibility
- **Show real code** (not slides of code)
- **Admit limitations** (honesty builds trust)
- **Use correct terminology** (propagators, span processors, etc.)
- **Reference standards** (W3C, CNCF, OpenTelemetry)

### Sales Instincts
- **Listen more than talk** (discover their pain)
- **Customize examples** (use their company name/stack)
- **Check for engagement** ("Does this resonate with your experience?")
- **Always be closing** ("What would you need to see to move forward?")

---

## ⏱️ TIMING VARIANTS

### 15-Minute Version (Executive)
- Hook: 1 min
- Architecture: 2 min
- Live demo only: 5 min
- Value prop: 2 min
- Q&A: 5 min

### 30-Minute Version (Technical)
- Full talk track as written above

### 60-Minute Version (Deep-Dive)
- Add: Live coding session
- Add: OTel Collector setup
- Add: Error injection and triage
- Add: Custom instrumentation examples
- Add: Architecture Q&A workshop

---

**Now go nail that demo! 🚀**

