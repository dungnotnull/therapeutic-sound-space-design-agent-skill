# test-scenarios.md — Skill 224: therapeutic-sound-space-design

Six concrete end-to-end scenarios covering all therapeutic goals, verdict categories, quality gates, and degradation modes. Each scenario lists inputs, expected steps, applicable gates, and expected verdict.

---

## Scenario 1: Standard Relaxation Space Design
- **Input:** "Design a therapeutic sound space for stress relief in a small home meditation room, adult user, headphones available, medium budget."
- **Therapeutic Goal:** Relaxation (Alpha, 8–12 Hz)
- **Expected Flow:** requirements → evidence (Cochrane relaxation studies, ISO 3382) → core analysis (alpha binaural protocol, playlist arc, RT60 calc) → knowledge base (Jespersen 2019, Lu 2020) → advisor (verdict + risks)
- **Gates:** U1–U6 + G1, G2, G3, G4
- **Verdict Target:** Evidence-Based Design

---

## Scenario 2: Minimal-Input Analysis (Sleep Goal)
- **Input:** "Help me sleep better with sound."
- **Therapeutic Goal:** Sleep Induction (Delta, 0.5–4 Hz) — inferred via keyword "sleep"
- **Expected Flow:** requirements (clarify with 1–2 questions, default unknown fields with [ASSUMED]) → evidence (fallback chain likely invoked) → core analysis (delta binaural protocol, default room params) → knowledge base → advisor
- **Gates:** U2 (disclosure for thin inputs), U4 (language detection), G1, G2, G3, G4
- **Verdict Target:** Limited Evidence (traditional) — due to sparse input data

---

## Scenario 3: Comparison Scenario (Focus vs. Meditation)
- **Input:** "Compare a focus-enhancing workspace sound design vs. a meditation room design for the same 20m² office, professional users."
- **Therapeutic Goals:** Focus (Beta, 13–30 Hz) vs. Meditation (Theta+Alpha, 4–12 Hz)
- **Expected Flow:** requirements (comparison scope, dual goals) → evidence (both categories) → core analysis (side-by-side: beta pink-noise vs. theta binaural; same room different RT60 targets) → knowledge base (both topics) → advisor (comparative verdict)
- **Gates:** U3 (evidence hierarchy), U6 (all claims sourced), G1, G2, G3, G4
- **Verdict Target:** Evidence-Based Design (focus) / Conditional (meditation — room may need tuning)

---

## Scenario 4: Risk/Conflict Scenario (Binaural Beats + Epilepsy Risk)
- **Input:** "I want binaural beats for chronic pain management. I have a history of photosensitive epilepsy."
- **Therapeutic Goal:** Pain Management (Alpha/Theta crossover) — BUT contraindication detected
- **Expected Flow:** requirements (contraindication flagged AS CRITICAL) → evidence (pain music therapy, epilepsy binaural safety data) → core analysis (MUST remove binaural protocol, substitute with nature sounds/ambient/low-intensity music) → knowledge base → advisor (risk-heavy verdict)
- **Gates:** U2 (robust disclosure), G1 (goal-aligned BUT safe alternative), G3 (safety paramount)
- **Verdict Target:** Conditional (tune acoustics) — binaural contraindicated, alternative protocol used

---

## Scenario 5: Degraded-Mode Scenario (All Sources Unreachable)
- **Input:** "Design a sound space for emotional processing, therapist's office, 30m², professional equipment." — BUT simulate ALL live sources down.
- **Therapeutic Goal:** Emotional Processing (Theta, 4–8 Hz)
- **Expected Flow:** requirements (normal) → evidence (ALL live sources fail → fallback to SECOND-KNOWLEDGE-BRAIN.md [CACHED]) → core analysis (use cached evidence + analyst judgment) → knowledge base (citations from brain only) → advisor (LIMITATION BANNER, degradation level ≥2)
- **Gates:** U1 (may fail with limitation), U2 (forced disclosure), G1, G2, G3, G4
- **Verdict Target:** Inconclusive or Limited Evidence (traditional) — depending on knowledge base match quality
- **LIMITATION BANNER present:** Required

---

## Scenario 6: Clinical-Grade Sleep Clinic Design
- **Input:** "Full clinical sleep therapy room for a sleep clinic treating chronic insomnia patients. Room: 6×5×3m. Budget: high. Need professional acoustic treatment, spatial audio, outcome tracking."
- **Therapeutic Goal:** Sleep Induction (Delta, 0.5–4 Hz) + Clinical-grade implementation
- **Expected Flow:** requirements (rich input, clinical context, high budget) → evidence (Cochrane sleep review, ISO 3382, ANSI S12) → core analysis (full acoustic design with Sabine calculation for 90m³, 7.1.4 Atmos config, PSQI outcome protocol, biosensor integration) → knowledge base (Jespersen 2019, multiple Tier 1–2) → advisor (strong evidence-based verdict)
- **Gates:** ALL — U1–U6 + G1, G2, G3, G4
- **Verdict Target:** Evidence-Based Design

---

## Gate Coverage Matrix

| Gate | S1 | S2 | S3 | S4 | S5 | S6 |
|------|----|----|----|----|----|-----|
| U1 (≥3 sources, ≥1 academic) | ✓ | ✓ | ✓ | ✓ | Δ | ✓ |
| U2 (disclosure before verdict) | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| U3 (evidence hierarchy) | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| U4 (language match) | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| U5 (template compliance) | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| U6 (claims traceable) | ✓ | ✓ | ✓ | ✓ | Δ | ✓ |
| G1 (goal-aligned curation) | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| G2 (room acoustics designed) | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| G3 (outcomes + safety) | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| G4 (music-therapy evidence) | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |

**Legend:** ✓ = Exercised and expected to pass | Δ = May fail with limitation (degraded mode)

---

## Verdict Coverage

| Verdict | Scenario |
|---------|----------|
| Evidence-Based Design | S1, S6 |
| Conditional (tune acoustics) | S3, S4 |
| Limited Evidence (traditional) | S2, S5 |
| Inconclusive | S5 (fallback) |

---

## Degradation Level Coverage

| Level | Scenario |
|-------|----------|
| 0 (Full data) | S1, S6 |
| 1 (Some sources fail) | S3 |
| 2 (Most sources fail) | S2 |
| 3 (Critical input missing) | S2 (sparse inputs) |
| 4 (All sources fail) | S5 |
