# Frame Craft & Stickman Motion Study
### Pre-Production Breakdown: Bendia Style + Explaining-Niche Mechanics (No Mascot)

Before animating our first video, this study breaks down **how each frame is constructed**, **how the explainer pacing works**, and **how the stickman rig actually moves** to feel crisp, comedic, and intentional rather than stiff or cheap.

---

## 1. Anatomy of a Single Frame (16:9 · 1920×1080)

Classic explainer channels in the Bendia / Paint Explainer / Casually Explained niche use a **5-layer depth stack** on every frame:

1. **Layer 0 — Stark Stage Backdrop (`#FFFFFF`)**
   - Almost pure white so every black outline pops at 100% contrast even on small phone screens.
   - Subtle scene framing only when needed (e.g., dashed vertical split-line, tan corkboard texture block for myth/intro boards, tiny ground shadow oval `#E8E8EC`).
2. **Layer 1 — Top Header Banner (Safe Top 12% of Frame)**
   - Bold, ultra-heavy sans-serif display title centered or top-aligned (`#111111` ink with `#D9383A` red highlight accent for country/number/twist).
   - Enters with a crisp vertical pop (`+18px → 0px`, cubic overshoot) on scene cuts so the viewer immediately knows *what* chapter they are watching.
   - Include a subtle corner chapter badge (`#1 / 10`, country flag icon) + micro progress bar along the very top edge (`4px` crimson bar) to maintain retention momentum.
3. **Layer 2 — Visual Gag / Hero Props**
   - *Rule of one focal idea per beat*: never clutter the screen with 5 competing concepts at once.
   - Props appear **sequentially** on narration beats (Hook prop → Twist/Action prop → Origin card/stamp).
   - Hand-drawn **crimson callout circles (`#D9383A`)**, curved arrows, dashed motion trails, and **yellow sticky notes (`#FFE26A`)** guide the eye directly to the punchline.
4. **Layer 3 — Stickman Actor(s) (No Mascot)**
   - Round white head (`r=68` base), uniform thick black outline (`10px` at 1080p), flat shirt torso block (`#6BAED6` lead narrator/everyman, `#A63A50` maroon / `#6E9F75` sage / `#E0B44C` mustard for secondary characters so viewers immediately tell roles apart).
   - Minimalist stick limbs with `round` linecaps/linejoins, small expressive mitten/pointer hands, oval feet.
   - Grounded with a flat soft ellipse contact shadow underneath (`rgba(0,0,0,0.08)`) that compresses/expands when the stickman jumps or leans.
5. **Layer 4 — Comedic Side Caption + Bottom Subtitle Bar**
   - **Signature Bendia-style side aside**: short, punchy all-caps annotation floating beside the stickman's head with a slight tilt (`-4°` to `+4°`) and tiny pointer arrow (e.g., `"WAIT, REALLY?"`, `"CARDIO AT MIDNIGHT"`, `"SMELLS LIKE RICH."`).
   - **Clean subtitle band** at the bottom safe margin (dark pill or crisp bold outlined text) carrying the exact voiceover line — ready to swap seamlessly with user narration timestamps.

---

## 2. How Each Beat Is Edited (The 3-Beat Explainer Formula)

Every tradition/segment runs **~8 seconds** (scaled automatically once voiceover is supplied) and cycles through **3 distinct visual states**:

| Beat | Timing Share | Purpose | Visual Change |
|---|---|---|---|
| **Beat A — Hook / Setup** | `0% → 38%` | Introduce country + bizarre custom | Country badge + title slam in; stickman enters (`explain` / `neutral`) pointing at prop #1 |
| **Beat B — Action / Comedy** | `38% → 72%` | Show the absurd physical action + side joke | Pose snap + squash/stretch + animated prop motion (chomping grapes, jumping chair, swinging fireballs, running suitcase) + tilted red side caption pops |
| **Beat C — Payoff / Why** | `72% → 100%` | Quick meaning/origin twist | Camera micro-zoom (`1.04x`), yellow sticky note or green checkmark badge pops in, stickman shifts to `happy` / `skeptical` / `deadpan` |

> **Why this works:** The screen refreshes visually every **2–3 seconds** — eliminating static "PowerPoint slide" fatigue while keeping the artwork dead simple and readable.

---

## 3. How the Stickman Is Moved (Rigging & Animation Principles)

A stick figure looks *cheap* when it slides stiffly with linear interpolation (`t`). It looks *like a real YouTube explainer* when built with a **hierarchical joint rig** + **exaggerated animation principles**:

### Hierarchical Joint Rig (SVG Pivot Tree)
```
root (x, y, scaleX, scaleY, groundShadow)
├── legs (hipL, hipR → kneeL, kneeR → footL, footR)
├── torso (tiltAngle, bobY, flat shirt polygon)
│   ├── leftArm (shoulderL → elbowL → wristL → handShape)
│   ├── rightArm (shoulderR → elbowR → wristR → handShape)
│   └── head (neckPivot → headTilt, bounceY)
│       ├── eyebrows (left/right angle + height)
│       ├── eyes (dot / wide / squint / coin / blink)
│       ├── mouth (smile / open-talk / O-shock / wavy / grimace)
│       └── fx (sweat drops, blush, sparkle, `?`, `!`, puff cheeks)
```

### The 6 Motion Rules Applied in Our Engine
1. **Pose-to-Pose + Back-Out Overshoot Easing**
   - Transitions between poses don't glide linearly; they accelerate fast and overshoot ~8–12% before snapping back (`easeOutBack`), mimicking hand-snapped cartoon timing.
2. **Anticipation → Action → Settle**
   - Before a jump (Denmark chair leap, Brazil 7 waves), the rig *crouches down* (`scaleY: 0.88`, `scaleX: 1.10`) for ~0.18s, explodes upward (`scaleY: 1.12`, `scaleX: 0.90`), and settles back to `1.0`.
3. **Secondary Motion & Micro-Life (Never Frozen)**
   - Even while "standing still", the torso breathes gently (`±2.5px` sine wave), the head tilts subtly on emphasis, eyes blink naturally every ~3.2s, and the mouth cycles (`closed → open → half`) during narration.
4. **Animating "On Twos" Feel (Crisp Pop)**
   - Output video is encoded at **`30 fps`**, while character animation evaluates cleanly on rhythmic **15 Hz stepped keys** (classic "on twos" crispness) — giving intentional hand-animated energy while keeping render time fast and lines razor sharp.
5. **Impact Micro-Shake & Camera Punch-In**
   - Heavy beats (plate smashing, bell clang, fireballs, `"12!"` midnight hit) trigger a quick decaying screen shake (`±6px` for `0.25s`) and a subtle camera push (`1.0 → 1.045`).
6. **Expressive Props Carry Half the Joke**
   - Clock hands spin to 12:00, grape counter ticks `1→12`, ceramic plates burst into flying shards, temple bell swings pendulum-style with concentric sound rings, ocean waves scroll under leaping feet, flames orbit on a wire with trailing ember arcs.

---

## 4. Pipeline Connection (Voiceover-Ready)

This first video ships with **complete script timings** for silent preview + MP4 draft:
- Once you record and share your voiceover file, run:
  ```bash
  python3 scripts/trim_and_time.py voiceover.wav --out-dir build
  ```
- That cuts dead air, normalizes to `-16 LUFS`, and outputs `*_timeline.json`.
- Feeding those exact segment lengths into our storyboard JSON automatically re-times every stickman pose, prop pop, and subtitle to match **your** voice, then re-exports the final synced `1920x1080` MP4.
