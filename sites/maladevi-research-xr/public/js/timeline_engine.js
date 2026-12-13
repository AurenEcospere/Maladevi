/**
 * Mala Devi Temple — Deterministic Multi-Track Continuous Historical Simulation Engine
 *
 * Drives continuous normalized historical time t ∈ [0.0, 1.0] across 21 milestones
 * and 9 independent tracks:
 *  1. Architectural construction (course-stepped height progression)
 *  2. Stone/course seating frontier & active construction staging
 *  3. Surface weathering & micro-erosion
 *  4. Spatially-localized biological growth (north damp moss, ledge mats, upper lichen, base splash, monsoon algae)
 *  5. Staggered localized structural detachments & physically grounded rubble accumulation
 *  6. Gradual Gwalior State (1932–36) & ASI (1968–2026) conservation & cleaning
 *  7. Historical environment & forest-density evolution
 *  8. Lighting, atmosphere & solar progression
 *  9. Legacy epoch compatibility + dynamic adoption of continuous-timeline-21-spec.json
 *
 * Purely deterministic: scrubbing forward, backward, or jumping to any t yields
 * identical state with zero drift, zero popping, and zero crossfade artifacts.
 */

export function clamp01(v) {
  return v <= 0 ? 0 : v >= 1 ? 1 : v;
}

export function smoothstep(edge0, edge1, x) {
  if (edge1 <= edge0) return x >= edge1 ? 1 : 0;
  const u = clamp01((x - edge0) / (edge1 - edge0));
  return u * u * (3 - 2 * u);
}

export function lerp(a, b, t) {
  return a + (b - a) * t;
}

/**
 * Pure deterministic string hash mapped to [0, 1).
 * Used for asynchronous per-component weathering, moss phase offsets, and collapse tilts.
 */
export function deterministicHash01(str) {
  const s = String(str || "");
  let h = 2166136261 >>> 0;
  for (let i = 0; i < s.length; i++) {
    h ^= s.charCodeAt(i);
    h = Math.imul(h, 16777619) >>> 0;
  }
  return (h >>> 0) / 4294967296;
}

/**
 * Evaluates a piecewise-linear / cosine-eased keyframe curve [[t0, v0], [t1, v1], ...].
 */
export function sampleCurve(points, t, smooth = true) {
  if (!Array.isArray(points) || points.length === 0) return 0;
  if (t <= points[0][0]) return points[0][1];
  const last = points[points.length - 1];
  if (t >= last[0]) return last[1];
  for (let i = 0; i < points.length - 1; i++) {
    const [t0, v0] = points[i];
    const [t1, v1] = points[i + 1];
    if (t >= t0 && t <= t1) {
      const span = Math.max(1e-6, t1 - t0);
      const u = (t - t0) / span;
      const e = smooth ? u * u * (3 - 2 * u) : u;
      return v0 + (v1 - v0) * e;
    }
  }
  return last[1];
}

/**
 * 21 Historical Milestones across t ∈ [0.0, 1.0], grounded in workspace documentary research
 * and strictly categorized into Documented | Inferred | Illustrative provenance.
 */
export const DEFAULT_MILESTONES_21 = [
  {
    index: 0,
    id: "ms-01-natural-ridge",
    t: 0.0,
    phase: "preconstruction",
    legacyStageId: "stage-01-preconstruction",
    legacyEpochId: "epoch-geology",
    year: -1000,
    year_label_en: "Pre-850 CE",
    year_label_hi: "850 ई. पूर्व",
    title_en: "Uncut Vindhyan Sandstone Ridge",
    title_hi: "अछूता विंध्यन बलुआ पत्थर पर्वत-स्कंध",
    short_en: "1. Natural Ridge",
    short_hi: "1. प्राकृतिक पहाड़ी",
    summary_en: "An uncut stratified Upper Vindhyan sandstone hillside clothed in central Indian dry-deciduous forest overlooks the Gyaraspur valley.",
    summary_hi: "ग्यारसपुर घाटी के ऊपर विंध्यन बलुआ पत्थर की अछूती पहाड़ी और शुष्क-पर्णपाती वन फैला था।",
    section_en: "Gyaraspur Ridge & Bedrock",
    section_hi: "ग्यारसपुर पहाड़ी एवं चट्टान",
    provenance: "Inferred",
    citation: "Beglar 1878 p. 92; Krishna Deva 1968 p. 261; 29 Aug 2026 DJI SRT elevation profile",
    solarHour: 9.2,
  },
  {
    index: 1,
    id: "ms-02-buddhist-hilltop",
    t: 0.035,
    phase: "preconstruction",
    legacyStageId: "stage-01-preconstruction",
    legacyEpochId: "epoch-buddhist",
    year: -250,
    year_label_en: "c. 3rd c. BCE–7th c. CE",
    year_label_hi: "ई.पू. 3री–7वीं शती ई.",
    title_en: "Early Gyaraspur Stūpa & Hilltop Landscape",
    title_hi: "आरंभिक ग्यारसपुर स्तूप एवं पहाड़ी परिदृश्य",
    short_en: "2. Early Ridge",
    short_hi: "2. प्राचीन स्तूप",
    summary_en: "Low Buddhist stūpa mounds occupy the upper ridge while the lower eastern shelf remains unquarried living rock.",
    summary_hi: "ऊपरी पहाड़ी पर प्राचीन बौद्ध स्तूप टीले स्थित हैं जबकि निचली चट्टानी ढलान अभी अछूती है।",
    section_en: "Upper Hilltop Plateau",
    section_hi: "ऊपरी पहाड़ी पठार",
    provenance: "Documented",
    citation: "Beglar 1878 pp. 91–93; IAR 1990–91 p. 95",
    solarHour: 9.5,
  },
  {
    index: 2,
    id: "ms-03-site-clearing",
    t: 0.070,
    phase: "construction",
    legacyStageId: "stage-02-construction-begins",
    legacyEpochId: "epoch-construction-begins",
    year: 850,
    year_label_en: "c. 850 CE",
    year_label_hi: "लगभग 850 ई.",
    title_en: "Site Clearing & Quarry Bench Layout",
    title_hi: "स्थल सफ़ाई एवं खदान स्तर निर्धारण",
    short_en: "3. Site Clearing",
    short_hi: "3. स्थल तैयारी",
    summary_en: "Pratihāra master builders clear timber from the mid-slope spur and stake the east-facing sāndhāra temple axis against the north cliff.",
    summary_hi: "प्रतिहार स्थपति पहाड़ी ढलान से वृक्ष हटाकर उत्तरी चट्टान के सहारे पूर्वमुखी मंदिर की धुरी निर्धारित करते हैं।",
    section_en: "Terrace Spur & Quarry Yard",
    section_hi: "चबूतरा एवं पाषाण प्रांगण",
    provenance: "Illustrative",
    citation: "Krishna Deva 1968 p. 261 (construction staging illustrative)",
    solarHour: 9.7,
  },
  {
    index: 3,
    id: "ms-04-cliff-quarrying",
    t: 0.115,
    phase: "construction",
    legacyStageId: "stage-02-construction-begins",
    legacyEpochId: "epoch-construction-begins",
    year: 853,
    year_label_en: "c. 852–855 CE",
    year_label_hi: "लगभग 852–855 ई.",
    title_en: "Northwest Cliff Quarrying & Rock-Cut Shelf",
    title_hi: "उत्तर-पश्चिमी चट्टान तराश एवं शैल-कट छत",
    short_en: "4. Cliff Quarry",
    short_hi: "4. चट्टान कटाई",
    summary_en: "Masons wedge and dress the living Vindhyan escarpment to form the rear Rock33 wall and monolithic ceiling shelter for the future sanctum.",
    summary_hi: "शिल्पी विंध्यन चट्टान को तराशकर पिछली Rock33 दीवार और भविष्य के गर्भगृह की एकाश्म छत तैयार करते हैं।",
    section_en: "NW Rock33 Cliff Junction",
    section_hi: "उत्तर-पश्चिमी चट्टान संधि",
    provenance: "Inferred",
    citation: "Beglar 1878 p. 92; EJS Vol. 1 Fig. 58 (rock-cut NW confirmed; quarrying sequence inferred)",
    solarHour: 9.9,
  },
  {
    index: 4,
    id: "ms-05-revetment-terrace",
    t: 0.160,
    phase: "construction",
    legacyStageId: "stage-02-construction-begins",
    legacyEpochId: "epoch-construction-begins",
    year: 857,
    year_label_en: "c. 856–859 CE",
    year_label_hi: "लगभग 856–859 ई.",
    title_en: "Battered Revetment Platform & Haulage Ramp",
    title_hi: "पुश्ता चबूतरा निर्माण एवं पाषाण रैंप",
    short_en: "5. Terrace Base",
    short_hi: "5. पुश्ता चबूतरा",
    summary_en: "A massive dry-stone retaining apron extends level courtyard space over the eastern valley drop, joined by an earthen stone-haulage ramp.",
    summary_hi: "पूर्वी ढलान पर भारी शुष्क-पाषाण पुश्ता दीवार व समतल प्रांगण खड़ा किया जाता है तथा पत्थर चढ़ाने का रैंप बनता है।",
    section_en: "Terrace Revetment & Courtyard",
    section_hi: "चबूतरा पुश्ता एवं प्रांगण",
    provenance: "Inferred",
    citation: "Krishna Deva 1968 p. 261; 29 Aug 2026 retaining apron survey",
    solarHour: 10.0,
  },
  {
    index: 5,
    id: "ms-06-plinth-foundations",
    t: 0.205,
    phase: "construction",
    legacyStageId: "stage-02-construction-begins",
    legacyEpochId: "epoch-construction-begins",
    year: 861,
    year_label_en: "c. 860–863 CE",
    year_label_hi: "लगभग 860–863 ई.",
    title_en: "Adhiṣṭhāna & Vedibandha Plinth Mouldings",
    title_hi: "अधिष्ठान एवं वेदिबंध आधार स्तर",
    short_en: "6. Plinth Courses",
    short_hi: "6. अधिष्ठान नींव",
    summary_en: "Precision dry-jointed sandstone courses establish the projecting pañcharatha plinth, moulded khura-kumbha-kalasa bands, and hall floor slab.",
    summary_hi: "शुष्क-जोड़ तराशे गए पाषाण स्तरों से पंचरथ अधिष्ठान, खुर-कुंभ-कलश पट्टियाँ और मंडप तल स्थापित होता है।",
    section_en: "Adhiṣṭhāna Plinth",
    section_hi: "अधिष्ठान नींव",
    provenance: "Inferred",
    citation: "EJS Vol. 1 pp. 93–96; Cunningham 1880 p. 34 (mason marks)",
    solarHour: 10.2,
  },
  {
    index: 6,
    id: "ms-07-walls-pillars",
    t: 0.255,
    phase: "construction",
    legacyStageId: "stage-03-construction-progress",
    legacyEpochId: "epoch-construction-progress",
    year: 867,
    year_label_en: "c. 864–870 CE",
    year_label_hi: "लगभग 864–870 ई.",
    title_en: "Jaṅghā Walls, Porch & Hall Pillars & Balconies",
    title_hi: "जंघा भित्तियाँ, स्तंभ एवं दक्षिणी वातायन",
    short_en: "7. Walls & Pillars",
    short_hi: "7. भित्ति व स्तंभ",
    summary_en: "Carved wall niches, raked kakṣāsana balconies, and richly ornamented ghaṭapallava porch and maṇḍapa columns rise course by course.",
    summary_hi: "रथिका-आलों वाली जंघा दीवारें, कक्षासन वातायन और घटपल्लव अलंकृत मुखमंडप व सभामंडप स्तंभ क्रमशः ऊपर उठते हैं।",
    section_en: "Jaṅghā, Porch & Hall Pillars",
    section_hi: "जंघा एवं मंडप स्तंभ",
    provenance: "Inferred",
    citation: "Krishna Deva 1968 pp. 261–265; v57 photogrammetric pillar register",
    solarHour: 10.3,
  },
  {
    index: 7,
    id: "ms-08-sanctum-doorway",
    t: 0.300,
    phase: "construction",
    legacyStageId: "stage-03-construction-progress",
    legacyEpochId: "epoch-construction-progress",
    year: 872,
    year_label_en: "c. 870–874 CE",
    year_label_hi: "लगभग 870–874 ई.",
    title_en: "Pañcaśākhā Doorways & Rock-Bonded Garbhagṛha",
    title_hi: "पंचशाखा द्वार एवं शैल-संलग्न गर्भगृह",
    short_en: "8. Sanctum Portal",
    short_hi: "8. गर्भगृह द्वार",
    summary_en: "Sculptors seat the ornate pañcaśākhā doorway jambs, Cakreśvarī lalāṭa-bimba lintel, and tie inner ambulatory beams directly into the living cliff.",
    summary_hi: "शिल्पी पंचशाखा द्वार-शाखाएँ, चक्रेश्वरी ललाटबिंब और प्रदक्षिणा पथ की धरनों को सीधे जीवंत चट्टान से जोड़ते हैं।",
    section_en: "Antarāla & Garbhagṛha",
    section_hi: "अंतराल एवं गर्भगृह",
    provenance: "Inferred",
    citation: "Krishna Deva 1968 pp. 262–264; Tiwari EJS Vol. 1 pp. 274–318",
    solarHour: 10.4,
  },
  {
    index: 8,
    id: "ms-09-mandapa-roof",
    t: 0.345,
    phase: "construction",
    legacyStageId: "stage-03-construction-progress",
    legacyEpochId: "epoch-construction-progress",
    year: 878,
    year_label_en: "c. 875–880 CE",
    year_label_hi: "लगभग 875–880 ई.",
    title_en: "Stepped Phāṁsanā Maṇḍapa Roof & Lotus Dome",
    title_hi: "सीढ़ीदार फांसना मंडप छत एवं कमल वितान",
    short_en: "9. Hall Roof",
    short_hi: "9. मंडप छत",
    summary_en: "Corbelled octagonal rings close the central lotus vitāna ceiling while stepped pyramidal phāṁsanā eaves cap the hall and entrance porch.",
    summary_hi: "कदलिका-करण शैली में केंद्रीय अष्टकोणीय कमल वितान और ऊपर सीढ़ीदार फांसना छत की पट्टियाँ स्थापित होती हैं।",
    section_en: "Maṇḍapa & Porch Superstructure",
    section_hi: "मंडप एवं मुखमंडप छत",
    provenance: "Inferred",
    citation: "Krishna Deva 1968 p. 263 (original intact upper phāṁsanā courses inferred)",
    solarHour: 10.5,
  },
  {
    index: 9,
    id: "ms-10-shikhara-rising",
    t: 0.390,
    phase: "construction",
    legacyStageId: "stage-03-construction-progress",
    legacyEpochId: "epoch-construction-progress",
    year: 884,
    year_label_en: "c. 881–886 CE",
    year_label_hi: "लगभग 881–886 ई.",
    title_en: "Rising Navāṇḍaka Śikhara & Tiered Scaffolding",
    title_hi: "उठता नवांडक शिखर एवं बहुमंजिला काष्ठ मचान",
    short_en: "10. Rising Tower",
    short_hi: "10. शिखर निर्माण",
    summary_en: "Behind lashed timber scaffolding and A-frame hoists, curvilinear bhūmi tiers of jāla horseshoe-lattice blocks climb to 14 metres above the terrace.",
    summary_hi: "बहुमंजिला बांस-काष्ठ मचान और उत्तोलक क्रेन की सहायता से गवाक्ष-जाल से अलंकृत वक्ररेखीय शिखर 14 मीटर ऊँचा उठता है।",
    section_en: "Curvilinear Śikhara Core & Lattice",
    section_hi: "नवांडक शिखर",
    provenance: "Illustrative",
    citation: "Krishna Deva 1968 pp. 264–266 (scaffolding & hoisting sequence illustrative)",
    solarHour: 10.6,
  },
  {
    index: 10,
    id: "ms-11-amalaka-crowning",
    t: 0.430,
    phase: "construction",
    legacyStageId: "stage-04-completed-original",
    legacyEpochId: "epoch-completed-original",
    year: 888,
    year_label_en: "c. 887–889 CE",
    year_label_hi: "लगभग 887–889 ई.",
    title_en: "24-Rib Āmalaka Crowning & Scaffold Removal",
    title_hi: "24-धारी आमलक प्रतिष्ठा एवं मचान उतारना",
    short_en: "11. Crowning Finial",
    short_hi: "11. आमलक कलश",
    summary_en: "The monolithic 24-ribbed mahā-āmalaka and kalaśa finial crown the śikhara apex at 16.06 m as masons dismantle the timber scaffolding top-down.",
    summary_hi: "16.06 मीटर ऊँचाई पर 24-धारी महा-आमलक व कलश की प्रतिष्ठा के साथ मचान को ऊपर से नीचे तक उतारा जाता है।",
    section_en: "Śikhara Crown & Finial",
    section_hi: "शिखर शीर्ष एवं आमलक",
    provenance: "Inferred",
    citation: "29 Aug 2026 DJI_0018/0036 intact āmalaka survey; dismantling sequence inferred",
    solarHour: 10.7,
  },
  {
    index: 11,
    id: "ms-12-completed-original",
    t: 0.475,
    phase: "completed",
    legacyStageId: "stage-04-completed-original",
    legacyEpochId: "epoch-completed-original",
    year: 890,
    year_label_en: "c. 890 CE",
    year_label_hi: "लगभग 890 ई.",
    title_en: "Completed Pratihāra Jaina Temple",
    title_hi: "पूर्ण प्रतिहार जैन प्रासाद (नवनिर्मित)",
    short_en: "12. Completed 890",
    short_hi: "12. पूर्ण 890 ई.",
    summary_en: "Standing crisp in freshly dressed golden Malwa sandstone, the completed temple unites rock-cut north sanctuary architecture with high Pratihāra sculpture.",
    summary_hi: "ताजे स्वर्णिम मालवा बलुआ पत्थर में पूर्ण मंदिर उत्तरी शैल-कट वास्तु और उत्कृष्ट प्रतिहार मूर्तिकला का अद्भुत संगम है।",
    section_en: "Complete Prāsāda & Courtyard",
    section_hi: "संपूर्ण मंदिर एवं प्रांगण",
    provenance: "Inferred",
    citation: "Krishna Deva 1968 pp. 260–269; EJS Vol. 1 pp. 93–96 (core documented; upper roof inferred)",
    solarHour: 10.4,
  },
  {
    index: 12,
    id: "ms-13-active-worship",
    t: 0.535,
    phase: "completed",
    legacyStageId: "stage-04-completed-original",
    legacyEpochId: "epoch-vidyadevi",
    year: 975,
    year_label_en: "c. 10th–11th c. CE",
    year_label_hi: "10वीं–11वीं शती ई.",
    title_en: "Active Jaina Sanctuary & Pilgrim Inscriptions",
    title_hi: "सक्रिय जैन तीर्थ एवं यात्री अभिलेख",
    short_en: "13. 10th–11th c.",
    short_hi: "13. सक्रिय तीर्थ",
    summary_en: "Nāgarī Vidyādevī labels (Tārapatī, Vahniśikhā, Himā), pilgrim pranāma records, and a 10th-c. Śāntinātha attest thriving Jaina worship.",
    summary_hi: "विद्यादेवी नागरी लेख (तारापती, वह्निशिखा), यात्री प्रणाम अभिलेख और 10वीं शती के शांतिनाथ सक्रिय जैन पूजा प्रमाणित करते हैं।",
    section_en: "Doorway Jambs & Sanctum Icons",
    section_hi: "द्वार अभिलेख एवं प्रतिमाएँ",
    provenance: "Documented",
    citation: "Cunningham 1880 p. 34; Bhandarkar 1914 pp. 60–63; Tiwari EJS Vol. 1 pp. 274–338",
    solarHour: 10.8,
  },
  {
    index: 13,
    id: "ms-14-early-patina",
    t: 0.595,
    phase: "weathering",
    legacyStageId: "stage-04-completed-original",
    legacyEpochId: "epoch-vidyadevi",
    year: 1250,
    year_label_en: "c. 12th–14th c. CE",
    year_label_hi: "12वीं–14वीं शती ई.",
    title_en: "Early Monsoon Weathering & Damp North Moss",
    title_hi: "आरंभिक मानसूनी क्षरण एवं उत्तरी काई",
    short_en: "14. Early Patina",
    short_hi: "14. आरंभिक क्षरण",
    summary_en: "Centuries of Malwa monsoons begin darkening vertical drip channels and nurturing damp moss along the cliff-shaded north flank and plinth base.",
    summary_hi: "शताब्दियों की मानसूनी वर्षा से चट्टान की छाया वाले उत्तरी भाग और जल-धार रेखाओं पर काई व गहरा पाषाण-क्षरण आरंभ होता है।",
    section_en: "North Cliff Flank & Cornices",
    section_hi: "उत्तरी भित्ति एवं कंगूरे",
    provenance: "Inferred",
    citation: "Patina progression inferred from 29 Aug 2026 moisture/aspect distribution",
    solarHour: 11.4,
  },
  {
    index: 14,
    id: "ms-15-moss-spread-decay",
    t: 0.655,
    phase: "deterioration",
    legacyStageId: "stage-05-deterioration",
    legacyEpochId: "epoch-deterioration",
    year: 1480,
    year_label_en: "c. 14th–16th c. CE",
    year_label_hi: "14वीं–16वीं शती ई.",
    title_en: "Biological Spread & East Porch Roof Failure",
    title_hi: "वनस्पति प्रसार एवं पूर्वी मुखमंडप छत क्षति",
    short_en: "15. Porch Failure",
    short_hi: "15. मुखमंडप क्षति",
    summary_en: "Lichen colonies spread across the upper śikhara while unmortared east porch roof courses loosen and shear at the northeast cornice.",
    summary_hi: "ऊपरी शिखर पर लाइकेन फैलता है और शुष्क-जोड़ पूर्वी मुखमंडप की ऊपरी पट्टियाँ व उत्तर-पूर्वी छज्जा टूटकर गिरने लगते हैं।",
    section_en: "Mukhamandapa Porch Roof",
    section_hi: "मुखमंडप छत",
    provenance: "Inferred",
    citation: "Present-day porch damage verified (DJI_0194/0198); historical failure onset inferred",
    solarHour: 12.6,
  },
  {
    index: 15,
    id: "ms-16-roof-dome-collapse",
    t: 0.715,
    phase: "deterioration",
    legacyStageId: "stage-05-deterioration",
    legacyEpochId: "epoch-deterioration",
    year: 1640,
    year_label_en: "c. 16th–17th c. CE",
    year_label_hi: "16वीं–17वीं शती ई.",
    title_en: "Maṇḍapa Roof Collapse: Dome Hole #1 & Antarāla #2",
    title_hi: "मंडप छत ध्वंस: केंद्रीय गुंबद व अंतराल रिक्ति",
    short_en: "16. Roof Collapse",
    short_hi: "16. मंडप ध्वंस",
    summary_en: "Upper stepped phāṁsanā slabs collapse through the central lotus dome and west antarāla, piling sandstone rubble onto the hall floor while leaving a tilted lintel bridge.",
    summary_hi: "ऊपरी फांसना छत केंद्रीय कमल गुंबद व अंतराल से भीतर धँस जाती है, जिससे मंडप तल पर पत्थरों का मलबा जमा हो जाता है।",
    section_en: "Hall Ceiling Holes #1 & #2",
    section_hi: "मंडप छत रिक्ति #1 व #2",
    provenance: "Documented",
    citation: "Beglar 1878 p. 92; Gwalior AR 1932–33 p. 4; DJI_0142/0224 (collapse documented; date inferred)",
    solarHour: 13.8,
  },
  {
    index: 16,
    id: "ms-17-shikhara-breaches",
    t: 0.775,
    phase: "deterioration",
    legacyStageId: "stage-05-deterioration",
    legacyEpochId: "epoch-deterioration",
    year: 1780,
    year_label_en: "c. 18th c. CE",
    year_label_hi: "लगभग 18वीं शती ई.",
    title_en: "Staggered Śikhara Breaches & Jungle Encroachment",
    title_hi: "शिखर के तीन विदरन एवं सघन जंगल प्रसार",
    short_en: "17. Tower Breach",
    short_hi: "17. शिखर विदरन",
    summary_en: "Dry-stone veneer detaches in staggered zones along the south lower bhadra, east śukanāsa gable, and west spine while root systems invade terrace joints.",
    summary_hi: "दक्षिण भद्र, पूर्व शुकनासा और पश्चिमी शिखर रीढ़ से शुष्क-पाषाण खंड झड़ते हैं तथा झाड़ियाँ प्रांगण पर छा जाती हैं।",
    section_en: "Śikhara West, East & South Breaches",
    section_hi: "शिखर विदरन क्षेत्र",
    provenance: "Documented",
    citation: "DJI_0006/0031/0178 breaches documented; exact chronological order inferred",
    solarHour: 14.8,
  },
  {
    index: 17,
    id: "ms-18-beglar-cunningham",
    t: 0.835,
    phase: "deterioration",
    legacyStageId: "stage-05-deterioration",
    legacyEpochId: "epoch-surveys",
    year: 1875,
    year_label_en: "1871–1880 CE",
    year_label_hi: "1871–1880 ई.",
    title_en: "Beglar's Photographs & Cunningham's Survey",
    title_hi: "बेगलर का छायांकन एवं कनिंघम सर्वेक्षण",
    short_en: "18. 1871–80 Ruin",
    short_hi: "18. 1871–80 सर्वेक्षण",
    summary_en: "J. D. Beglar photographs the jungle-choked, rubble-filled hall (BL 1002/26; Kern P-041005) and A. Cunningham confirms its Jaina identity via inscriptions.",
    summary_hi: "जे. डी. बेगलर झाड़ियों व मलबे से ढँके मंदिर का प्रथम चित्र लेते हैं और कनिंघम अभिलेखों से इसे जैन मंदिर सिद्ध करते हैं।",
    section_en: "Full Overgrown Monument",
    section_hi: "जंगल-आच्छादित स्मारक",
    provenance: "Documented",
    citation: "Beglar 1878 pp. 90–93; Cunningham 1880 p. 34; Leiden P-041005",
    solarHour: 15.2,
  },
  {
    index: 18,
    id: "ms-19-garde-rescue",
    t: 0.892,
    phase: "restoration",
    legacyStageId: "stage-06-present-day",
    legacyEpochId: "epoch-gwalior",
    year: 1935,
    year_label_en: "1932–1936 CE",
    year_label_hi: "1932–1936 ई.",
    title_en: "M. B. Garde's Gwalior State Structural Rescue",
    title_hi: "एम. बी. गर्दे (ग्वालियर राज्य) संरक्षण अभियान",
    short_en: "19. 1932–36 Rescue",
    short_hi: "19. 1932–36 संरक्षण",
    summary_en: "Jungle and fallen debris are cleared, cracked architraves propped on screw-jacks, two coursed ashlar piers erected inside the hall, and iron rails inserted at the shrine door.",
    summary_hi: "जंगल व मलबा हटाकर स्क्रू-जैक से धरनों को संभाला गया, मंडप में दो अशलर खंभे बनाए गए और गर्भगृह द्वार पर लोहे की रेलें लगाई गईं।",
    section_en: "Interior 1934–36 Piers & Iron Rails",
    section_hi: "1934–36 अशलर स्तंभ एवं लोह छड़ें",
    provenance: "Documented",
    citation: "Gwalior State AR 1932–35 pp. 4–5 & 1935–36 para 10(d); DJI_0254/0240",
    solarHour: 11.2,
  },
  {
    index: 19,
    id: "ms-20-asi-conservation",
    t: 0.948,
    phase: "restoration",
    legacyStageId: "stage-06-present-day",
    legacyEpochId: "epoch-asi-cpm",
    year: 1992,
    year_label_en: "1968–1993 CE",
    year_label_hi: "1968–1993 ई.",
    title_en: "ASI CPM #177: 5 m Retaining Wall, Steps & Railings",
    title_hi: "ASI संरक्षण: 5 मी. पुश्ता दीवार, 38 सीढ़ियाँ व रेलिंग",
    short_en: "20. 1968–93 ASI",
    short_hi: "20. 1968–93 ASI",
    summary_en: "ASI consolidates the 5 m eastern battered retaining wall (1968–73), realigns the 38-step northeast stairway with concrete pitching (1990–92), and adds GI safety railings (1992–93).",
    summary_hi: "ASI ने 5 मी. पूर्वी पुश्ता दीवार सुदृढ़ की (1968–73), 38-पग उत्तर-पूर्वी सीढ़ियाँ पक्की कीं और जीआई सुरक्षा रेलिंग लगाई।",
    section_en: "Retaining Wall, NE Stairway & GI Railings",
    section_hi: "पुश्ता दीवार, सीढ़ियाँ एवं जीआई रेलिंग",
    provenance: "Documented",
    citation: "ASI CPM List p. 54 (#177 / N-MP-283); IAR 1968–69, 1972–73, 1990–93",
    solarHour: 10.5,
  },
  {
    index: 20,
    id: "ms-21-present-2026",
    t: 1.0,
    phase: "present",
    legacyStageId: "stage-06-present-day",
    legacyEpochId: "epoch-2026-present",
    year: 2026,
    year_label_en: "2026 CE · Present Day",
    year_label_hi: "2026 ई. · वर्तमान स्थिति",
    title_en: "Present-Day 1:1 Surveyed Monument (Gyaraspur)",
    title_hi: "वर्तमान 1:1 सर्वेक्षित स्मारक (ग्यारसपुर)",
    short_en: "21. Present 2026",
    short_hi: "21. वर्तमान 2026",
    summary_en: "Direct 1:1 match to the 29 Aug 2026 survey (359 photos, 24 4K videos, 50 SRTs): weathered sandstone, open roof holes, 3 śikhara breaches, 1934–36 piers, locked white portal grille, and lush Vindhyan ridge.",
    summary_hi: "29 अगस्त 2026 सर्वेक्षण पर आधारित 1:1 वर्तमान स्थिति: क्षरित बलुआ पत्थर, खुली छत रिक्तियाँ, 3 शिखर विदरन, 1934–36 खंभे, पूर्वी जाली द्वार और विंध्यन पहाड़ी।",
    section_en: "Full 1:1 Surveyed Monument & Hilltop",
    section_hi: "संपूर्ण 1:1 सर्वेक्षित स्मारक",
    provenance: "Documented",
    citation: "29 Aug 2026 Survey (359 JPG · 24 MP4 · 50 SRT · 23.6588°N, 78.1137°E); v57 Audit",
    solarHour: 10.2,
  },
];

/**
 * Staggered fine-grained localized events (biological growth, erosion, structural collapse,
 * and conservation milestones) each operating on its own independent [tStart, tEnd] interval.
 */
export const LOCALIZED_EVENTS = [
  {
    id: "ev-quarry-cut",
    category: "construction",
    tStart: 0.085,
    tEnd: 0.145,
    title_en: "Living Vindhyan cliff wedged back to carve sanctum shelf",
    title_hi: "गर्भगृह हेतु विंध्यन चट्टान की तराश",
    provenance: "Inferred",
  },
  {
    id: "ev-plinth-seating",
    category: "construction",
    tStart: 0.180,
    tEnd: 0.235,
    title_en: "Dry-jointed adhiṣṭhāna sandstone courses seated on terrace",
    title_hi: "अधिष्ठान पाषाण स्तरों की शुष्क-जोड़ स्थापना",
    provenance: "Inferred",
  },
  {
    id: "ev-pillars-erected",
    category: "construction",
    tStart: 0.235,
    tEnd: 0.295,
    title_en: "Carved porch & hall ghaṭapallava columns raised beneath beams",
    title_hi: "अलंकृत मुखमंडप व सभामंडप स्तंभों की स्थापना",
    provenance: "Inferred",
  },
  {
    id: "ev-shikhara-courses",
    category: "construction",
    tStart: 0.355,
    tEnd: 0.422,
    title_en: "Navāṇḍaka śikhara tiers lifted via timber hoist & scaffolding",
    title_hi: "काष्ठ मचान व उत्तोलक से नवांडक शिखर निर्माण",
    provenance: "Illustrative",
  },
  {
    id: "ev-scaffold-dismantle",
    category: "construction",
    tStart: 0.415,
    tEnd: 0.452,
    title_en: "Timber scaffolding & haulage ramp cleared to reveal finished temple",
    title_hi: "मचान व रैंप हटाकर पूर्ण मंदिर का अनावरण",
    provenance: "Illustrative",
  },
  {
    id: "ev-bio-north-moss",
    category: "biological",
    tStart: 0.545,
    tEnd: 0.720,
    title_en: "Damp moss colonizes shaded north cliff wall & Rock33 overhang first",
    title_hi: "उत्तरी छायादार चट्टान-भित्ति पर सर्वप्रथम काई का प्रसार",
    provenance: "Inferred",
  },
  {
    id: "ev-bio-monsoon-streaks",
    category: "weathering",
    tStart: 0.575,
    tEnd: 0.790,
    title_en: "Vertical monsoon rainwater channels stain exposed sandstone",
    title_hi: "मानसूनी वर्षा-धाराओं से बलुआ पत्थर पर ऊर्ध्वाधर काले चिह्न",
    provenance: "Inferred",
  },
  {
    id: "ev-bio-upper-lichen",
    category: "biological",
    tStart: 0.625,
    tEnd: 0.840,
    title_en: "Pale sage crustose lichen spreads over high śikhara ribs & āmalaka",
    title_hi: "ऊपरी शिखर और आमलक पर हल्के हरे लाइकेन का प्रसार",
    provenance: "Inferred",
  },
  {
    id: "ev-dmg-porch-roof",
    category: "deterioration",
    tStart: 0.645,
    tEnd: 0.682,
    title_en: "East porch upper roof courses detach & NE cornice shears",
    title_hi: "पूर्वी मुखमंडप की ऊपरी छत व उत्तर-पूर्वी कंगूरा क्षतिग्रस्त",
    provenance: "Documented",
  },
  {
    id: "ev-dmg-dome-hole1",
    category: "deterioration",
    tStart: 0.685,
    tEnd: 0.722,
    title_en: "Central maṇḍapa lotus dome collapses (Roof Hole #1) into hall",
    title_hi: "केंद्रीय मंडप कमल गुंबद (छत रिक्ति #1) भीतर ध्वस्त",
    provenance: "Documented",
  },
  {
    id: "ev-dmg-antarala-hole2",
    category: "deterioration",
    tStart: 0.724,
    tEnd: 0.758,
    title_en: "West antarāla roof fails (Hole #2) & ceiling lintels slump diagonally",
    title_hi: "अंतराल छत (रिक्ति #2) धँसी और सरदल तिरछे झुके",
    provenance: "Documented",
  },
  {
    id: "ev-dmg-south-bhadra",
    category: "deterioration",
    tStart: 0.750,
    tEnd: 0.782,
    title_en: "South lower śikhara bhadra masonry detaches above balcony v430",
    title_hi: "दक्षिण निचले शिखर भद्र से पाषाण खंड झड़े",
    provenance: "Documented",
  },
  {
    id: "ev-dmg-east-sukanasa",
    category: "deterioration",
    tStart: 0.772,
    tEnd: 0.805,
    title_en: "East śukanāsa gable collapses leaving open tower chamber cavity",
    title_hi: "पूर्वी शुकनासा ध्वस्त होकर शिखर कक्ष खुला",
    provenance: "Documented",
  },
  {
    id: "ev-dmg-west-shikhara",
    category: "deterioration",
    tStart: 0.796,
    tEnd: 0.830,
    title_en: "West śikhara vertical dry-stone veneer strips up to grīvā neck",
    title_hi: "पश्चिमी शिखर की ऊर्ध्वाधर पाषाण परत ग्रीवा तक झड़ी",
    provenance: "Documented",
  },
  {
    id: "ev-rst-1932-clearance",
    category: "restoration",
    tStart: 0.855,
    tEnd: 0.882,
    title_en: "1932–34: M. B. Garde clears choking jungle & collapsed hall rubble",
    title_hi: "1932–34: एम. बी. गर्दे द्वारा जंगल व मंडप मलबे की सफ़ाई",
    provenance: "Documented",
  },
  {
    id: "ev-rst-1934-piers-rails",
    category: "restoration",
    tStart: 0.875,
    tEnd: 0.915,
    title_en: "1934–36: Two coursed ashlar piers & sanctum iron lintel rails installed",
    title_hi: "1934–36: दो अशलर स्तंभ और गर्भगृह द्वार पर लोहे की रेलें स्थापित",
    provenance: "Documented",
  },
  {
    id: "ev-rst-1968-retaining-wall",
    category: "restoration",
    tStart: 0.920,
    tEnd: 0.948,
    title_en: "1968–73: ASI rebuilds 5 m eastern dry-stone retaining apron",
    title_hi: "1968–73: ASI द्वारा 5 मी. पूर्वी पुश्ता दीवार का सुदृढ़ीकरण",
    provenance: "Documented",
  },
  {
    id: "ev-rst-1990-stairs-gi",
    category: "restoration",
    tStart: 0.950,
    tEnd: 0.978,
    title_en: "1990–93: 38-step NE stairway pitched & 3-rail GI safety railings erected",
    title_hi: "1990–93: 38-पग सीढ़ियों की पिचिंग व 3-रेल जीआई रेलिंग स्थापना",
    provenance: "Documented",
  },
  {
    id: "ev-rst-2026-grille",
    category: "restoration",
    tStart: 0.978,
    tEnd: 0.996,
    title_en: "Present-Day: Off-white East portal grille, ASI plaque & stone numbering",
    title_hi: "वर्तमान: पूर्वी श्वेत जाली द्वार, ASI पट्टिका व पाषाण क्रमांकन",
    provenance: "Documented",
  },
];

// Forest & ecological density curves across the 1,176+ year span
const FOREST_DENSITY_CURVE = [
  [0.0, 1.0],
  [0.045, 0.96],
  [0.085, 0.42],
  [0.16, 0.34],
  [0.44, 0.42],
  [0.54, 0.50],
  [0.72, 0.88],
  [0.84, 1.0],
  [0.885, 0.56],
  [0.95, 0.62],
  [1.0, 0.68],
];

const YEAR_ANCHORS = [
  [0.0, -1000],
  [0.035, -250],
  [0.070, 850],
  [0.115, 853],
  [0.160, 857],
  [0.205, 861],
  [0.255, 867],
  [0.300, 872],
  [0.345, 878],
  [0.390, 884],
  [0.430, 888],
  [0.475, 890],
  [0.535, 975],
  [0.595, 1250],
  [0.655, 1480],
  [0.715, 1640],
  [0.775, 1780],
  [0.835, 1875],
  [0.892, 1935],
  [0.948, 1992],
  [1.0, 2026],
];

function normalizeProvenance(raw) {
  const s = String(raw || "").toLowerCase();
  if (s.includes("doc") || s.includes("verif") || s.includes("confirm")) return "Documented";
  if (s.includes("illus") || s.includes("hypothet") || s.includes("staging")) return "Illustrative";
  return "Inferred";
}

export class ContinuousTimelineEngine {
  constructor(spec = null) {
    this.t = 1.0; // Start at present-day 2026 1:1 survey condition
    this.playing = false;
    this.speed = 1.0;
    this.direction = 1; // 1 forward | -1 reverse
    this.totalDurationSec = 90.0; // Interactive journey at 1x. The film has its own clock.

    this.layers = {
      originalArchitecture: true,
      deterioration: true,
      asiRestoration: true,
      constructionStaging: true,
      vegetation: true,
      vegetationScale: 1,
    };

    this.milestones = DEFAULT_MILESTONES_21.map((m) => ({ ...m }));
    this.localizedEvents = LOCALIZED_EVENTS.map((e) => ({ ...e }));
    this._yearAnchors = YEAR_ANCHORS.slice();
    this._solarAnchors = this.milestones.map((m) => [m.t, Number.isFinite(Number(m.solarHour)) ? Number(m.solarHour) : 10.4]);
    this._lastMilestoneIndex = this.milestones.length - 1;
    this._lastTriggeredEventId = null;

    if (spec) this.loadSpec(spec);
  }

  /**
   * Dynamically adopts survey-analyst's continuous-timeline-21-spec.json while guaranteeing
   * all required fields, bilingual labels, and strict 3-category provenance badges.
   */
  loadSpec(spec) {
    if (!spec || typeof spec !== "object") return false;
    const rawMs = Array.isArray(spec.milestones)
      ? spec.milestones
      : Array.isArray(spec.stages)
      ? spec.stages
      : null;

    if (rawMs && rawMs.length >= 10) {
      this.milestones = rawMs
        .map((m, idx) => {
          const fallback = DEFAULT_MILESTONES_21[Math.min(idx, DEFAULT_MILESTONES_21.length - 1)];
          const tVal = Number.isFinite(Number(m.t))
            ? clamp01(Number(m.t))
            : Number.isFinite(Number(m.t_norm))
            ? clamp01(Number(m.t_norm))
            : idx / Math.max(1, rawMs.length - 1);
          const yearVal = Number.isFinite(Number(m.year)) ? Number(m.year) : fallback.year;
          return {
            index: idx,
            id: m.id || fallback.id || `ms-${String(idx + 1).padStart(2, "0")}`,
            t: tVal,
            phase: m.phase || fallback.phase,
            legacyStageId: m.legacyStageId || m.stageId || fallback.legacyStageId,
            legacyEpochId: m.legacyEpochId || m.epochId || fallback.legacyEpochId,
            year: yearVal,
            year_label_en: m.year_label_en || m.period_en || m.year_label || fallback.year_label_en,
            year_label_hi: m.year_label_hi || m.period_hi || fallback.year_label_hi,
            title_en: m.title_en || m.label_en || m.title || fallback.title_en,
            title_hi: m.title_hi || m.label_hi || fallback.title_hi,
            short_en: m.short_en || m.short_label_en || `${idx + 1}. ${(m.title_en || m.title || "").slice(0, 14)}`,
            short_hi: m.short_hi || m.short_label_hi || fallback.short_hi,
            summary_en: m.summary_en || m.summary || fallback.summary_en,
            summary_hi: m.summary_hi || fallback.summary_hi,
            section_en: m.section_en || m.affected_section_en || m.section || fallback.section_en,
            section_hi: m.section_hi || m.affected_section_hi || fallback.section_hi,
            provenance: normalizeProvenance(m.provenance || m.provenance_category || fallback.provenance),
            citation: m.citation || m.source_citation || fallback.citation,
            photoIds: Array.isArray(m.photoIds) ? m.photoIds : Array.isArray(m.evidence_photos) ? m.evidence_photos : [],
            solarHour: Number.isFinite(Number(m.solarHour)) ? Number(m.solarHour) : fallback.solarHour,
          };
        })
        .sort((a, b) => a.t - b.t)
        .map((m, i) => ({ ...m, index: i }));

      this._yearAnchors = this.milestones.map((m) => [m.t, m.year]);
      this._solarAnchors = this.milestones.map((m) => [m.t, Number.isFinite(Number(m.solarHour)) ? Number(m.solarHour) : 10.4]);
    }

    const rawEv = Array.isArray(spec.localized_events)
      ? spec.localized_events
      : Array.isArray(spec.localizedEvents)
      ? spec.localizedEvents
      : Array.isArray(spec.events)
      ? spec.events
      : null;
    if (rawEv && rawEv.length > 0) {
      this.localizedEvents = rawEv.map((e, i) => ({
        id: e.id || `ev-${i + 1}`,
        category: e.category || e.track || "event",
        tStart: clamp01(Number(e.tStart ?? e.t_start ?? e.t ?? 0)),
        tEnd: clamp01(Number(e.tEnd ?? e.t_end ?? ((e.t ?? 0) + 0.04))),
        title_en: e.title_en || e.label_en || e.title || e.description_en || `Historical event ${i + 1}`,
        title_hi: e.title_hi || e.label_hi || e.title_en || e.title || "",
        description_en: e.description_en || e.summary_en || e.title_en || "",
        description_hi: e.description_hi || e.summary_hi || e.title_hi || "",
        provenance: normalizeProvenance(e.provenance || e.provenance_category || "Inferred"),
        citation: e.citation || "",
      }));
    }
    return true;
  }

  setLayers(partial = {}) {
    if (partial.originalArchitecture !== undefined) this.layers.originalArchitecture = Boolean(partial.originalArchitecture);
    if (partial.deterioration !== undefined) this.layers.deterioration = Boolean(partial.deterioration);
    if (partial.asiRestoration !== undefined) this.layers.asiRestoration = Boolean(partial.asiRestoration);
    if (partial.constructionStaging !== undefined) this.layers.constructionStaging = Boolean(partial.constructionStaging);
    if (Number.isFinite(partial.vegetationScale)) this.layers.vegetationScale=clamp01(partial.vegetationScale);
    if (partial.vegetation !== undefined) this.layers.vegetation = Boolean(partial.vegetation);
    return { ...this.layers };
  }

  setT(t) {
    this.t = clamp01(Number.isFinite(Number(t)) ? Number(t) : this.t);
    return this.evaluate(this.t);
  }

  setPlayback({ playing, speed, direction } = {}) {
    if (playing !== undefined) this.playing = Boolean(playing);
    if (speed !== undefined) {
      const s = Number(speed);
      if (Number.isFinite(s) && s > 0) this.speed = Math.max(0.1, Math.min(8.0, s));
    }
    if (direction !== undefined) {
      this.direction = Number(direction) < 0 ? -1 : 1;
    }
    return { playing: this.playing, speed: this.speed, direction: this.direction };
  }

  advance(dtSec) {
    if (!this.playing || dtSec <= 0) return null;
    const deltaT = (dtSec / this.totalDurationSec) * this.speed * this.direction;
    let nextT = this.t + deltaT;
    let reachedEnd = false;
    if (nextT >= 1.0) {
      nextT = 1.0;
      this.playing = false;
      reachedEnd = true;
    } else if (nextT <= 0.0) {
      nextT = 0.0;
      this.playing = false;
      reachedEnd = true;
    }
    this.t = nextT;
    const snap = this.evaluate(this.t);
    snap.reachedEnd = reachedEnd;
    return snap;
  }

  /**
   * Maps legacy v13 epoch/stage IDs onto the canonical continuous t ∈ [0, 1] scale.
   */
  resolveTForLegacyEpoch(epochOrId) {
    const id = typeof epochOrId === "string" ? epochOrId : epochOrId?.id || epochOrId?.stageId || "";
    const map = {
      "epoch-geology": 0.0,
      "stage-01-preconstruction": 0.0,
      "epoch-buddhist": 0.035,
      "epoch-construction-begins": 0.16,
      "stage-02-construction-begins": 0.16,
      "epoch-construction-progress": 0.345,
      "stage-03-construction-progress": 0.345,
      "epoch-completed-original": 0.475,
      "stage-04-completed-original": 0.475,
      "epoch-vidyadevi": 0.535,
      "epoch-deterioration": 0.745,
      "stage-05-deterioration": 0.745,
      "epoch-surveys": 0.835,
      "epoch-gwalior": 0.892,
      "epoch-asi-cpm": 0.948,
      "epoch-2026-present": 1.0,
      "stage-06-present-day": 1.0,
    };
    if (id in map) return map[id];
    const ms = this.milestones.find((m) => m.id === id || m.legacyEpochId === id || m.legacyStageId === id);
    if (ms) return ms.t;
    return 1.0;
  }

  findMilestoneAt(t) {
    const ms = this.milestones;
    let idx = 0;
    for (let i = 0; i < ms.length; i++) {
      if (t + 1e-4 >= ms[i].t) idx = i;
      else break;
    }
    const nextIdx = Math.min(ms.length - 1, idx + 1);
    return { milestone: ms[idx], index: idx, nextMilestone: ms[nextIdx] };
  }

  /**
   * Pure deterministic evaluation of ALL 9 simulation tracks at any t ∈ [0, 1].
   * Safe to invoke twice per frame during Same-Camera Split-Screen Comparison!
   */
  evaluate(tInput = this.t, layerOverrides = null) {
    const t = clamp01(Number(tInput));
    const layers = layerOverrides ? { ...this.layers, ...layerOverrides } : this.layers;
    const detScale = layers.deterioration ? 1.0 : 0.0;
    const rstScale = layers.asiRestoration ? 1.0 : 0.0;

    const { milestone, index: milestoneIndex, nextMilestone } = this.findMilestoneAt(t);

    // Track 1: Architectural construction overall envelope (0 before t=0.07, 1.0 by t=0.44)
    const quarryCutProgress = smoothstep(0.072, 0.140, t);
    const buildProgress = smoothstep(0.090, 0.435, t);
    const buildActive = t >= 0.065 && t <= 0.452 ? 1.0 : 0.0;
    // Global architectural build frontier height in meters (-2.5m terrace base -> 16.5m kalasa apex)
    const buildHeightMeters = lerp(-2.5, 16.8, smoothstep(0.095, 0.435, t));

    // Track 2: Construction staging envelope (scaffolding, ramps, quarry stacks)
    const stagingIn = smoothstep(0.062, 0.115, t);
    const stagingOut = 1.0 - smoothstep(0.415, 0.452, t);
    const stagingPresence = layers.constructionStaging ? stagingIn * stagingOut : 0.0;

    // Track 3: Gradual surface weathering, monsoon dampness & micro-erosion (non-linear centuries curve)
    const rawWeathering = smoothstep(0.495, 0.835, t) * 0.90;
    // Conservation cleaning (1932–93) lifts only heavy black soot slightly, keeping authentic weathered stone
    const cleaningMask = smoothstep(0.855, 0.935, t) * 0.46 * rstScale;
    const weathering = clamp01((rawWeathering - cleaningMask * 0.14) * detScale);
    const erosionMicro = clamp01(smoothstep(0.51, 0.85, t) * 0.86 * detScale);
    const wetness = clamp01(
      (smoothstep(0.535, 0.800, t) * 0.42 - smoothstep(0.855, 0.935, t) * 0.14 * rstScale) * detScale
    );

    // Track 3b: Phase 7 Monsoon Showers (3 C1-smooth overlapping cloudburst pulses mirroring Stage 4 weathering_curves.json)
    const showerBell = (tVal, a, b, peak) => {
      if (tVal <= a || tVal >= b) return 0.0;
      const u = (tVal - a) / Math.max(1e-5, b - a);
      return (0.5 - 0.5 * Math.cos(u * Math.PI * 2.0)) * peak;
    };
    const monsoonRain = clamp01(
      (showerBell(t, 0.625, 0.725, 0.72) +
        showerBell(t, 0.695, 0.795, 0.86) +
        showerBell(t, 0.760, 0.852, 0.76)) *
        detScale
    );

    // Track 4: Spatially localized, staggered biological growth channels (NEVER uniform!)
    // - Damp north cliff-side moss starts earliest (~t=0.53)
    const bioNorthDamp = clamp01(
      (smoothstep(0.530, 0.780, t) * 0.88 - smoothstep(0.855, 0.895, t) * 0.24 * rstScale) * detScale
    );
    // - Plinth base splash & mineral efflorescence (~t=0.55)
    const bioBaseSplash = clamp01(
      (smoothstep(0.550, 0.785, t) * 0.82 - smoothstep(0.855, 0.900, t) * 0.18 * rstScale) * detScale
    );
    // - Vertical monsoon rainwater streaks (~t=0.56)
    const bioMonsoonAlgae = clamp01(
      (smoothstep(0.565, 0.810, t) * 0.92 - smoothstep(0.860, 0.910, t) * 0.12 * rstScale) * detScale
    );
    // - Horizontal balcony/cornice/roof-rim crevice moss mats (~t=0.61)
    const bioLedgeCrevice = clamp01(
      (smoothstep(0.605, 0.835, t) * 0.92 - smoothstep(0.855, 0.895, t) * 0.34 * rstScale) * detScale
    );
    // - High shikhara & amalaka pale sage crustose lichen (~t=0.63; largely untouched by 1932 ground clearance!)
    const bioLichenUpper = clamp01(smoothstep(0.625, 0.860, t) * 0.84 * detScale);
    const mossEnvelope = clamp01(
      (bioNorthDamp * 0.34 + bioLedgeCrevice * 0.36 + bioLichenUpper * 0.30)
    );
    const streakAmount = clamp01(bioMonsoonAlgae * 0.88);

    // Track 5: Independent staggered structural failure & physically resting rubble channels
    const dmgEastPorch = smoothstep(0.645, 0.682, t) * detScale;
    const dmgHole1Dome = smoothstep(0.685, 0.722, t) * detScale;
    const dmgHole2Antarala = smoothstep(0.724, 0.758, t) * detScale;
    const dmgSouthBhadra = smoothstep(0.750, 0.782, t) * detScale;
    const dmgEastSukanasa = smoothstep(0.772, 0.805, t) * detScale;
    const dmgWestShikhara = smoothstep(0.796, 0.830, t) * detScale;
    const damageProgress =
      (dmgEastPorch + dmgHole1Dome + dmgHole2Antarala + dmgSouthBhadra + dmgEastSukanasa + dmgWestShikhara) / 6.0;

    // Rubble rises in sync with localized collapses and is cleared by M. B. Garde in 1932–34!
    const rubbleClearance = 1.0 - smoothstep(0.855, 0.886, t) * rstScale;
    const rubbleAmount = clamp01(smoothstep(0.655, 0.820, t) * detScale * rubbleClearance);

    // Jungle creeper overgrowth peaks at Beglar 1871–80 and clears in 1932–34
    const jungleOvergrowth = clamp01(
      smoothstep(0.635, 0.835, t) * detScale * (1.0 - smoothstep(0.852, 0.888, t) * rstScale)
    );

    // Track 6: Gradual documented Gwalior (1932–36) & ASI (1968–2026) restoration
    const rstScrewJacks = smoothstep(0.862, 0.880, t) * (1.0 - smoothstep(0.900, 0.916, t)) * rstScale;
    const rstPier1 = smoothstep(0.875, 0.898, t) * rstScale;
    const rstPier2AndRails = smoothstep(0.892, 0.914, t) * rstScale;
    const rstRetainingWall = smoothstep(0.920, 0.948, t) * rstScale;
    const rstNeStairsAndGi = smoothstep(0.950, 0.978, t) * rstScale;
    const rstPortalGrille = smoothstep(0.978, 0.996, t) * rstScale;
    const restorationProgress = clamp01(smoothstep(0.855, 0.996, t) * rstScale);

    // Track 7: Historical environment & forest-density evolution
    const forestDensity = layers.vegetation ? clamp01(sampleCurve(FOREST_DENSITY_CURVE, t, true)) : 0.0;
    const forestTone = clamp01(0.45 + jungleOvergrowth * 0.45 + smoothstep(0.92, 1.0, t) * 0.25);

    // Track 8: Atmospheric & solar progression (smooth piecewise-linear interpolation across milestones)
    const solarHour = sampleCurve(this._solarAnchors, t, false);
    const hazeDensity = lerp(0.00046, 0.00074, jungleOvergrowth * 0.65 + (1.0 - buildProgress) * 0.25);
    const windStrength = lerp(0.30, 0.56, jungleOvergrowth * 0.65 + (1.0 - smoothstep(0.05, 0.11, t)) * 0.35);

    // Active localized events at this exact t
    const activeEvents = this.localizedEvents.filter((ev) => t >= ev.tStart && t <= ev.tEnd);

    // Approximate continuous calendar year
    const approxYear = Math.round(sampleCurve(this._yearAnchors, t, false));
    const yearLabelEn = milestone.year_label_en || (approxYear < 0 ? `${Math.abs(approxYear)} BCE` : `${approxYear} CE`);
    const yearLabelHi = milestone.year_label_hi || (approxYear < 0 ? `${Math.abs(approxYear)} ई.पू.` : `${approxYear} ई.`);

    // Map to nearest legacy stage ID for fallback v13 compatibility
    let legacyStageId = "stage-06-present-day";
    if (t < 0.068) legacyStageId = "stage-01-preconstruction";
    else if (t < 0.228) legacyStageId = "stage-02-construction-begins";
    else if (t < 0.415) legacyStageId = "stage-03-construction-progress";
    else if (t < 0.635 || !layers.deterioration) legacyStageId = "stage-04-completed-original";
    else if (t < 0.855 || !layers.asiRestoration) legacyStageId = "stage-05-deterioration";

    return {
      t,
      year: approxYear,
      yearLabel_en: yearLabelEn,
      yearLabel_hi: yearLabelHi,
      milestoneIndex,
      activeMilestoneId: milestone.id,
      milestone,
      nextMilestone,
      phase: milestone.phase,
      provenance: milestone.provenance,
      legacyStageId,
      activeEvents,
      layers: { ...layers },
      playing: this.playing,
      speed: this.speed,
      direction: this.direction,
      tracks: {
        quarryCutProgress,
        buildProgress,
        buildActive,
        buildHeightMeters,
        stagingPresence,
        weathering,
        wetness,
        monsoonRain,
        erosionMicro,
        moss: mossEnvelope,
        streak: streakAmount,
        bioNorthDamp,
        bioLedgeCrevice,
        bioLichenUpper,
        bioBaseSplash,
        bioMonsoonAlgae,
        cleaningMask,
        damageProgress,
        dmgEastPorch,
        dmgHole1Dome,
        dmgHole2Antarala,
        dmgSouthBhadra,
        dmgEastSukanasa,
        dmgWestShikhara,
        rubbleAmount,
        jungleOvergrowth,
        restorationProgress,
        rstScrewJacks,
        rstPier1,
        rstPier2AndRails,
        rstRetainingWall,
        rstNeStairsAndGi,
        rstPortalGrille,
        forestDensity,
        forestTone,
        solarHour,
        hazeDensity,
        windStrength,
      },
    };
  }

  /**
   * Computes deterministic visibility and course-stepped shader clip parameters
   * for any persistent architectural component in timeline-v2/architecture/manifest.json.
   */
  evaluateComponentState(compSpec, snapshot, bakedFalls=false) {
    const t = snapshot.t;
    const layers = snapshot.layers;
    const layer = String(compSpec.layer || "original").toLowerCase();

    const hiddenState = () => ({
      visible: false,
      clipMax: 9999.0,
      clipMin: -9999.0,
      axisCode: 0.0,
      courseHeight: Number(compSpec.courseHeight || 0.28),
      frontier: 0.0,
      detachClipMax: 9999.0,
      detachFrontier: 0.0,
      offsetX: 0.0,
      offsetY: 0.0,
      offsetZ: 0.0,
      rotX: 0.0,
      rotZ: 0.0,
      fadeAlpha: 0.0,
    });

    const compId = String(compSpec.id || "");
    // Baked fragments stay in place until the conservation clearance.
    if(bakedFalls && layers.originalArchitecture && compId.startsWith("deter-rubble-"))return hiddenState();
    // Global layer toggles
    if (layer === "original" && !layers.originalArchitecture) {
      return hiddenState();
    }
    if (layer === "construction" && !layers.constructionStaging) {
      return hiddenState();
    }
    if ((layer === "deterioration" || layer === "rubble" || layer === "flora_overgrowth") && !layers.deterioration) {
      return hiddenState();
    }
    if (layer === "restoration" && !layers.asiRestoration) {
      return hiddenState();
    }

    const b = Array.isArray(compSpec.bounds) && compSpec.bounds.length >= 6
      ? compSpec.bounds
      : [-12, -4, -10, 24, 17, 12];

    const buildRange = Array.isArray(compSpec.buildRange)
      ? compSpec.buildRange
      : Array.isArray(compSpec.restoreRange)
      ? compSpec.restoreRange
      : [0.0, 0.0];
    const [b0, b1] = buildRange;

    // Not yet built
    if (t < b0 - 1e-4) {
      return hiddenState();
    }

    // Check retireRange (e.g. scaffolding dismantled, rubble/jungle cleared by M.B. Garde,
    // medieval revetment/paving superseded by 1968-73 ASI consolidated wall, screw-jacks replaced by piers)
    const retireRange = Array.isArray(compSpec.retireRange) ? compSpec.retireRange : null;
    const applyRetire =
      retireRange &&
      (layer === "construction" ||
        (layer === "original" && layers.asiRestoration) ||
        (layer === "rubble" && layers.asiRestoration) ||
        (layer === "flora_overgrowth" && layers.asiRestoration) ||
        (layer === "restoration" && retireRange[0] > 0.88));

    if (applyRetire && t > retireRange[1] + 1e-4) {
      return hiddenState();
    }

    // Check detachRange (staggered localized structural collapse — suppressed if Deterioration layer is OFF!)
    const detachRange = layers.deterioration && Array.isArray(compSpec.detachRange) ? compSpec.detachRange : null;
    if (detachRange && t > detachRange[1] + 1e-4) {
      return hiddenState();
    }

    const axisStr = String(compSpec.buildAxis || "y").toLowerCase();
    const axisCode = axisStr === "x" ? 1.0 : axisStr === "z" ? 2.0 : 0.0;
    const minCoord = axisCode === 1.0 ? b[0] : axisCode === 2.0 ? b[2] : b[1];
    const maxCoord = axisCode === 1.0 ? b[3] : axisCode === 2.0 ? b[5] : b[4];
    const courseHeight = Number(compSpec.courseHeight || 0.28);

    let clipMax = 9999.0;
    let clipMin = -9999.0;
    let frontier = 0.0;
    let detachClipMax = 9999.0;
    let detachFrontier = 0.0;
    let offsetX = 0.0;
    let offsetY = 0.0;
    let offsetZ = 0.0;
    let rotX = 0.0;
    let rotZ = 0.0;
    let fadeAlpha = 1.0;


    const compHash = deterministicHash01(compId);

    // 1. Rising course-stepped construction across [b0, b1]
    if (b1 > b0 + 1e-5 && t < b1) {
      const uRaw = clamp01((t - b0) / (b1 - b0));
      const u = uRaw * uRaw * (3 - 2 * uRaw);
      if (axisStr !== "discrete" && axisStr !== "none") {
        clipMax = lerp(minCoord - courseHeight * 0.15, maxCoord + courseHeight * 0.45, u);
        frontier = Math.sin(u * Math.PI);
        fadeAlpha *= smoothstep(0.0, 0.14, uRaw);
      } else {
        fadeAlpha *= u;
      }
    }

    // 2. Top-down retirement (scaffolding dismantling, rubble removal, jungle clearing, superseded terrace)
    if (applyRetire && t >= retireRange[0] && t <= retireRange[1]) {
      const rSpan = Math.max(1e-5, retireRange[1] - retireRange[0]);
      const uRaw = clamp01((t - retireRange[0]) / rSpan);
      const uRet = uRaw * uRaw * (3 - 2 * uRaw);
      if (axisStr !== "discrete" && axisStr !== "none") {
        clipMax = Math.min(clipMax, lerp(maxCoord + courseHeight * 0.25, minCoord - courseHeight * 0.22, uRet));
        frontier = Math.max(frontier, Math.sin(uRet * Math.PI) * 0.85);
        fadeAlpha *= 1.0 - smoothstep(0.72, 1.0, uRaw);
      } else {
        fadeAlpha *= 1.0 - uRet;
      }
    }

    // 3. Staggered localized structural detachment across detachRange
    if (detachRange && t >= detachRange[0] && t <= detachRange[1]) {
      const dSpan = Math.max(1e-5, detachRange[1] - detachRange[0]);
      const uRaw = clamp01((t - detachRange[0]) / dSpan);
      const uDet = uRaw * uRaw * (3 - 2 * uRaw);
      const mode = String(compSpec.detachMode || "clip_down").toLowerCase();
      if(bakedFalls && compId.startsWith("detach-")){
        // Shed solid courses as their corresponding rigid bodies release.
        const loss=clamp01(uRaw/.79);
        if(loss>=1)return hiddenState();
        detachClipMax=lerp(b[4]+.015,b[1]-.015,loss);
        detachFrontier=2; // solid fracture, no feathering
      } else if (mode === "hide") {
        fadeAlpha *= 1.0 - uDet;
      } else if (mode === "drop_course") {
        // Deterministic gravity-eased asynchronous downward collapse + subtle slump tilt + fade into rubble
        const floorY = compId.includes("hole") ? 1.35 : 0.35;
        const maxDrop = Math.min(3.8, Math.max(1.4, (b[1] - floorY) * 0.62));
        const slip = smoothstep(0.0, 0.24, uRaw) * 0.09;
        const fallPhase = clamp01((uRaw - 0.10) / 0.90);
        const gravityEase = fallPhase * fallPhase * (1.28 - 0.28 * fallPhase);
        offsetY = -(slip + gravityEase * maxDrop);

        const dirX = compId.includes("west") ? -0.36 : compId.includes("east") ? 0.36 : (compHash - 0.5) * 0.26;
        const dirZ = compId.includes("south") ? 0.42 : compId.includes("north") ? -0.34 : (deterministicHash01(compId + ":z") - 0.5) * 0.24;
        offsetX = dirX * gravityEase;
        offsetZ = dirZ * gravityEase;

        const tiltMag = (0.045 + 0.075 * compHash) * smoothstep(0.05, 0.92, uRaw);
        const signX = compHash < 0.5 ? 1 : -1;
        const signZ = compId.includes("west") ? 1 : compId.includes("east") ? -1 : compId.includes("south") ? 1 : -1;
        rotX = tiltMag * signX * 0.72;
        rotZ = tiltMag * signZ;

        detachClipMax = lerp(b[4] + courseHeight * 0.42, b[1] - courseHeight * 0.25, smoothstep(0.0, 0.94, uRaw));
        detachFrontier = Math.sin(uRaw * Math.PI);
        fadeAlpha *= 1.0 - smoothstep(0.56, 1.0, uRaw);
      } else {
        // Progressive top-down course shedding with feathered fade tail
        detachClipMax = lerp(b[4] + courseHeight * 0.35, b[1] - courseHeight * 0.30, uDet);
        detachFrontier = Math.sin(uDet * Math.PI);
        fadeAlpha *= 1.0 - smoothstep(0.74, 1.0, uRaw);
      }
    }

    const visible = fadeAlpha > 0.002;
    return {
      visible,
      clipMax,
      clipMin,
      axisCode,
      courseHeight,
      frontier,
      detachClipMax,
      detachFrontier,
      offsetX,
      offsetY,
      offsetZ,
      rotX,
      rotZ,
      fadeAlpha: visible ? clamp01(fadeAlpha) : 0.0,
    };
  }

  /**
   * Computes environment terrain/geology/vegetation visibility, smooth emergence/retirement & density at t.
   */
  evaluateEnvironmentItem(itemSpec, snapshot, qualityPreset) {
    const t = snapshot.t;
    const range = Array.isArray(itemSpec.activeRange) ? itemSpec.activeRange : [0.0, 1.0];
    const buildRange = Array.isArray(itemSpec.buildRange) ? itemSpec.buildRange : null;
    const retireRange = Array.isArray(itemSpec.retireRange) ? itemSpec.retireRange : null;

    // Never allow activeRange to prematurely hard-clip retireRange or buildRange
    const effectiveStart = buildRange ? Math.min(range[0], buildRange[0]) : range[0];
    const effectiveEnd = retireRange ? Math.max(range[1], retireRange[1]) : range[1];
    if (t < effectiveStart - 1e-4 || t > effectiveEnd + 1e-4) {
      return {
        visible: false,
        density: 0,
        fadeAlpha: 0,
        offsetY: 0,
        clipMax: 9999.0,
        clipMin: -9999.0,
        axisCode: 0.0,
        frontier: 0.0,
      };
    }

    let clipMax = 9999.0;
    let clipMin = -9999.0;
    let frontier = 0.0;
    let axisCode = 0.0;
    let fadeAlpha = 1.0;
    let offsetY = 0.0;

    // Smooth continuous emergence across buildRange (e.g., cliff-strata-north & cliff-strata-west-rock33)
    if (buildRange && buildRange[1] > buildRange[0] + 1e-5) {
      const [b0, b1] = buildRange;
      if (t <= b0) {
        return {
          visible: false,
          density: 0,
          fadeAlpha: 0,
          offsetY: 0,
          clipMax: 9999.0,
          clipMin: -9999.0,
          axisCode: 0.0,
          frontier: 0.0,
        };
      }
      if (t < b1) {
        const u = smoothstep(b0, b1, t);
        const buildMode = String(itemSpec.buildMode || "fade").toLowerCase();
        if (buildMode === "clip") {
          const b = itemSpec.bounds || [-16, -2, -12, 24, 12, 12];
          clipMax = lerp(b[1] - 0.15, b[4] + 0.25, u);
          frontier = Math.sin(u * Math.PI) * 0.7;
          fadeAlpha *= smoothstep(0.0, 0.18, u);
        } else {
          fadeAlpha *= u;
        }
      }
    }

    // Smooth continuous retirement across retireRange (aligned with activeRange; no 17% cut-off!)
    if (retireRange && retireRange[1] > retireRange[0] + 1e-5) {
      const [r0, r1] = retireRange;
      if (t >= r1) {
        return {
          visible: false,
          density: 0,
          fadeAlpha: 0,
          offsetY: 0,
          clipMax: 9999.0,
          clipMin: -9999.0,
          axisCode: 0.0,
          frontier: 0.0,
        };
      }
      if (t > r0) {
        const uRaw = clamp01((t - r0) / (r1 - r0));
        const u = uRaw * uRaw * (3 - 2 * uRaw);
        const b = itemSpec.bounds || [-16, -2, -12, 24, 12, 12];
        const retireMode = String(itemSpec.retireMode || "").toLowerCase();
        if (String(itemSpec.retireAxis || "").includes("x")) {
          axisCode = 1.0;
          clipMin = lerp(b[0] - 0.5, b[3] + 0.5, u);
          fadeAlpha *= 1.0 - smoothstep(0.74, 1.0, uRaw);
          frontier = Math.sin(uRaw * Math.PI) * 0.7;
        } else if (retireMode === "clip") {
          axisCode = 0.0;
          clipMax = lerp(b[4] + 0.2, b[1] - 0.2, u);
          fadeAlpha *= 1.0 - smoothstep(0.74, 1.0, uRaw);
          frontier = Math.sin(uRaw * Math.PI) * 0.7;
        } else {
          // Default smooth excavation settle + fade dissolve (eliminates horizontal cake-slicing snap!)
          fadeAlpha *= 1.0 - u;
          offsetY = -u * u * 0.42;
        }
      }
    }

    // Vegetation density across historical eras * quality preset
    let density = 1.0;
    if (itemSpec.part || itemSpec.species || itemSpec.densityCurve) {
      if (!snapshot.layers.vegetation) {
        return { visible: false, density: 0, fadeAlpha: 0, offsetY: 0, clipMax, clipMin, frontier, axisCode };
      }
      const zone = String(itemSpec.zone || "mid_hill").toLowerCase();
      if (Array.isArray(itemSpec.densityCurve) && itemSpec.densityCurve.length > 0) {
        density = clamp01(sampleCurve(itemSpec.densityCurve, t, true));
      } else if (zone === "temple_clearance") {
        // Dense on uncut hill, cleared during construction, partially overgrown pre-1932, cleared after 1932
        density = clamp01(
          (1.0 - smoothstep(0.050, 0.095, t)) + snapshot.tracks.jungleOvergrowth * 0.75
        );
      } else if (zone === "crevice_ruin") {
        density = clamp01(snapshot.tracks.jungleOvergrowth * 0.92 + smoothstep(0.88, 1.0, t) * 0.16);
      } else if (zone === "near_slope") {
        density = clamp01(0.45 + snapshot.tracks.forestDensity * 0.55);
      } else {
        density = clamp01(0.60 + snapshot.tracks.forestDensity * 0.40);
      }
      const qMap = itemSpec.qualityDensity;
      const qFactor = qMap && Number.isFinite(qMap[qualityPreset.key])
        ? qMap[qualityPreset.key]
        : qualityPreset.vegDensity;
      density = clamp01(density * qFactor) * (snapshot.layers.vegetationScale ?? 1);
    } else if (itemSpec.qualityDensity) {
      const qFactor = itemSpec.qualityDensity[qualityPreset.key] ?? 1.0;
      density = clamp01(qFactor);
    }

    const visible = fadeAlpha > 0.002 && density > 0.002;
    return {
      visible,
      density: visible ? density : 0.0,
      fadeAlpha: visible ? clamp01(fadeAlpha) : 0.0,
      offsetY,
      clipMax,
      clipMin,
      axisCode,
      frontier,
    };
  }
}
