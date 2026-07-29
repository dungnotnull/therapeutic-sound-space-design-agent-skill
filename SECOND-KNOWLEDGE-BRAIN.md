# SECOND-KNOWLEDGE-BRAIN.md — Skill 224: therapeutic-sound-space-design

> **Living Knowledge Base** — updated by `tools/knowledge_updater.py` on a weekly
> schedule. All entries date-stamped; new entries appended at the bottom.
> Evidence hierarchy: Tier 1 (Systematic Review > Meta-Analysis > Official Standard) >
> Tier 2 (RCT > Peer-Reviewed Primary) > Tier 3 (Guideline > Industry Report) >
> Tier 4 (News > Blog > Vendor).

---

## 1. Core Concepts & Frameworks

### 1.1 Therapeutic Goals & Corresponding Protocols

| Goal | EEG Band | Tempo (BPM) | Primary Frequencies | Protocol Duration | Expected Outcomes |
|------|----------|-------------|---------------------|-------------------|-------------------|
| **Relaxation** | Alpha (8–12 Hz) | 60–80 | 432 Hz, 528 Hz, Alpha binaural (10 Hz) | 15–45 min | ↓cortisol, ↑HRV RMSSD, ↓STAI |
| **Focus/Concentration** | Beta (13–30 Hz) | 80–120 | 40 Hz gamma binaural, pink noise, 285 Hz | 25–50 min | ↑task accuracy, ↓reaction time |
| **Sleep Induction** | Delta (0.5–4 Hz) | 40–60 | Delta binaural (2 Hz), 174 Hz, pink noise | 30–60 min | ↓sleep latency, ↑PSQI, ↑sleep efficiency |
| **Pain Management** | Alpha/Theta | 50–70 | 396 Hz, low-intensity ambient, isochronic theta | 20–40 min | ↓VAS pain, ↓analgesic use |
| **Emotional Processing** | Theta (4–8 Hz) | 50–70 | Theta binaural (6 Hz), 417 Hz, 639 Hz | 20–45 min | ↓PSS, ↑emotional regulation |
| **Meditation/Mindfulness** | Theta + Alpha | 40–60 | 432 Hz, 963 Hz, theta binaural (7 Hz) | 30–90 min | ↑alpha power, ↑mindfulness scores |

### 1.2 Room Acoustics — Foundational Principles

**Reverberation Time (Sabine Formula):**

```
RT60 = 0.161 × V / (S × α_avg)

Where:
  V  = room volume in m³
  S  = total surface area in m²
  α_avg = average absorption coefficient (0.0 = fully reflective, 1.0 = fully absorptive)
```

**Therapeutic RT60 Targets:**

| Room Volume | Target RT60 (mid-freq) | Required α_avg | Example Treatment |
|-------------|----------------------|----------------|-------------------|
| 15–30 m³ (small) | 0.25–0.40 s | 0.30–0.40 | 50mm acoustic foam on 40% of surfaces |
| 30–60 m³ (medium) | 0.20–0.35 s | 0.35–0.50 | Mixed absorption + diffusion on 50% of surfaces |
| 60–100 m³ (large) | 0.20–0.30 s | 0.40–0.60 | Full acoustic design with bass management |

**Background Noise Criteria:**

| Space Type | NC Rating | dBA Equivalent | Mitigation Strategy |
|------------|-----------|---------------|---------------------|
| Clinical therapy room | NC-15 to NC-20 | 25–30 dBA | Staggered-stud walls, acoustic doors, isolated HVAC |
| Home therapy space | NC-20 to NC-25 | 30–35 dBA | Weather stripping, heavy curtains, quiet-hour scheduling |
| Open / multi-use | NC-25 to NC-30 | 35–40 dBA | Sound masking, scheduling, acoustic screens |

**Absorption Coefficients (α) at Key Frequencies:**

| Material | 125 Hz | 250 Hz | 500 Hz | 1000 Hz | 2000 Hz | 4000 Hz |
|----------|--------|--------|--------|---------|---------|---------|
| Acoustic foam (50mm) | 0.15 | 0.35 | 0.70 | 0.85 | 0.90 | 0.90 |
| Mineral wool (100mm) | 0.45 | 0.70 | 0.95 | 0.95 | 0.90 | 0.85 |
| Heavy curtain (gathered) | 0.15 | 0.35 | 0.55 | 0.70 | 0.70 | 0.65 |
| Carpet on concrete | 0.05 | 0.15 | 0.35 | 0.40 | 0.50 | 0.60 |
| Drywall (13mm) | 0.10 | 0.08 | 0.05 | 0.03 | 0.03 | 0.03 |
| Wood paneling (air gap) | 0.30 | 0.25 | 0.15 | 0.10 | 0.08 | 0.08 |
| Glass window (6mm) | 0.10 | 0.06 | 0.04 | 0.03 | 0.02 | 0.02 |
| Concrete (unpainted) | 0.01 | 0.01 | 0.02 | 0.02 | 0.02 | 0.05 |

### 1.3 Spatial Audio Configurations

| Configuration | Channels | Speaker Layout | Best For | Minimum Budget |
|--------------|----------|----------------|----------|---------------|
| **Binaural (headphones)** | 2 (HRTF) | Head-related transfer function rendering | Mobile, personal, privacy-needed | $50–300 |
| **Stereo (2.0)** | L, R | 60° equilateral triangle from listener | Basic relaxation, budget setups | $200–800 |
| **2.1** | L, R, Sub | Stereo + dedicated subwoofer (bass body sensation) | Enhanced ambient/body resonance | $400–1500 |
| **5.1 Surround** | L, C, R, Ls, Rs, Sub | ITU-R BS.775 layout (±30°, 0°, ±110°) | Immersive, multi-user | $800–3000 |
| **7.1.4 Dolby Atmos** | 7 bed + 4 height | 7 ear-level + 4 overhead channels | Clinical-grade immersion | $3000–10000+ |
| **Ambisonics (1st Order)** | 4 channels (WXYZ) | Decoded to any speaker layout | Flexible, research | $1500–5000 |
| **Ambisonics (2nd Order)** | 9 channels | Higher spatial resolution | Advanced research | $3000–8000+ |

### 1.4 Outcome Measurement Instruments

| Domain | Instrument | Abbreviation | Measurement Type | Normal Range | Clinical Significance |
|--------|-----------|-------------|-----------------|--------------|----------------------|
| Heart Rate Variability | RMSSD | RMSSD | Physiological (ms) | 20–70 ms (adults) | ↑10–30% clinically meaningful |
| Heart Rate Variability | SDNN | SDNN | Physiological (ms) | 30–100 ms (adults) | ↑15–40% clinically meaningful |
| Stress Perception | Perceived Stress Scale | PSS-10 | Self-report | 0–40 (lower = less stress) | ↓5 points clinically meaningful |
| Sleep Quality | Pittsburgh Sleep Quality Index | PSQI | Self-report | 0–21 (lower = better) | ↓3 points clinically meaningful |
| Anxiety State | State-Trait Anxiety Inventory | STAI-Y1 | Self-report | 20–80 (lower = less anxiety) | ↓10 points clinically meaningful |
| Pain Intensity | Visual Analog Scale | VAS | Self-report | 0–10 (0 = no pain) | ↓2 points clinically meaningful |
| Relaxation | Relaxation Rating Scale | RRS | Self-report | 1–10 (higher = more relaxed) | ↑3 points clinically meaningful |
| Cortisol | Salivary Cortisol | — | Biochemical (μg/dL) | 0.1–0.5 μg/dL (PM) | ↓20–30% clinically meaningful |

### 1.5 Evidence Hierarchy

- **Tier 1**: Systematic review / meta-analysis / official standard (ISO 3382, ANSI S12, WHO, Cochrane)
- **Tier 2**: Peer-reviewed RCT / primary study with control group
- **Tier 3**: Professional association guideline / industry report / case series
- **Tier 4**: News / blog / vendor material / anecdotal report

---

## 2. Key Research Papers & Standards

| # | Title | Authors | Year | Venue | DOI/URL | Tier | Key Finding |
|---|-------|---------|------|-------|---------|------|-------------|
| 1 | Music for insomnia in adults | Jespersen KV, Koenig J, Jennum P, Vuust P | 2019 | Cochrane Database of Systematic Reviews | 10.1002/14651858.CD010014.pub3 | 1 | Music listening improves sleep quality; moderate-quality evidence |
| 2 | Efficacy of binaural auditory beats in cognition, anxiety, and pain perception: a meta-analysis | Garcia-Argibay M, Santed MA, Reales JM | 2019 | Psychological Research | 10.1007/s00426-018-1066-8 | 1 | Binaural beats show moderate effect on anxiety (g=0.42) and pain (g=0.30) |
| 3 | The effect of music on HRV: a systematic review and meta-analysis | Lu Q, Zhang Y, Wen X, et al. | 2020 | Frontiers in Neuroscience | 10.3389/fnins.2020.00795 | 1 | Music interventions significantly increase HRV (SMD=0.40) |
| 4 | Auditory beat stimulation and its effects on cognition and mood states | Chaieb L, Wilpert EC, Reber TP, Fell J | 2015 | Frontiers in Psychiatry | 10.3389/fpsyt.2015.00070 | 2 | Mixed evidence; individual differences play significant role |
| 5 | The neural basis of music-evoked emotions | Koelsch S | 2014 | Nature Reviews Neuroscience | 10.1038/nrn3666 | 2 | Music engages limbic/paralimbic brain structures; dopamine release |
| 6 | ISO 3382-1:2009 — Measurement of room acoustic parameters | ISO | 2009 | ISO | https://www.iso.org/standard/40979.html | 1 | Standard for measuring RT60, EDT, C80, D50 in performance spaces |
| 7 | Sound therapy for tinnitus: a Cochrane review | Hobson J, Chisholm E, El Refaie A | 2012 | Cochrane Database of Systematic Reviews | 10.1002/14651858.CD006371.pub3 | 1 | No strong evidence for sound therapy in tinnitus; weak evidence for masking |
| 8 | Dance movement therapy and music therapy for depression | Maratos A, Gold C, Wang X, Crawford M | 2008 | Cochrane Database of Systematic Reviews | 10.1002/14651858.CD004517.pub2 | 1 | Music therapy reduces depressive symptoms; more trials needed |
| 9 | Does music therapy improve anxiety and depression in Alzheimer's patients? | Gómez-Romero M, et al. | 2017 | Journal of Alzheimer's Disease | 10.3233/JAD-160946 | 2 | Significant reduction in anxiety (SMD=-0.64) |
| 10 | Spatial audio and presence: a review | Rumsey F | 2016 | JAES | https://www.aes.org/e-lib/browse.cfm?elib=18456 | 3 | Spatial audio increases sense of presence and immersion |

---

## 3. State-of-the-Art Methods & Tools

### 3.1 Current Frontiers

- **Real-time biofeedback-driven adaptive music**: Music parameters (tempo, key, complexity) adjust in real-time to HRV, EEG, or respiration data (see: HeartMath emWave, Muse headband integration)
- **Personalized frequency protocols**: Machine learning models trained on individual EEG responses to predict optimal binaural beat frequencies
- **Immersive spatial audio therapy**: 3D audio environments rendered via Ambisonics or Dolby Atmos for enhanced presence and therapeutic engagement
- **AI-curated therapeutic playlists**: Transformer models trained on therapeutic music features (tempo, mode, spectral centroid, MFCCs) to generate or recommend goal-aligned music
- **Vibroacoustic therapy**: Low-frequency (<100 Hz) sinusoidal vibrations delivered through specialized chairs/beds for somatic resonance
- **Cross-modal integration**: Combined audio-visual-olfactory therapeutic environments
- **Longitudinal passive sensing**: Continuous HRV/sleep monitoring via wearables (Oura, Apple Watch, Whoop) correlated with music intervention data

### 3.2 Software Tools for Therapeutic Sound Design

| Tool | Type | Key Capabilities | Cost |
|------|------|-----------------|------|
| Ableton Live | DAW | Max for Live binaural generator, real-time processing, MIDI control | $99–749 |
| Max/MSP | Visual programming | Custom binaural generators, real-time HRV input processing, spatial audio | $9.99/mo |
| Pure Data (Pd) | Open-source visual programming | Free binaural/ambisonic patches, Arduino sensor input | Free |
| SuperCollider | Audio programming language | Algorithmic composition, real-time synthesis, OSC control | Free |
| Reaper | DAW | JSFX scripting, ambisonic toolkit, low latency | $60 |
| DearVR / SPAT Revolution | Spatial audio | Real-time 3D panning, Ambisonics encoding/decoding, HRTF rendering | $99–999 |
| Sonic Visualiser | Audio analysis | Spectral analysis, tempo extraction, annotation | Free |
| Muse Direct | EEG integration | Real-time brainwave monitoring, SDK for music apps | Hardware $250 |

### 3.3 Recommended Hardware

| Category | Budget Option | Mid-Range | Professional |
|----------|--------------|-----------|-------------|
| Measurement mic | Behringer ECM8000 ($30) | miniDSP UMIK-1 ($100) | Earthworks M23 ($500) |
| Audio interface | Behringer UMC22 ($50) | Focusrite Scarlett 2i2 ($170) | RME Babyface ($750) |
| Studio monitors | Presonus Eris E3.5 ($100) | Kali LP-6 ($350/pair) | Genelec 8030C ($1400/pair) |
| Headphones | Sony MDR-7506 ($90) | Sennheiser HD 650 ($400) | Audeze LCD-X ($1200) |
| Subwoofer | Monoprice 8" ($80) | JBL LSR310S ($400) | Genelec 7050C ($1100) |
| EEG headset | Muse S ($250) | Emotiv EPOC X ($850) | Brain Products actiCHamp ($10k+) |
| HRV sensor | phone camera app (free) | HeartMath Inner Balance ($160) | Polar H10 chest strap ($90) |

---

## 4. Authoritative Data Sources

### 4.1 Domain Authoritative Organizations
- **AMTA** (American Music Therapy Association) — Clinical guidelines, board certification standards — https://www.musictherapy.org
- **WFMT** (World Federation of Music Therapy) — Global research and practice standards — https://www.wfmt.info
- **AES** (Audio Engineering Society) — Spatial audio, psychoacoustics, room acoustics standards — https://www.aes.org
- **ASA** (Acoustical Society of America) — Fundamental acoustics, standards development — https://acousticalsociety.org
- **CEDIA** — Residential and commercial audio/video design standards — https://www.cedia.org

### 4.2 Academic Journals
- **Journal of Music Therapy** — Oxford Academic — Leading journal for clinical music therapy research
- **Nordic Journal of Music Therapy** — Taylor & Francis — European perspective on music therapy
- **Music & Science** — SAGE — Interdisciplinary music research
- **Frontiers in Psychology** — Health Psychology, Emotion Science, Auditory Cognitive Neuroscience sections
- **Frontiers in Neuroscience** — Auditory Cognitive Neuroscience, Brain Imaging Methods
- **Applied Acoustics** — Elsevier — Room acoustics, sound absorption, noise control
- **Building Acoustics** — SAGE — Architectural acoustics, sound isolation
- **Journal of the Acoustical Society of America (JASA)** — AIP Publishing — Fundamental acoustics research
- **Cochrane Database of Systematic Reviews** — Gold standard for clinical evidence synthesis
- **PLOS ONE** — Open-access primary research

### 4.3 Standards & Guidelines
- **ISO 3382** — Measurement of room acoustic parameters
- **ISO 8253** — Audiometric test methods
- **ANSI S12** — Noise measurement standards
- **WHO Environmental Noise Guidelines** — Health-based noise exposure limits
- **IEC 60268** — Sound system equipment standards

---

## 5. Analytical Frameworks

### 5.1 Therapeutic Sound-Space Design Decision Framework

```
USER GOAL
    │
    ├──→ RELAXATION ──────→ Alpha binaural (10 Hz) + 432 Hz ambient + nature sounds
    │                        RT60: 0.2–0.4s | SPL: <60 dBA | Duration: 20–30 min
    │                        Measure: HRV RMSSD, PSS, STAI
    │
    ├──→ FOCUS ────────────→ Beta/gamma binaural (20 Hz / 40 Hz) + pink noise + 285 Hz
    │                        RT60: 0.3–0.5s | SPL: 45–55 dBA | Duration: 25–50 min
    │                        Measure: Task performance, Stroop test
    │
    ├──→ SLEEP ────────────→ Delta binaural (2 Hz) + 174 Hz + pink noise + fade
    │                        RT60: 0.2–0.3s | SPL: <50 dBA | Duration: 30–60 min
    │                        Measure: PSQI, sleep latency, sleep efficiency
    │
    ├──→ PAIN ─────────────→ Alpha/theta crossover + 396 Hz + low-intensity ambient
    │                        RT60: 0.2–0.4s | SPL: <55 dBA | Duration: 20–40 min
    │                        Measure: VAS, analgesic use, HRV
    │
    ├──→ EMOTIONAL ────────→ Theta binaural (6 Hz) + 417/639 Hz + modal music
    │                        RT60: 0.2–0.4s | SPL: <60 dBA | Duration: 20–45 min
    │                        Measure: PSS, PANAS, emotional regulation scale
    │
    └──→ MEDITATION ───────→ Theta binaural (7 Hz) + 432/963 Hz + drone + singing bowls
                             RT60: 0.3–0.5s | SPL: <55 dBA | Duration: 30–90 min
                             Measure: EEG alpha/theta, FFMQ, MAAS
```

### 5.2 Playlist Architecture Template

Every therapeutic playlist follows this 4-phase arc:

| Phase | Duration | Function | Audio Characteristics |
|-------|----------|----------|----------------------|
| **1. Induction** | 2–5 min | Transition from waking state to receptive state | Fade in, descending tempo, carrier tone only, ambient drone |
| **2. Entrainment Core** | 10–30 min | Sustain target frequency protocol for neuro-entrainment | Binaural/isochronic signal at target frequency, low dynamic range (<6 dB), steady tempo |
| **3. Deepening** | 3–5 min | Peak therapeutic event, optional guided component | Slight intensity increase, optional voice guidance, maintain frequency protocol |
| **4. Integration** | 5–10 min | Gradual return to baseline, consolidate effects | Tempo increase to baseline, fade binaural signal, ambient pad wind-down, silence optional |

### 5.3 Room Treatment Design Process

```
1. MEASURE ROOM DIMENSIONS (L × W × H in meters)
        │
        ▼
2. CALCULATE ROOM MODES (axial, tangential, oblique)
   f_axial(n_x, n_y, n_z) = (c/2) × sqrt((n_x/L)² + (n_y/W)² + (n_z/H)²)
        │
        ▼
3. MEASURE OR ESTIMATE CURRENT RT60
   (app-based measurement or Sabine estimate from surface materials)
        │
        ▼
4. GAP ANALYSIS: Target RT60 vs. Actual RT60
        │
        ▼
5. SELECT ABSORBERS: Calculate required α_avg to reach target
   Sabine: α_needed = 0.161 × V / (S × RT60_target)
        │
        ▼
6. PLACE TREATMENT: First-reflection points → corners (bass) → rear wall → ceiling
   Use mirror method: sit at listening position, mark where mirror shows speakers
        │
        ▼
7. ADD DIFFUSION: QRD or skyline diffusers at rear wall/ceiling for spatial envelopment
        │
        ▼
8. ISOLATION: Door seals, window treatments, floor isolation, HVAC quieting
        │
        ▼
9. VERIFY: Spot-check RT60 and background noise; iterate if needed
```

### 5.4 Safety Protocol

| Risk Category | Screening Question | Contraindication | Action |
|--------------|-------------------|-----------------|--------|
| Photosensitive epilepsy | History of seizures triggered by flickering/flashing lights? | Yes → No binaural beats or isochronic tones | Alternative: nature sounds, ambient, slow classical |
| Severe tinnitus | Do you experience persistent ringing/buzzing in ears? | Yes → Avoid frequencies matching tinnitus pitch | Audiologist consultation; masking-based approach only |
| Hyperacusis | Are normal sounds painfully loud? | Yes → All sound therapy contraindicated | Refer to audiologist |
| Hearing loss | Known hearing impairment? | Yes → Adjust frequency range to hearing profile | Audiogram-guided equalization |
| Cochlear implant | Do you have a cochlear implant? | Yes → Consult implant audiologist | Specialized protocols only |
| Psychosis/Schizophrenia | History of psychosis? | Yes → Binaural/entrainment may trigger | Consult psychiatrist; ambient-only if approved |
| Pregnancy (1st trimester) | Are you in the first trimester? | Precaution → Avoid sustained low-freq (<30 Hz) | Limit sessions to 20 min |
| Cardiovascular condition | Serious heart condition / pacemaker? | Precaution → Monitor HRV response closely | Medical supervision; limit intensity |

---

## 6. Self-Update Protocol

- **Crawl pipeline:** `tools/knowledge_updater.py`
- **Schedule:** weekly academic update (Mondays 08:00) + daily news update (07:00)
- **Dedup:** SHA256 of DOI/URL (case-insensitive, whitespace-stripped)
- **Scoring:** composite 0–10 scale = recency (0.4) + keyword_relevance (0.4) + citation_count (0.2)
- **Crawl targets:**
  - ArXiv categories: q-bio.NC, physics.med-ph, cs.SD, cs.HC, stat.AP
  - Semantic Scholar keyword clusters
  - PubMed RSS for music therapy / acoustics / psychoacoustics
  - Frontiers in Psychology / Neuroscience RSS
- **Gap-fill protocol:** sub-knowledge-updater detects gaps → flags for crawl pipeline → WebSearch gap-fill attempt (max 2 queries) → queue for next scheduled crawl
- **Append rule:** new entries appended under Section 7 with date stamp + relevance score
- **Configuration:** externalized to `config.yaml` (loaded at runtime; falls back to sensible defaults)
- **Dry-run support:** `--dry-run` flag previews entries without writing

---

## 7. Knowledge Update Log

_(Entries appended automatically by the crawl pipeline. Baseline seeded with the references in Section 2.)_
