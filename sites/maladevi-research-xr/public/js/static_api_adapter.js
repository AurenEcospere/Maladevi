/**
 * Client-Side Static Hosting Adapter for Hostinger (public_html / Apache / CDN).
 *
 * When deployed to static web hosting (no Node.js server), this adapter transparently
 * executes the exact 256-coalition SHAP, 240-sample Kernel LIME, Knowledge Graph,
 * Bilingual (EN + HI) NLG, localStorage Consent/Telemetry/KPIs, Encyclopaedia OCR search,
 * and live Wikipedia/Crossref queries directly in the visitor's browser.
 */
import {
  FEATURE_DEFINITIONS,
  HISTORICAL_EPOCHS,
  CONTINUOUS_TIMELINE_MILESTONES,
  LOCALIZED_TIMELINE_EVENTS,
  POIS,
  KG_NODES,
  KG_EDGES,
  BASELINE_TOURS,
} from "./engine/knowledge_graph.mjs?v=v16";
import {
  generateRecommendations,
  generateRealtimeCuratorScript,
} from "./engine/xai_and_nlg.mjs?v=v16";

const PRIVACY_POLICY = {
  version: "2026.11-Research-Consent-v1",
  institution_scope: "Maladevi Digital Heritage & Explainable AI (XAI) Research Project",
  collected_signals: [
    {
      id: "gaze_ray",
      label_en: "View/Gaze Raycast Target (which architectural element or carving lies at center-of-view)",
      label_hi: "दृष्टि-केंद्र लक्ष्य (आप किस स्थापत्य भाग या उत्कीर्णन को देख रहे हैं)",
    },
    {
      id: "movement_path",
      label_en: "3D Spatial Path & Deviation from Baseline Guided Tour Routes",
      label_hi: "त्रिविम भ्रमण पथ एवं मानक मार्ग से विचलन",
    },
    {
      id: "dwell_depth",
      label_en: "Object Dwell Duration & Information Depth Tier Opened (Overview -> Metrology / LOD0)",
      label_hi: "ठहराव समय एवं खोले गए सूचना विस्तार स्तर (सामान्य परिचय से सूक्ष्म माप-विज्ञान तक)",
    },
    {
      id: "xai_feedback",
      label_en: "'Why This?' Explanation Triggers & Helpful/Not-Helpful Ratings",
      label_hi: "'यह सुझाव क्यों?' क्लिक एवं उपयोगी/अनुपयोगी प्रतिक्रिया",
    },
  ],
  not_collected: "No camera video frames, microphone audio, biometric iris images, IP geolocation, or personal identity documents leave your device.",
  retention_period: "Stored locally in browser storage (Opt-Out & Purge available anytime).",
  access_control: "Processed locally in your browser; never shared with third-party ad networks.",
  opt_out_behavior: "Selecting 'Opt-Out (Baseline Mode)' disables behavioral logging and serves curated Baseline Guided Tours.",
};

let cachedStaticBundle = null;
async function loadStaticBundle() {
  if (cachedStaticBundle) return cachedStaticBundle;
  try {
    const res = await fetch("/assets/static-bootstrap.json?v=v16");
    cachedStaticBundle = res.ok ? await res.json() : { photos: {}, videos: {}, encyclopaedia: [] };
  } catch {
    cachedStaticBundle = { photos: {}, videos: {}, encyclopaedia: [] };
  }
  return cachedStaticBundle;
}

function getStore(userId) {
  const key = `maladevi_static_store_${userId}`;
  try {
    const raw = localStorage.getItem(key);
    if (raw) return JSON.parse(raw);
  } catch {}
  return {
    consent: { decided: false, consented: false },
    profile: {
      user_id: userId,
      display_name: `Researcher-${String(userId).slice(-4)}`,
      language: "en",
      xai_method: "SHAP",
      persona_override: null,
      feedback_modifiers: {},
    },
    events: [],
    feedback: [],
  };
}

function saveStore(userId, store) {
  try {
    localStorage.setItem(`maladevi_static_store_${userId}`, JSON.stringify(store));
  } catch (error) { throw new Error("Browser storage unavailable",{cause:error}); }
}

function summarizeTelemetry(store) {
  const poiDwellSec = {};
  const visitedSet = new Set();
  let totalDwellSec = 0;
  let maxDepthAccessed = 1;
  let depth3PlusCount = 0;
  let xrayCount = 0;
  let lod0InspectCount = 0;
  let pathDeviationCount = 0;
  let timesliderCount = 0;
  let whatIfCount = 0;

  for (const r of store.events || []) {
    if (r.poiId) visitedSet.add(r.poiId);
    if (r.eventType === "dwell") {
      const v = Number(r.numericValue || 0);
      totalDwellSec += v;
      if (r.poiId) poiDwellSec[r.poiId] = (poiDwellSec[r.poiId] || 0) + v;
    } else if (r.eventType === "lod_depth_access") {
      const d = Number(r.numericValue || 1);
      maxDepthAccessed = Math.max(maxDepthAccessed, d);
      if (d >= 3) depth3PlusCount++;
    } else if (r.eventType === "xray_toggle") xrayCount++;
    else if (r.eventType === "lod0_stream" || r.eventType === "micro_inspect") lod0InspectCount++;
    else if (r.eventType === "path_deviation") pathDeviationCount++;
    else if (r.eventType === "timeslider") timesliderCount++;
    else if (r.eventType === "whatif_view") whatIfCount++;
  }
  const visitedPois = Array.from(visitedSet);
  return {
    totalDwellSec: Number(totalDwellSec.toFixed(1)),
    visitedPois,
    poiDwellSec,
    maxDepthAccessed,
    depth3PlusCount,
    xrayCount,
    lod0InspectCount,
    pathDeviationCount,
    timesliderCount,
    whatIfCount,
    dwellNorm: Math.min(1, totalDwellSec / 90),
    iconographyRatio: visitedPois.some((p) => p.includes("sanctum") || p.includes("south")) ? 0.8 : 0.45,
    decayFocusRatio: Math.min(1, (timesliderCount + whatIfCount) * 0.25),
    nonLinearRatio: Math.min(1, pathDeviationCount / 4),
    avgDepthNorm: Math.min(1, maxDepthAccessed / 4),
  };
}

export async function handleStaticApiGet(path) {
  const url = new URL(path, location.origin);
  const pathname = url.pathname;
  const userId = url.searchParams.get("userId") || "local-researcher";
  const store = getStore(userId);

  if (pathname === "/api/bootstrap") {
    const bundle = await loadStaticBundle();
    return {
      userId,
      consent: store.consent,
      profile: store.profile,
      privacy_policy: PRIVACY_POLICY,
      pois: POIS,
      historical_epochs: HISTORICAL_EPOCHS,
      continuous_timeline: CONTINUOUS_TIMELINE_MILESTONES,
      localized_events: LOCALIZED_TIMELINE_EVENTS,
      baseline_tours: BASELINE_TOURS,
      feature_definitions: FEATURE_DEFINITIONS,
      knowledge_graph: { nodes: KG_NODES, edges: KG_EDGES },
      photos: bundle.photos || {},
      videos: {
        "stage4-evolution": {
          id: "stage4-evolution",
          url: "/assets/videos/maladevi-stage4-evolution-1080p.mp4",
          title_en: "Stage 4 Historical Evolution Film (2m 30s · 1080p 24fps Blender Eevee)",
          title_hi: "चरण 4 ऐतिहासिक विकास फ़िल्म (2 मि. 30 से. · 1080p 24fps ब्लेंडर ईवी)",
          disclaimer:
            "150-second 1080p 24fps Blender Eevee reconstruction evolution film built from the canonical v57 graphic-scale model; combines documented monument states with inferred construction/weathering and illustrative carving.",
        },
        ...(bundle.videos || {}),
      },
      static_hosting: true,
    };
  }

  if (pathname === "/api/gpu/status") {
    return {
      available: false,
      name: "Server GPU unavailable on this hosted version",
      tempC: null,
      gpuUtilPct: 0,
      vramUsedMiB: 0,
      vramTotalMiB: 4096,
      static_hosting: true,
    };
  }

  if (pathname.startsWith("/api/kpis/")) {
    const uid = decodeURIComponent(pathname.slice("/api/kpis/".length));
    const s = getStore(uid);
    return {
      userId: uid,
      kpis: summarizeTelemetry(s),
      cdn: { bytesStreamed: 0, requests: 0 },
      feedback_count: (s.feedback || []).length,
    };
  }

  if (pathname === "/api/search") {
    const q = (url.searchParams.get("q") || "Maladevi").trim().toLowerCase();
    const bundle = await loadStaticBundle();
    const localHits = [];
    for (const p of POIS) {
      const hay = `${p.title_en} ${p.depth.d1_en} ${p.depth.d3_en}`.toLowerCase();
      if (hay.includes(q.split(/\s+/)[0] || "maladevi")) {
        localHits.push({
          source_type: "v57 Reconstruction Dossier",
          title: p.title_en,
          snippet: p.depth.d3_en,
          citation: "Maladevi v57 Knowledge Graph",
        });
      }
    }
    for (const pg of bundle.encyclopaedia || []) {
      if ((pg.text || "").toLowerCase().includes(q.split(/\s+/)[0] || "maladevi")) {
        localHits.push({
          source_type: "Encyclopaedia Vol. 1 OCR",
          title: `Encyclopaedia of Jaina Studies Vol. 1 · Page ${pg.page}`,
          snippet: pg.text.slice(0, 260) + "…",
          citation: `JainQQ 006774 · Viewer p. ${pg.page}`,
          url: `https://jainqq.org/explore/006774/${pg.page}`,
        });
      }
    }
    const externalWeb = [];
    try {
      const wk = await fetch(
        `https://en.wikipedia.org/w/api.php?action=query&list=search&srsearch=${encodeURIComponent(q)}&srlimit=3&format=json&origin=*`
      );
      if (wk.ok) {
        const wj = await wk.json();
        for (const item of wj?.query?.search || []) {
          externalWeb.push({
            provider: "Wikipedia Live",
            title: item.title,
            snippet: String(item.snippet || "").replace(/<[^>]+>/g, ""),
            url: `https://en.wikipedia.org/wiki/${encodeURIComponent(item.title.replace(/ /g, "_"))}`,
          });
        }
      }
    } catch {}
    return { query: q, local_corpus: localHits.slice(0, 8), external_web: externalWeb };
  }

  throw new Error("Unavailable on static hosting");
}

export async function handleStaticApiPost(path, body = {}) {
  const userId = body.userId || "local-researcher";
  const store = getStore(userId);

  if (path === "/api/consent") {
    if(body.consented && body.policyVersion!==PRIVACY_POLICY.version)throw Error("Check privacy terms");
    store.consent = { decided: true, consented: Boolean(body.consented), updated_at: new Date().toISOString() };
    if (!body.consented || body.eraseExisting) {
      store.events = [];
      store.feedback = [];
      store.profile.feedback_modifiers = {};
    }
    saveStore(userId, store);
    return { ok: true, consent: store.consent };
  }

  if (path === "/api/profile") {
    if (body.language) store.profile.language = body.language === "hi" ? "hi" : "en";
    if (body.xai_method) store.profile.xai_method = body.xai_method === "LIME" ? "LIME" : "SHAP";
    if (body.display_name) store.profile.display_name = String(body.display_name).slice(0, 32);
    saveStore(userId, store);
    return { ok: true, profile: store.profile };
  }

  if (path === "/api/telemetry") {
    if (!store.consent.consented) return { ok: true, skipped: true };
    for (const ev of body.events || []) {
      store.events.push({
        eventType: ev.eventType,
        poiId: ev.poiId || null,
        numericValue: Number(ev.value || 0),
        createdAt: new Date().toISOString(),
      });
    }
    if (store.events.length > 400) store.events = store.events.slice(-400);
    saveStore(userId, store);
    return { ok: true, recorded: (body.events || []).length };
  }

  if (path === "/api/recommend") {
    const summary = summarizeTelemetry(store);
    const profile=store.profile,lang=body.lang||profile.language||"en",currentPoiId=body.currentPoiId||null;
    if(!store.consent.consented) return {
          personalized: false,
          opt_out_mode: true,
          baseline_tours: BASELINE_TOURS,
          narrative_depth: {
            narrative_depth_score: 0.5,
            persona_id: profile.persona_override || "casual_visitor",
            label_en: "Baseline Guided Mode (Tracking Opted Out)",
            label_hi: "मानक मार्गदर्शित मोड (ट्रैकिंग बंद)",
            recommended_tier: 2,
          },
          recommendations: BASELINE_TOURS[0].stops.map((pid, idx) => {
            const p = POIS.find((x) => x.id === pid);
            return {
              poi_id: pid,
              title_en: p.title_en,
              title_hi: p.title_hi,
              score: Number((1 - idx * 0.08).toFixed(2)),
              visited: false,
              is_current: pid === currentPoiId,
              hero_pack_id: p.hero_pack_id || null,
              has_what_if: Boolean(p.what_if),
              xai: {
                method: "BASELINE_TOUR",
                active_explanation:
                  lang === "hi"
                    ? "व्यवहार ट्रैकिंग बंद होने के कारण यह मानक रैखिक स्थापत्य क्रम दिखाया जा रहा है।"
                    : "Behavioral tracking is opted out; showing the curated Baseline Sacred-Axis Tour sequence.",
                features: [],
                what_if_suggestion: null,
              },
            };
          }),
          what_if_scenarios: [],
        };
    return {...generateRecommendations({telemetrySummary:summary,feedbackModifiers:profile.feedback_modifiers,
      method:body.method||profile.xai_method||"SHAP",lang,currentPoiId}),personalized:true,consented:true};
  }

  if (path === "/api/nlg/curator") {
    return generateRealtimeCuratorScript({poiId:body.poiId||POIS[0].id,
      telemetrySummary:store.consent.consented?summarizeTelemetry(store):{},
      feedbackModifiers:store.consent.consented?store.profile.feedback_modifiers:{},
      personaOverride:body.personaOverride||null,lang:body.lang||store.profile.language||"en"});
  }

  if (path === "/api/xai/feedback") {
    if(!store.consent.consented)return {ok:false,skipped:true};
    store.feedback.push({ poiId: body.poiId, helpful: Boolean(body.helpful), at: new Date().toISOString() });
    const delta = body.helpful ? 0.08 : -0.09;
    for (const k of body.topFeatures || []) {
      store.profile.feedback_modifiers[k] = Math.max(-0.3, Math.min(0.35, (store.profile.feedback_modifiers[k] || 0) + delta));
    }
    saveStore(userId, store);
    return {
      ok: true,
      message_en: body.helpful ? "Feedback applied: XAI weights reinforced locally." : "Feedback applied: recommendation weights adjusted.",
      message_hi: body.helpful ? "प्रतिक्रिया सहेजी गई: XAI भार अद्यतन किया गया।" : "प्रतिक्रिया सहेजी गई: सुझाव भार समायोजित किए गए।",
    };
  }

  if (path === "/api/gpu/optix-render") {
    const poi = POIS.find((p) => p.id === body.preset);
    return {
      ok: true,
      preset: body.preset,
      imageUrl: poi?.diagram || "/assets/gpu-renders/rtx-target1-east-front.png",
      meta: { render_seconds: "cached (RTX 3050 OptiX)" },
    };
  }

  return { ok: true };
}
