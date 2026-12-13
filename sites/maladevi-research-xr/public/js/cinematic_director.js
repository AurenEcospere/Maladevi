/**
 * Mala Devi Temple — Museum-Grade Documentary Cinematic Director (Version 2)
 *
 * Choreographs a continuous ~2 min 55 sec architectural documentary spanning all 21 historical
 * milestones (t ∈ [0.0, 1.0]) via smooth Catmull-Rom / cubic-eased camera splines:
 *  - Chapter 1: Soaring Gyaraspur twin-hill valley establishing aerial (Pre-850 CE)
 *  - Chapter 2: Descending cliff-quarrying & battered revetment foundation reveal (c. 850–860 CE)
 *  - Chapter 3: Close-up course-by-course masonry laying, pillars & bamboo scaffolding (c. 860–874 CE)
 *  - Chapter 4: Ascending crane orbit around the rising navāṇḍaka śikhara & āmalaka (c. 875–889 CE)
 *  - Chapter 5: Completed golden-sandstone reveal & carved porch sculpture detail (c. 890–1050 CE)
 *  - Chapter 6: LOCKED-CAMERA TIME-LAPSE HOLD #1 — centuries of damp north moss, monsoon streaks,
 *               lichen spread, and staggered porch/mandapa roof collapse (c. 1100–1700 CE)
 *  - Chapter 7: LOCKED-CAMERA / SLOW-ARC HOLD #2 — West/South śikhara breaches & Beglar's ruin (1700–1880 CE)
 *  - Chapter 8: LOCKED-CAMERA TIME-LAPSE HOLD #3 — 1932–93 Gwalior & ASI rescue, piers, 5m wall & stairs
 *  - Chapter 9: Soaring present-day 2026 Gyaraspur ridge & valley finale
 *
 * Fully supports Play, Pause, Reverse, Restart, 0.25x–4x speed, scrubbing to any t,
 * and instant Auto vs Manual camera override.
 */
import * as THREE from "three";

export const DOCUMENTARY_CHAPTERS = [
  {
    index: 0,
    id: "ch-01-establishing",
    tRange: [0.0, 0.075],
    isTimeLapseHold: false,
    provenance: "Inferred",
    period_en: "Pre-850 CE · Geological & Early Ridge",
    period_hi: "850 ई. पूर्व · भूवैज्ञानिक एवं प्राचीन पहाड़ी",
    title_en: "The Vindhyan Ridge of Gyaraspur",
    title_hi: "ग्यारसपुर की विंध्यन पर्वत-श्रेणी",
    subtitle_en: "Before a single stone was quarried, stratified sandstone cliffs overlooked the Malwa valley.",
    subtitle_hi: "किसी भी मंदिर निर्माण से पूर्व, विंध्यन बलुआ पत्थर की चट्टानें मालवा घाटी के ऊपर स्थित थीं।",
    caption_en: "Aerial establishing view across the forested twin-hill valley of Gyaraspur and the uncut sandstone spur.",
    caption_hi: "ग्यारसपुर की वनाच्छादित घाटी और अछूते बलुआ पत्थर पर्वत-स्कंध का विहंगम दृश्य।",
    keyframes: [
      { t: 0.0, pos: [74.0, 31.0, 44.0], tgt: [-2.0, 5.5, -4.0], fov: 44 },
      { t: 0.038, pos: [54.0, 22.5, 31.0], tgt: [-1.5, 5.0, -3.5], fov: 42 },
      { t: 0.075, pos: [38.0, 15.8, 21.0], tgt: [-2.5, 3.8, -2.5], fov: 41 },
    ],
  },
  {
    index: 1,
    id: "ch-02-quarrying",
    tRange: [0.075, 0.185],
    isTimeLapseHold: false,
    provenance: "Inferred",
    period_en: "c. 850–860 CE · Quarrying & Revetment",
    period_hi: "लगभग 850–860 ई. · चट्टान तराश व नींव",
    title_en: "Carving the Living Cliff & Platform",
    title_hi: "जीवंत चट्टान की तराश एवं पुश्ता चबूतरा",
    subtitle_en: "Builders wedge back the north escarpment and raise a massive dry-stone terrace over the slope.",
    subtitle_hi: "शिल्पी उत्तरी चट्टान को तराशते हैं और पूर्वी ढलान पर विशाल शुष्क-पाषाण चबूतरा खड़ा करते हैं।",
    caption_en: "The northwest rock ledge forms the rear wall and monolithic ceiling shelter while battered revetment courses climb from the hillside.",
    caption_hi: "उत्तर-पश्चिमी चट्टान गर्भगृह की छत बनाती है जबकि पुश्ता दीवार के स्तर पहाड़ी से ऊपर उठते हैं।",
    keyframes: [
      { t: 0.075, pos: [38.0, 15.8, 21.0], tgt: [-2.5, 3.8, -2.5], fov: 41 },
      { t: 0.125, pos: [25.5, 9.2, 13.5], tgt: [-3.0, 2.8, -2.2], fov: 40 },
      { t: 0.185, pos: [19.2, 5.4, 9.6], tgt: [3.2, 1.8, 0.4], fov: 39 },
    ],
  },
  {
    index: 2,
    id: "ch-03-masonry-rising",
    tRange: [0.185, 0.330],
    isTimeLapseHold: false,
    provenance: "Illustrative",
    period_en: "c. 860–874 CE · Walls, Pillars & Scaffolding",
    period_hi: "लगभग 860–874 ई. · भित्तियाँ, स्तंभ व मचान",
    title_en: "Course by Course: Carved Stone & Scaffolding",
    title_hi: "स्तर-दर-स्तर: पाषाण चिनाई एवं काष्ठ मचान",
    subtitle_en: "Precision dry-jointed courses seat plinth mouldings, balconies, and ghaṭapallava columns.",
    subtitle_hi: "शुष्क-जोड़ पाषाण स्तरों में अधिष्ठान, वातायन और अलंकृत घटपल्लव स्तंभ स्थापित होते हैं।",
    caption_en: "Close-up of dressed Malwa sandstone courses seating sequentially behind lashed bamboo and timber scaffolding.",
    caption_hi: "बांस-काष्ठ मचान के पीछे तराशे गए बलुआ पत्थर के स्तरों की क्रमिक स्थापना का निकट दृश्य।",
    keyframes: [
      { t: 0.185, pos: [19.2, 5.4, 9.6], tgt: [3.2, 1.8, 0.4], fov: 39 },
      { t: 0.235, pos: [15.4, 3.8, 7.2], tgt: [6.8, 2.5, 0.8], fov: 38 },
      { t: 0.285, pos: [10.8, 5.6, 15.8], tgt: [1.5, 3.6, 0.5], fov: 40 },
      { t: 0.330, pos: [3.2, 7.6, 22.8], tgt: [-0.8, 5.0, 0.2], fov: 40 },
    ],
  },
  {
    index: 3,
    id: "ch-04-tower-crowning",
    tRange: [0.330, 0.455],
    isTimeLapseHold: false,
    provenance: "Inferred",
    period_en: "c. 875–889 CE · Phāṁsanā Roof & Śikhara",
    period_hi: "लगभग 875–889 ई. · फांसना छत एवं शिखर",
    title_en: "Raising the Navāṇḍaka Śikhara",
    title_hi: "नवांडक शिखर एवं आमलक की प्रतिष्ठा",
    subtitle_en: "Curvilinear horseshoe-lattice tiers climb past 14 metres to receive the 24-ribbed āmalaka.",
    subtitle_hi: "गवाक्ष-जाल से अलंकृत वक्ररेखीय शिखर 14 मीटर से ऊपर उठकर 24-धारी आमलक धारण करता है।",
    caption_en: "Ascending crane view tracking the rising śikhara courses, crowning kalaśa finial, and top-down removal of timber scaffolding.",
    caption_hi: "उठते शिखर स्तरों, कलश-स्थापना और ऊपर से नीचे मचान उतरने का ऊर्ध्वगामी दृश्य।",
    keyframes: [
      { t: 0.330, pos: [3.2, 7.6, 22.8], tgt: [-0.8, 5.0, 0.2], fov: 40 },
      { t: 0.378, pos: [13.5, 11.4, 24.0], tgt: [-3.2, 8.8, 0.0], fov: 39 },
      { t: 0.422, pos: [21.8, 15.2, 18.2], tgt: [-4.4, 11.6, 0.0], fov: 38 },
      { t: 0.455, pos: [26.2, 10.6, 11.2], tgt: [-0.4, 7.2, 0.0], fov: 39 },
    ],
  },
  {
    index: 4,
    id: "ch-05-completed-reveal",
    tRange: [0.455, 0.585],
    isTimeLapseHold: false,
    provenance: "Documented",
    period_en: "c. 890–1050 CE · Completed Pratihāra Sanctuary",
    period_hi: "लगभग 890–1050 ई. · पूर्ण प्रतिहार जैन तीर्थ",
    title_en: "A Pratihāra Masterpiece Unveiled",
    title_hi: "प्रतिहार स्थापत्य कला का पूर्ण वैभव",
    subtitle_en: "Fresh golden sandstone, sculpted pillars, and active Jaina inscriptions under clear Malwa skies.",
    subtitle_hi: "ताजे स्वर्णिम बलुआ पत्थर, अलंकृत स्तंभों और जैन अभिलेखों से सुशोभित पूर्ण मंदिर।",
    caption_en: "Revealing the completed East entrance, carved porch pillars, and South balconies before moving to the panoramic time-lapse vantage.",
    caption_hi: "पूर्ण पूर्वी प्रवेश द्वार, मुखमंडप स्तंभों और दक्षिणी वातायनों का सौंदर्य दर्शन।",
    keyframes: [
      { t: 0.455, pos: [26.2, 10.6, 11.2], tgt: [-0.4, 7.2, 0.0], fov: 39 },
      { t: 0.492, pos: [24.8, 4.1, 1.4], tgt: [1.4, 6.2, -0.2], fov: 39 },
      { t: 0.532, pos: [15.4, 2.7, 1.8], tgt: [9.0, 2.6, 0.1], fov: 42 },
      { t: 0.562, pos: [21.5, 7.4, 14.5], tgt: [0.8, 5.4, 0.2], fov: 40 },
      { t: 0.585, pos: [24.8, 13.8, 22.4], tgt: [-0.8, 6.4, 0.2], fov: 40 },
    ],
  },
  {
    index: 5,
    id: "ch-06-timelapse-decay",
    tRange: [0.585, 0.765],
    isTimeLapseHold: true,
    provenance: "Inferred",
    period_en: "c. 1100–1700 CE · Locked-Camera Time-Lapse",
    period_hi: "लगभग 1100–1700 ई. · स्थिर-कैमरा टाइम-लैप्स",
    title_en: "Centuries of Monsoon, Moss & Collapse",
    title_hi: "शताब्दियों का मानसून, काई एवं ध्वंस (टाइम-लैप्स)",
    subtitle_en: "From one steady vantage: damp north moss creeps first, then staggered roof failures unfold.",
    subtitle_hi: "एक स्थिर दृष्टिकोण से: पहले उत्तरी चट्टान पर काई उगती है, फिर क्रमशः मंडप छत ध्वस्त होती है।",
    caption_en: "Time-lapse hold: localized biological patina, monsoon drip streaks, East porch stripping, and Holes #1 & #2 opening into the hall.",
    caption_hi: "स्थिर टाइम-लैप्स: स्थानिक काई, मानसूनी धारियाँ, मुखमंडप क्षति और मंडप छत की दोनों रिक्तियाँ।",
    keyframes: [
      // Virtually locked tripod hold (subtle 0.4m drift across 600 years so changes read crisply!)
      { t: 0.585, pos: [24.8, 13.8, 22.4], tgt: [-0.8, 6.4, 0.2], fov: 40 },
      { t: 0.675, pos: [24.6, 13.9, 22.2], tgt: [-0.8, 6.4, 0.2], fov: 40 },
      { t: 0.765, pos: [24.3, 14.0, 22.0], tgt: [-0.8, 6.4, 0.2], fov: 40 },
    ],
  },
  {
    index: 6,
    id: "ch-07-breaches-beglar",
    tRange: [0.765, 0.855],
    isTimeLapseHold: true,
    provenance: "Documented",
    period_en: "c. 1700–1880 CE · Śikhara Breaches & Beglar",
    period_hi: "लगभग 1700–1880 ई. · शिखर विदरन व बेगलर सर्वेक्षण",
    title_en: "The Tower Breaches & Overgrown Ruin",
    title_hi: "शिखर विदरन एवं बेगलर का जंगल-आच्छादित स्मारक",
    subtitle_en: "Dry-stone masonry strips along the west and south flanks as hillside jungle overtakes the terrace.",
    subtitle_hi: "पश्चिमी व दक्षिणी शिखर से पाषाण झड़ते हैं और घनी झाड़ियाँ चबूतरे को ढँक लेती हैं।",
    caption_en: "Locked West-Southwest framing matching Beglar (1871–72) and Cunningham (1880), showing intact Rock33 cliff contact beneath the breach.",
    caption_hi: "बेगलर (1871–72) व कनिंघम (1880) के विवरणों के अनुरूप पश्चिमी विदरन व चट्टान संधि।",
    keyframes: [
      { t: 0.765, pos: [24.3, 14.0, 22.0], tgt: [-0.8, 6.4, 0.2], fov: 40 },
      { t: 0.790, pos: [-14.0, 12.2, 22.0], tgt: [-4.5, 8.6, 0.2], fov: 39 },
      { t: 0.812, pos: [-26.2, 10.6, 7.6], tgt: [-5.0, 9.2, 0.2], fov: 38 },
      { t: 0.855, pos: [-25.6, 10.7, 7.2], tgt: [-5.0, 9.1, 0.2], fov: 38 },
    ],
  },
  {
    index: 7,
    id: "ch-08-conservation-timelapse",
    tRange: [0.855, 0.962],
    isTimeLapseHold: true,
    provenance: "Documented",
    period_en: "1932–1993 CE · Conservation Time-Lapse",
    period_hi: "1932–1993 ई. · संरक्षण टाइम-लैप्स",
    title_en: "Rescue & Structural Conservation",
    title_hi: "संरक्षण एवं संरचनात्मक पुनरुद्धार (1932–1993)",
    subtitle_en: "M. B. Garde clears the jungle and inserts ashlar piers; ASI rebuilds the 5 m wall, stairs & GI rails.",
    subtitle_hi: "एम. बी. गर्दे द्वारा जंगल सफ़ाई व अशलर स्तंभ; ASI द्वारा 5 मी. पुश्ता दीवार, सीढ़ियाँ व जीआई रेलिंग।",
    caption_en: "Steady documentary vantage watching jungle clearance, retaining-wall masonry consolidation, and the 38-step northeast stairway appear.",
    caption_hi: "जंगल सफ़ाई, 5 मी. पूर्वी पुश्ता दीवार और 38-पग उत्तर-पूर्वी सीढ़ियों का क्रमिक संरक्षण दृश्य।",
    keyframes: [
      { t: 0.855, pos: [-25.6, 10.7, 7.2], tgt: [-5.0, 9.1, 0.2], fov: 38 },
      { t: 0.872, pos: [26.6, 9.6, 13.8], tgt: [2.5, 4.4, -0.6], fov: 41 },
      { t: 0.918, pos: [27.0, 9.9, 13.0], tgt: [2.6, 4.4, -0.6], fov: 41 },
      { t: 0.962, pos: [27.5, 10.3, 12.2], tgt: [2.8, 4.5, -0.8], fov: 41 },
    ],
  },
  {
    index: 8,
    id: "ch-09-present-panorama",
    tRange: [0.962, 1.0],
    isTimeLapseHold: false,
    provenance: "Documented",
    period_en: "2026 CE · Present-Day Gyaraspur",
    period_hi: "2026 ई. · वर्तमान ग्यारसपुर",
    title_en: "Mala Devi Today: Living Heritage Above the Valley",
    title_hi: "वर्तमान मालादेवी: घाटी के ऊपर जीवंत विरासत",
    subtitle_en: "A soaring present-day panorama faithful 1:1 to the 29 August 2026 drone and ground survey.",
    subtitle_hi: "29 अगस्त 2026 के प्रत्यक्ष ड्रोन एवं स्थलीय सर्वेक्षण पर आधारित वर्तमान विहंगम दृश्य।",
    caption_en: "Present-day protected monument (ASI CPM #177) standing anchored in the Vindhyan cliff overlooking Gyaraspur.",
    caption_hi: "विंध्यन चट्टान में संलग्न और ग्यारसपुर घाटी की ओर उन्मुख संरक्षित राष्ट्रीय स्मारक।",
    keyframes: [
      { t: 0.962, pos: [27.5, 10.3, 12.2], tgt: [2.8, 4.5, -0.8], fov: 41 },
      { t: 0.980, pos: [36.5, 16.5, 22.0], tgt: [0.2, 6.2, -0.5], fov: 42 },
      { t: 1.0, pos: [52.0, 26.5, 28.0], tgt: [-1.0, 6.0, -0.5], fov: 44 },
    ],
  },
];

/**
 * Builds a single globally stitched keyframe track across all 9 documentary chapters
 * with Fritsch-Carlson monotonic C1 Cubic Hermite (PCHIP) tangents.
 * Guarantees exact C0 + C1 derivative continuity across EVERY chapter boundary and interior
 * keyframe with zero stop-start velocity kinks and zero overshoot into locked time-lapse holds!
 */
function buildGlobalC1Track(chapters) {
  const knots = [];
  for (const ch of chapters) {
    for (const kf of ch.keyframes || []) {
      const prev = knots[knots.length - 1];
      if (prev && Math.abs(kf.t - prev.t) < 1e-6) {
        continue; // Merge identical chapter boundary knots cleanly
      }
      knots.push({
        t: Number(kf.t),
        vals: [
          Number(kf.pos[0]),
          Number(kf.pos[1]),
          Number(kf.pos[2]),
          Number(kf.tgt[0]),
          Number(kf.tgt[1]),
          Number(kf.tgt[2]),
          Number(kf.fov ?? 40),
        ],
      });
    }
  }

  const m = knots.length;
  const dims = 7;
  const tangents = Array.from({ length: m }, () => new Float64Array(dims));

  if (m >= 2) {
    const h = new Float64Array(m - 1);
    for (let i = 0; i < m - 1; i++) {
      h[i] = Math.max(1e-6, knots[i + 1].t - knots[i].t);
    }

    for (let d = 0; d < dims; d++) {
      const delta = new Float64Array(m - 1);
      for (let i = 0; i < m - 1; i++) {
        delta[i] = (knots[i + 1].vals[d] - knots[i].vals[d]) / h[i];
      }
      // Smooth documentary ease-in/ease-out at global endpoints (t = 0 and t = 1)
      tangents[0][d] = 0.0;
      tangents[m - 1][d] = 0.0;

      for (let i = 1; i < m - 1; i++) {
        const dPrev = delta[i - 1];
        const dNext = delta[i];
        if (dPrev * dNext <= 0 || Math.abs(dPrev) < 1e-9 || Math.abs(dNext) < 1e-9) {
          tangents[i][d] = 0.0;
        } else {
          // Non-uniform Fritsch-Carlson weighted harmonic mean: strictly C1 & monotone-safe!
          const w1 = 2 * h[i] + h[i - 1];
          const w2 = h[i] + 2 * h[i - 1];
          tangents[i][d] = (w1 + w2) / (w1 / dPrev + w2 / dNext);
        }
      }
    }
  }

  return { knots, tangents };
}

const GLOBAL_C1_TRACK = buildGlobalC1Track(DOCUMENTARY_CHAPTERS);

export function evaluateGlobalCinematicPose(tInput, outPos = null, outTgt = null) {
  const { knots, tangents } = GLOBAL_C1_TRACK;
  const m = knots.length;
  if (m === 0) {
    if (outPos) outPos.set(74, 31, 44);
    if (outTgt) outTgt.set(-2, 5.5, -4);
    return { pos: [74, 31, 44], tgt: [-2, 5.5, -4], fov: 44 };
  }
  const t = Math.max(knots[0].t, Math.min(knots[m - 1].t, Number(tInput) || 0));

  if (t <= knots[0].t || m === 1) {
    const v = knots[0].vals;
    if (outPos) outPos.set(v[0], v[1], v[2]);
    if (outTgt) outTgt.set(v[3], v[4], v[5]);
    return { pos: [v[0], v[1], v[2]], tgt: [v[3], v[4], v[5]], fov: v[6] };
  }
  if (t >= knots[m - 1].t) {
    const v = knots[m - 1].vals;
    if (outPos) outPos.set(v[0], v[1], v[2]);
    if (outTgt) outTgt.set(v[3], v[4], v[5]);
    return { pos: [v[0], v[1], v[2]], tgt: [v[3], v[4], v[5]], fov: v[6] };
  }

  let idx = 0;
  for (let i = 0; i < m - 1; i++) {
    if (t >= knots[i].t && t <= knots[i + 1].t) {
      idx = i;
      break;
    }
  }

  const k0 = knots[idx];
  const k1 = knots[idx + 1];
  const m0 = tangents[idx];
  const m1 = tangents[idx + 1];
  const h = Math.max(1e-6, k1.t - k0.t);
  const u = Math.max(0, Math.min(1, (t - k0.t) / h));
  const u2 = u * u;
  const u3 = u2 * u;

  const h00 = 2 * u3 - 3 * u2 + 1;
  const h10 = u3 - 2 * u2 + u;
  const h01 = -2 * u3 + 3 * u2;
  const h11 = u3 - u2;

  const evalDim = (d) =>
    h00 * k0.vals[d] + h10 * h * m0[d] + h01 * k1.vals[d] + h11 * h * m1[d];

  const px = evalDim(0);
  const py = evalDim(1);
  const pz = evalDim(2);
  const tx = evalDim(3);
  const ty = evalDim(4);
  const tz = evalDim(5);
  const fov = evalDim(6);

  if (outPos) outPos.set(px, py, pz);
  if (outTgt) outTgt.set(tx, ty, tz);
  return { pos: [px, py, pz], tgt: [tx, ty, tz], fov };
}

const ROMAN_NUMERALS = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X"];

function formatChapterPayload(c) {
  return {
    index: c.index,
    num: ROMAN_NUMERALS[c.index] || String(c.index + 1),
    id: c.id,
    tStart: c.tRange[0],
    tEnd: c.tRange[1],
    tRange: [...c.tRange],
    isTimeLapseHold: Boolean(c.isTimeLapseHold),
    lockedTimelapse: Boolean(c.isTimeLapseHold),
    provenance: c.provenance,
    period_en: c.period_en,
    period_hi: c.period_hi,
    title_en: c.title_en,
    title_hi: c.title_hi,
    subtitle_en: c.subtitle_en,
    subtitle_hi: c.subtitle_hi,
    caption_en: c.caption_en,
    caption_hi: c.caption_hi,
  };
}

export class CinematicDirector {
  constructor(timelineEngine, callbacks = {}) {
    this.timeline = timelineEngine;
    this.cb = callbacks;
    this.chapters = DOCUMENTARY_CHAPTERS;

    this.active = false;
    this.cameraMode = "auto"; // "auto" | "manual"
    this._currentChapterIdx = -1;
    this._smoothedPos = new THREE.Vector3(74, 31, 44);
    this._smoothedTgt = new THREE.Vector3(-2, 5.5, -4);
    this._smoothedFov = 44;
    this._poseSeeded = false;

    this._tmpPos = new THREE.Vector3();
    this._tmpTgt = new THREE.Vector3();
  }

  getChapters() {
    return this.chapters.map((c) => formatChapterPayload(c));
  }

  findChapterAt(t) {
    const clamped = Math.max(0, Math.min(1, Number(t) || 0));
    for (let i = 0; i < this.chapters.length; i++) {
      const [t0, t1] = this.chapters[i].tRange;
      if (clamped >= t0 && (clamped < t1 || i === this.chapters.length - 1)) {
        return this.chapters[i];
      }
    }
    return this.chapters[this.chapters.length - 1];
  }

  enter({ startAtT = 0.0, autoplay = true, speed = 1.0 } = {}) {
    this.active = true;
    this.cameraMode = "auto";
    this._poseSeeded = false;
    this._currentChapterIdx = -1;
    if (Number.isFinite(Number(startAtT))) {
      this.timeline.setT(Number(startAtT));
    }
    this.timeline.setPlayback({ playing: Boolean(autoplay), speed, direction: 1 });
    this._syncChapterEmit(this.timeline.t, true);
    this.cb.onCinematicCameraModeChange?.("auto");
    this.cb.onCinematicStateChange?.(this.getState());
    return this.getState();
  }

  exit() {
    if (!this.active) return this.getState();
    this.active = false;
    this.timeline.setPlayback({ playing: false });
    this.cb.onCinematicStateChange?.(this.getState());
    return this.getState();
  }

  setCameraMode(mode) {
    const next = mode === "manual" ? "manual" : "auto";
    if (this.cameraMode !== next) {
      this.cameraMode = next;
      if (next === "auto") {
        // Re-seed damping gently from current camera on next tick
        this._poseSeeded = false;
      }
      this.cb.onCinematicCameraModeChange?.(next);
      this.cb.onCinematicStateChange?.(this.getState());
    }
    return this.cameraMode;
  }

  setManualOverride(enabled) {
    return this.setCameraMode(enabled ? "manual" : "auto");
  }

  jumpToChapter(indexOrId, { autoplay } = {}) {
    const ch =
      typeof indexOrId === "number"
        ? this.chapters[Math.max(0, Math.min(this.chapters.length - 1, indexOrId))]
        : this.chapters.find((c) => c.id === indexOrId);
    if (!ch) return null;
    this.timeline.setT(ch.tRange[0]);
    if (autoplay !== undefined) this.timeline.setPlayback({ playing: Boolean(autoplay) });
    this._poseSeeded = false;
    this._syncChapterEmit(this.timeline.t, true);
    this.cb.onCinematicStateChange?.(this.getState());
    return ch;
  }

  _syncChapterEmit(t, force = false) {
    const ch = this.findChapterAt(t);
    if (force || ch.index !== this._currentChapterIdx) {
      this._currentChapterIdx = ch.index;
      this.cb.onChapterChange?.(formatChapterPayload(ch), ch.index);
    }
    return ch;
  }

  evaluatePoseAt(t) {
    const ch = this.findChapterAt(t);
    const pose = evaluateGlobalCinematicPose(t);
    return { ...pose, chapterIndex: ch.index, chapterId: ch.id };
  }

  /**
   * Evaluates globally C1-continuous choreographed documentary camera pose at current timeline t
   * and applies subtle frame-rate-independent damping onto the live Three.js camera & OrbitControls target.
   */
  applyCameraForT(t, camera, orbit, dtSec = 0.016, snap = false) {
    const ch = this._syncChapterEmit(t, false);
    if (!this.active || this.cameraMode !== "auto" || !camera || !orbit) return false;

    const { fov: targetFov } = evaluateGlobalCinematicPose(t, this._tmpPos, this._tmpTgt);
    if (!this._poseSeeded || snap) {
      this._smoothedPos.copy(this._tmpPos);
      this._smoothedTgt.copy(this._tmpTgt);
      this._smoothedFov = targetFov;
      this._poseSeeded = true;
    } else {
      // Smooth exponential tracking across globally C1-continuous track
      const damp = 1.0 - Math.exp(-Math.max(0.001, dtSec) * (ch.isTimeLapseHold ? 8.5 : 5.2));
      this._smoothedPos.lerp(this._tmpPos, damp);
      this._smoothedTgt.lerp(this._tmpTgt, damp);
      this._smoothedFov += (targetFov - this._smoothedFov) * damp;
    }

    camera.position.copy(this._smoothedPos);
    orbit.target.copy(this._smoothedTgt);
    if (Math.abs(camera.fov - this._smoothedFov) > 0.02) {
      camera.fov = this._smoothedFov;
      camera.updateProjectionMatrix();
    }
    camera.lookAt(orbit.target);
    return true;
  }

  getState() {
    const t = this.timeline.t;
    const ch = this.findChapterAt(t);
    return {
      active: this.active,
      playing: this.timeline.playing,
      paused: !this.timeline.playing,
      speed: this.timeline.speed,
      direction: this.timeline.direction,
      cameraMode: this.cameraMode,
      manualOverride: this.cameraMode === "manual",
      chapterIndex: ch.index,
      activeChapterId: ch.id,
      chapter: formatChapterPayload(ch),
      isTimeLapseHold: Boolean(ch.isTimeLapseHold),
      lockedTimelapse: Boolean(ch.isTimeLapseHold),
      t,
      progress: t,
      elapsedSec: Number((t * this.timeline.totalDurationSec).toFixed(1)),
      totalDurationSec: this.timeline.totalDurationSec,
    };
  }
}
