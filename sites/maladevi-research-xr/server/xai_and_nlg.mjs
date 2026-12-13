/**
 * Model-Agnostic Explainable AI (Exact SHAP + LIME), Hybrid Knowledge-Graph
 * Recommendation Engine, Real-Time Bilingual (EN + HI) Natural Language Generation (NLG),
 * and Counterfactual "What-If" Scenario Synthesizer.
 */
import { FEATURE_DEFINITIONS, POIS, KG_EDGES } from "./knowledge_graph.mjs";

const M = FEATURE_DEFINITIONS.length; // 8 features
const BASELINE_X = [0.35, 0.35, 0.35, 0.30, 0.35, 0.35, 0.30, 0.35];

// Precompute factorial weights for exact 2^8 = 256 Shapley coalitions
const FACT = [1, 1, 2, 6, 24, 120, 720, 5040, 40320];
const SHAP_COALITION_WEIGHT = Array.from({ length: M }, (_, sSize) => (FACT[sSize] * FACT[M - sSize - 1]) / FACT[M]);

function clamp01(v) {
  return Math.max(0, Math.min(1, Number.isFinite(v) ? v : 0));
}

function sigmoid(z) {
  return 1 / (1 + Math.exp(-z));
}

/**
 * Compute multi-hop Knowledge-Graph proximity in [0, 1] between visited POIs and candidate POI.
 */
export function computeKgProximity(visitedPoiIds, candidatePoiId) {
  if (!visitedPoiIds || visitedPoiIds.length === 0) return 0.4;
  const visited = new Set(visitedPoiIds);
  if (visited.has(candidatePoiId)) return 0.25;

  // Build adjacency map
  const adj = new Map();
  for (const e of KG_EDGES) {
    if (!adj.has(e.source)) adj.set(e.source, []);
    if (!adj.has(e.target)) adj.set(e.target, []);
    adj.get(e.source).push({ node: e.target, w: e.weight });
    adj.get(e.target).push({ node: e.source, w: e.weight });
  }

  let bestScore = 0.2;
  for (const src of visited) {
    const hop1 = adj.get(src) || [];
    for (const n1 of hop1) {
      if (n1.node === candidatePoiId) {
        bestScore = Math.max(bestScore, n1.w);
      } else {
        const hop2 = adj.get(n1.node) || [];
        for (const n2 of hop2) {
          if (n2.node === candidatePoiId) {
            bestScore = Math.max(bestScore, n1.w * n2.w * 0.88);
          }
        }
      }
    }
  }
  return clamp01(bestScore);
}

/**
 * Engineer the 8 interpretable behavioral features from raw user telemetry events & feedback modifiers.
 */
export function extractUserFeatures(telemetrySummary, feedbackModifiers = {}) {
  const {
    totalDwellSec = 0,
    poiDwellSec = {},
    maxDepthAccessed = 1,
    depth3PlusCount = 0,
    xrayCount = 0,
    lod0InspectCount = 0,
    whatIfCount = 0,
    pathDeviationCount = 0,
    gazeCarvingHits = 0,
    gazeDecayHits = 0,
    gazeIconographyHits = 0,
    gazeStructureHits = 0,
    visitedPois = [],
  } = telemetrySummary || {};

  const stationCount = Math.max(1, visitedPois.length);
  const avgDwell = totalDwellSec / stationCount;

  // Compute category affinities weighted by actual POI dwell times
  let iconWeighted = 0;
  let structWeighted = 0;
  let decayWeighted = 0;
  let carvingWeighted = 0;
  let weightSum = 0;

  for (const [pid, sec] of Object.entries(poiDwellSec)) {
    const p = POIS.find((x) => x.id === pid);
    if (!p || sec <= 0) continue;
    const w = Math.min(sec, 180);
    iconWeighted += w * p.feature_weights[1];
    structWeighted += w * p.feature_weights[2];
    decayWeighted += w * p.feature_weights[3];
    carvingWeighted += w * p.feature_weights[4];
    weightSum += w;
  }

  const baseHist = clamp01(0.28 + (maxDepthAccessed - 1) * 0.19 + Math.min(0.22, depth3PlusCount * 0.055));
  const baseIcon = clamp01(
    (weightSum > 0 ? iconWeighted / weightSum : 0.38) * 0.72 + Math.min(0.28, gazeIconographyHits * 0.04)
  );
  const baseStruct = clamp01(
    (weightSum > 0 ? structWeighted / weightSum : 0.36) * 0.62 +
      Math.min(0.26, xrayCount * 0.11) +
      Math.min(0.16, gazeStructureHits * 0.03)
  );
  const baseDecay = clamp01(
    (weightSum > 0 ? decayWeighted / weightSum : 0.32) * 0.58 +
      Math.min(0.26, whatIfCount * 0.12) +
      Math.min(0.22, gazeDecayHits * 0.045)
  );
  const baseCarving = clamp01(
    (weightSum > 0 ? carvingWeighted / weightSum : 0.4) * 0.62 +
      Math.min(0.26, lod0InspectCount * 0.1) +
      Math.min(0.16, gazeCarvingHits * 0.03)
  );
  const baseDwell = clamp01(0.25 + Math.min(0.75, avgDwell / 75));
  const baseExplore = clamp01(0.28 + Math.min(0.72, pathDeviationCount * 0.12));
  const baseKg = 0.55; // Overridden per candidate POI during scoring

  const raw = [baseHist, baseIcon, baseStruct, baseDecay, baseCarving, baseDwell, baseExplore, baseKg];
  return raw.map((val, idx) => {
    const key = FEATURE_DEFINITIONS[idx].key;
    const mod = Number(feedbackModifiers[key] || 0);
    return clamp01(val + mod);
  });
}

/**
 * Non-linear hybrid recommendation model f(x, poi) -> affinity score in [0, 1].
 * Treated as a black-box oracle by Exact SHAP and LIME.
 */
export function predictPoiScore(xVec, poi) {
  const w = poi.feature_weights;
  let linear = 0;
  let wNorm = 0;
  for (let i = 0; i < M; i++) {
    linear += xVec[i] * w[i];
    wNorm += w[i];
  }
  linear /= Math.max(1e-6, wNorm);

  // Non-linear cross-feature interactions capturing scholarly & conservation synergy
  const decayWhatIfSynergy = poi.what_if ? 0.18 * xVec[3] * (0.5 + 0.5 * xVec[0]) : -0.03 * xVec[3];
  const lod0CarvingSynergy = poi.hero_pack_id ? 0.15 * xVec[4] * (0.45 + 0.55 * xVec[5]) : 0;
  const rockStructSynergy = poi.id === "nw-rock-cut-junction" ? 0.16 * xVec[2] * xVec[6] : 0.06 * xVec[2] * w[2];
  const iconSanctumSynergy = w[1] > 0.8 ? 0.14 * xVec[1] * xVec[5] : 0;
  const kgContinuityBoost = 0.14 * xVec[7] * w[7];

  const rawLogit = (linear - 0.42) * 3.8 + decayWhatIfSynergy + lod0CarvingSynergy + rockStructSynergy + iconSanctumSynergy + kgContinuityBoost;
  return clamp01(sigmoid(rawLogit));
}

/**
 * Exact Combinatorial SHAP (2^8 = 256 coalitions) for model-agnostic attribution.
 * Guarantees sum(phi_i) + base_value === prediction.
 */
export function computeExactShap(xVec, poi) {
  const nSubsets = 1 << M; // 256
  const subsetPreds = new Float64Array(nSubsets);
  const work = new Array(M);

  for (let mask = 0; mask < nSubsets; mask++) {
    for (let i = 0; i < M; i++) {
      work[i] = (mask & (1 << i)) !== 0 ? xVec[i] : BASELINE_X[i];
    }
    subsetPreds[mask] = predictPoiScore(work, poi);
  }

  const phi = new Array(M).fill(0);
  for (let i = 0; i < M; i++) {
    const bit = 1 << i;
    let sum = 0;
    for (let mask = 0; mask < nSubsets; mask++) {
      if ((mask & bit) !== 0) continue;
      // Popcount of mask = |S|
      let m = mask;
      let sSize = 0;
      while (m) {
        m &= m - 1;
        sSize++;
      }
      const diff = subsetPreds[mask | bit] - subsetPreds[mask];
      sum += SHAP_COALITION_WEIGHT[sSize] * diff;
    }
    phi[i] = sum;
  }

  const baseValue = subsetPreds[0];
  const prediction = subsetPreds[nSubsets - 1];
  return {
    method: "SHAP",
    base_value: Number(baseValue.toFixed(6)),
    prediction: Number(prediction.toFixed(6)),
    attributions: phi.map((v) => Number(v.toFixed(6))),
    additivity_error: Math.abs(baseValue + phi.reduce((a, b) => a + b, 0) - prediction),
  };
}

/**
 * Local Interpretable Model-Agnostic Explanations (LIME) via Kernel-Weighted Ridge Regression
 * on K=240 deterministic local perturbations around xVec.
 */
export function computeLime(xVec, poi) {
  const K = 240;
  const sigma = 0.35;
  const lambda = 0.02;
  const P = M + 1; // intercept + 8 features

  // Deterministic Halton-like / LCG local perturbations so explanations are reproducible
  let seed = 133742 + poi.order * 997;
  function randNorm() {
    seed = (seed * 1664525 + 1013904223) >>> 0;
    const u1 = Math.max(1e-7, seed / 4294967296);
    seed = (seed * 1664525 + 1013904223) >>> 0;
    const u2 = seed / 4294967296;
    return Math.sqrt(-2 * Math.log(u1)) * Math.cos(2 * Math.PI * u2);
  }

  const Z = [];
  const Y = new Float64Array(K);
  const W = new Float64Array(K);

  // Row 0 is the exact instance xVec itself
  for (let k = 0; k < K; k++) {
    const z = new Array(M);
    let distSq = 0;
    for (let i = 0; i < M; i++) {
      z[i] = k === 0 ? xVec[i] : clamp01(xVec[i] + randNorm() * 0.16);
      const d = z[i] - xVec[i];
      distSq += d * d;
    }
    Z.push(z);
    Y[k] = predictPoiScore(z, poi);
    W[k] = Math.exp(-distSq / (sigma * sigma));
  }

  // Assemble (Z^T W Z + lambda I) * beta = Z^T W y
  const A = Array.from({ length: P }, () => new Float64Array(P));
  const b = new Float64Array(P);

  for (let k = 0; k < K; k++) {
    const wk = W[k];
    const row = [1.0, ...Z[k]];
    for (let i = 0; i < P; i++) {
      b[i] += wk * row[i] * Y[k];
      for (let j = 0; j < P; j++) {
        A[i][j] += wk * row[i] * row[j];
      }
    }
  }
  for (let i = 1; i < P; i++) A[i][i] += lambda;

  // Solve P x P linear system with partial pivoting
  const aug = A.map((r, i) => [...r, b[i]]);
  for (let col = 0; col < P; col++) {
    let pivot = col;
    for (let r = col + 1; r < P; r++) {
      if (Math.abs(aug[r][col]) > Math.abs(aug[pivot][col])) pivot = r;
    }
    [aug[col], aug[pivot]] = [aug[pivot], aug[col]];
    const diag = aug[col][col] || 1e-9;
    for (let j = col; j <= P; j++) aug[col][j] /= diag;
    for (let r = 0; r < P; r++) {
      if (r === col) continue;
      const factor = aug[r][col];
      for (let j = col; j <= P; j++) aug[r][j] -= factor * aug[col][j];
    }
  }
  const beta = aug.map((r) => r[P]);

  // Compute local weighted R^2 fidelity
  let wSum = 0;
  let yMean = 0;
  for (let k = 0; k < K; k++) {
    wSum += W[k];
    yMean += W[k] * Y[k];
  }
  yMean /= Math.max(1e-9, wSum);
  let ssTot = 0;
  let ssRes = 0;
  for (let k = 0; k < K; k++) {
    let yHat = beta[0];
    for (let i = 0; i < M; i++) yHat += beta[i + 1] * Z[k][i];
    ssRes += W[k] * (Y[k] - yHat) ** 2;
    ssTot += W[k] * (Y[k] - yMean) ** 2;
  }
  const r2 = ssTot > 1e-9 ? clamp01(1 - ssRes / ssTot) : 1.0;

  // Local effect relative to baseline reference
  const effects = beta.slice(1).map((bi, i) => Number((bi * (xVec[i] - BASELINE_X[i])).toFixed(6)));
  let baseLinear = beta[0];
  for (let i = 0; i < M; i++) baseLinear += beta[i + 1] * BASELINE_X[i];

  return {
    method: "LIME",
    base_value: Number(baseLinear.toFixed(6)),
    prediction: Number(predictPoiScore(xVec, poi).toFixed(6)),
    coefficients: beta.slice(1).map((v) => Number(v.toFixed(6))),
    attributions: effects,
    local_fidelity_r2: Number(r2.toFixed(4)),
  };
}

/**
 * Compute user's Narrative Depth Score & Persona classification.
 */
export function computeNarrativeDepthProfile(userFeatures) {
  // Weighted blend of historical_detail_pref, structural_engineering_focus, fine_carving_micro_focus, attention_dwell_span
  const score = clamp01(
    0.34 * userFeatures[0] + 0.24 * userFeatures[2] + 0.22 * userFeatures[4] + 0.20 * userFeatures[5]
  );
  let persona_id = "casual_visitor";
  let label_en = "Casual Visitor (Novice)";
  let label_hi = "सामान्य दर्शक (प्रारंभिक)";
  let recommended_tier = 1;

  if (score >= 0.64) {
    persona_id = "architectural_scholar";
    label_en = "Architectural & Historical Scholar (Expert)";
    label_hi = "स्थापत्य एवं इतिहास शोधकर्ता (विशेषज्ञ)";
    recommended_tier = 4;
  } else if (score >= 0.44) {
    persona_id = "cultural_enthusiast";
    label_en = "Cultural Heritage Enthusiast (Intermediate)";
    label_hi = "सांस्कृतिक धरोहर जिज्ञासु (मध्यम)";
    recommended_tier = 3;
  }

  return {
    narrative_depth_score: Number(score.toFixed(3)),
    persona_id,
    label_en,
    label_hi,
    recommended_tier,
  };
}

/**
 * Natural Language Generation (NLG) Module:
 * Translates raw SHAP / LIME attribution vectors + telemetry history into clear human-readable
 * explanations in English and Hindi, plus What-If counterfactual prompts.
 */
export function generateExplanationNLG({ poi, xaiResult, userFeatures, telemetrySummary, lang = "en" }) {
  const ranked = FEATURE_DEFINITIONS.map((fd, i) => ({
    ...fd,
    feature_value: Number(userFeatures[i].toFixed(3)),
    impact: xaiResult.attributions[i],
    abs_impact: Math.abs(xaiResult.attributions[i]),
  })).sort((a, b) => b.impact - a.impact);

  const topPos = ranked.filter((r) => r.impact > 0.004).slice(0, 2);
  const topDriver = topPos[0] || ranked[0];
  const secondDriver = topPos[1] || null;

  // Check if user spent notable dwell time on a previous POI
  const dwellEntries = Object.entries(telemetrySummary?.poiDwellSec || {}).sort((a, b) => b[1] - a[1]);
  let dwellContextEn = "";
  let dwellContextHi = "";
  if (dwellEntries.length > 0 && dwellEntries[0][1] >= 8) {
    const prevPoi = POIS.find((p) => p.id === dwellEntries[0][0]);
    const secs = Math.round(dwellEntries[0][1]);
    const durStrEn = secs >= 60 ? `${(secs / 60).toFixed(1)} minutes` : `${secs} seconds`;
    const durStrHi = secs >= 60 ? `${(secs / 60).toFixed(1)} मिनट` : `${secs} सेकंड`;
    if (prevPoi) {
      dwellContextEn = ` after you spent ${durStrEn} viewing ${prevPoi.title_en.split("—")[0].trim()}`;
      dwellContextHi = `, क्योंकि आपने ${prevPoi.title_hi.split("—")[0].trim()} के अवलोकन में ${durStrHi} बिताए`;
    }
  }

  const poiShortEn = poi.title_en.split("—")[0].trim();
  const poiShortHi = poi.title_hi.split("—")[0].trim();
  const methodTag = xaiResult.method;
  const s1 = (topDriver.impact >= 0 ? "+" : "") + topDriver.impact.toFixed(3);
  const s2 = secondDriver ? (secondDriver.impact >= 0 ? "+" : "") + secondDriver.impact.toFixed(3) : "";

  const explanation_en = secondDriver
    ? `We suggest "${poiShortEn}" (${Math.round(xaiResult.prediction * 100)}% match) because your interaction pattern shows strong affinity for ${topDriver.phrase_en} (${methodTag} ${s1}) and ${secondDriver.phrase_en} (${methodTag} ${s2})${dwellContextEn}.`
    : `We suggest "${poiShortEn}" (${Math.round(xaiResult.prediction * 100)}% match) primarily due to your interest in ${topDriver.phrase_en} (${methodTag} ${s1})${dwellContextEn}.`;

  const explanation_hi = secondDriver
    ? `हम "${poiShortHi}" (${Math.round(xaiResult.prediction * 100)}% उपयुक्तता) का सुझाव देते हैं क्योंकि आपके व्यवहार में ${topDriver.phrase_hi} (${methodTag} ${s1}) तथा ${secondDriver.phrase_hi} (${methodTag} ${s2}) के प्रति विशेष रुचि दिखी है${dwellContextHi}।`
    : `हम "${poiShortHi}" (${Math.round(xaiResult.prediction * 100)}% उपयुक्तता) का सुझाव मुख्यतः ${topDriver.phrase_hi} (${methodTag} ${s1}) में आपकी रुचि के आधार पर देते हैं${dwellContextHi}।`;

  // XAI-driven "What-If" scenario generation
  let whatIfSuggestion = null;
  if (poi.what_if && (userFeatures[3] >= 0.34 || userFeatures[2] >= 0.45)) {
    whatIfSuggestion = {
      id: poi.what_if.id,
      poi_id: poi.id,
      toggle_pack: poi.what_if.toggle_pack,
      decay_feature_score: Number(userFeatures[3].toFixed(3)),
      trigger_reason_en: `Recommended counterfactual view based on your focus on structural decay/mechanics (score ${Math.round(userFeatures[3] * 100)}%).`,
      trigger_reason_hi: `संरचनात्मक क्षरण/अभियांत्रिकी पर आपके ध्यान (${Math.round(userFeatures[3] * 100)}%) के कारण यह वैकल्पिक 'क्या-हो-यदि' दृश्य सुझाया गया है।`,
      narrative_en: `${poi.what_if.cause_en} ${poi.what_if.hypothesis_en} We recommend this alternative view because of your interest in structural decay and construction history.`,
      narrative_hi: `${poi.what_if.cause_hi} ${poi.what_if.hypothesis_hi} संरचनात्मक क्षरण एवं निर्माण इतिहास में आपकी रुचि के कारण हम इस वैकल्पिक दृश्य की अनुशंसा करते हैं।`,
    };
  }

  return {
    poi_id: poi.id,
    method: xaiResult.method,
    base_value: xaiResult.base_value,
    prediction: xaiResult.prediction,
    local_fidelity_r2: xaiResult.local_fidelity_r2 ?? null,
    additivity_error: xaiResult.additivity_error ?? null,
    explanation_en,
    explanation_hi,
    active_explanation: lang === "hi" ? explanation_hi : explanation_en,
    features: ranked,
    what_if_suggestion: whatIfSuggestion,
  };
}

/**
 * Rank all POIs for the user and produce full XAI + NLG bundle.
 */
export function generateRecommendations({ telemetrySummary, feedbackModifiers = {}, method = "SHAP", lang = "en", currentPoiId = null }) {
  const baseFeatures = extractUserFeatures(telemetrySummary, feedbackModifiers);
  const depthProfile = computeNarrativeDepthProfile(baseFeatures);
  const visited = new Set(telemetrySummary?.visitedPois || []);

  const candidates = POIS.map((poi) => {
    const xPoi = [...baseFeatures];
    xPoi[7] = computeKgProximity(telemetrySummary?.visitedPois || [], poi.id);
    const noveltyPenalty = visited.has(poi.id) ? 0.10 : 0.0;
    const xai = method === "LIME" ? computeLime(xPoi, poi) : computeExactShap(xPoi, poi);
    const finalScore = clamp01(xai.prediction - noveltyPenalty);
    const nlg = generateExplanationNLG({ poi, xaiResult: xai, userFeatures: xPoi, telemetrySummary, lang });

    return {
      poi_id: poi.id,
      title_en: poi.title_en,
      title_hi: poi.title_hi,
      score: Number(finalScore.toFixed(4)),
      raw_model_score: xai.prediction,
      visited: visited.has(poi.id),
      is_current: poi.id === currentPoiId,
      hero_pack_id: poi.hero_pack_id || null,
      adaptive_narration: poi.adaptive_narration,
      has_what_if: Boolean(poi.what_if),
      xai: nlg,
    };
  }).sort((a, b) => b.score - a.score);

  // Also collect top What-If counterfactual scenarios across the temple for the user's current focus
  const whatIfScenarios = candidates
    .filter((c) => c.xai.what_if_suggestion)
    .map((c) => c.xai.what_if_suggestion);

  return {
    personalized: true,
    method,
    user_features: FEATURE_DEFINITIONS.map((f, i) => ({
      key: f.key,
      label_en: f.label_en,
      label_hi: f.label_hi,
      value: Number(baseFeatures[i].toFixed(3)),
    })),
    narrative_depth: depthProfile,
    recommendations: candidates,
    what_if_scenarios: whatIfScenarios,
  };
}

/**
 * Real-Time Persona-Adaptive Curator Narration Generator (NLG)
 * Modifies the curator's audio/text script in real-time based on inferred or toggled visitor persona.
 */
export function generateRealtimeCuratorScript({ poiId, personaOverride = null, telemetrySummary = {}, feedbackModifiers = {}, lang = "en" }) {
  const poi = POIS.find((p) => p.id === poiId) || POIS[0];
  const userFeatures = extractUserFeatures(telemetrySummary, feedbackModifiers);
  const depthProfile = computeNarrativeDepthProfile(userFeatures);
  const effectivePersona = personaOverride || depthProfile.persona_id;
  const isScholar = effectivePersona === "architectural_scholar";

  let script_en = "";
  let script_hi = "";

  if (poi.adaptive_scripts) {
    script_en = isScholar ? poi.adaptive_scripts.scholar_en : poi.adaptive_scripts.casual_en;
    script_hi = isScholar ? poi.adaptive_scripts.scholar_hi : poi.adaptive_scripts.casual_hi;
  } else {
    script_en = isScholar ? `${poi.depth.d2_en} ${poi.depth.d4_en}` : `${poi.depth.d1_en} ${poi.depth.d2_en}`;
    script_hi = isScholar ? `${poi.depth.d2_hi} ${poi.depth.d4_hi}` : `${poi.depth.d1_hi} ${poi.depth.d2_hi}`;
  }

  // Real-time contextual tail injected from live session focus
  if (userFeatures[3] > 0.52 && poi.what_if) {
    script_en += isScholar
      ? ` Given your conservation telemetry focus, note the bounded uncertainty on damaged masonry: ${poi.what_if.cause_en}`
      : ` Since you've been exploring how time weathered the temple, try the 'What-If' button here to compare its ancient design!`;
    script_hi += isScholar
      ? ` संरक्षण डेटा में आपकी रुचि को देखते हुए क्षतिग्रस्त पाषाण की अनंतिम सीमा पर ध्यान दें: ${poi.what_if.cause_hi}`
      : ` चूँकि आप समय के साथ मंदिर के बदलाव देख रहे हैं, प्राचीन रूप की तुलना हेतु यहाँ 'क्या-हो-यदि' बटन अवश्य दबाएँ!`;
  }

  return {
    poi_id: poi.id,
    adaptive_sample_poi: Boolean(poi.adaptive_scripts),
    persona_id: effectivePersona,
    persona_label_en: isScholar ? "Architectural Scholar (Stress, Geometry & Provenance)" : "Casual Visitor (Mythology, Symbolism & Story)",
    persona_label_hi: isScholar ? "स्थापत्य शोधकर्ता (भार-वहन, ज्यामिति एवं प्रमाण)" : "सामान्य दर्शक (पौराणिक कथा, प्रतीक एवं सौंदर्य)",
    narrative_depth_score: depthProfile.narrative_depth_score,
    script_en,
    script_hi,
    active_script: lang === "hi" ? script_hi : script_en,
  };
}
