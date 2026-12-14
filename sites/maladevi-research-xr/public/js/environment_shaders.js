/**
 * Mala Devi Temple — Museum-Grade PBR Stone, Course-Stepped Construction,
 * Spatially-Localized Biological Growth, Translucent Wind Foliage & Atmospheric Sky Shaders
 *
 * Strictly WebGL2-safe (<= 9 texture units per material, deterministic customProgramCacheKey,
 * zero NaN/div-by-zero, full compatibility with local clipping planes & WebGL scissor comparison).
 */
import * as THREE from "three";

export const QUALITY_PRESETS = Object.freeze({
  low: Object.freeze({
    key: "low",
    label: "Low",
    label_hi: "निम्न",
    dprCap: 1.0,
    restingDprCap: 1.1,
    motionDprCap: 0.9,
    shadowMapSize: 1024,
    shadowEnabled: true,
    shadowRadius: 1.0,
    vegDensity: 0.38,
    lodDistScale: 0.62,
    instancedCapScale: 0.45,
    foliageWind: 0.45,
    cloudOctaves: 2,
    aoStrength: 0.68,
    hazeStrength: 0.78,
    maxUploadsPerFrame: 3,
  }),
  medium: Object.freeze({
    key: "medium",
    label: "Medium",
    label_hi: "मध्यम",
    dprCap: 1.35,
    restingDprCap: 1.5,
    motionDprCap: 1.15,
    shadowMapSize: 2048,
    shadowEnabled: true,
    shadowRadius: 1.3,
    vegDensity: 0.68,
    lodDistScale: 0.85,
    instancedCapScale: 0.75,
    foliageWind: 0.82,
    cloudOctaves: 3,
    aoStrength: 0.86,
    hazeStrength: 0.92,
    maxUploadsPerFrame: 5,
  }),
  high: Object.freeze({
    key: "high",
    label: "High",
    label_hi: "उच्च",
    dprCap: 1.65,
    restingDprCap: 1.85,
    motionDprCap: 1.35,
    shadowMapSize: 2048,
    shadowEnabled: true,
    shadowRadius: 1.55,
    vegDensity: 0.92,
    lodDistScale: 1.0,
    instancedCapScale: 1.0,
    foliageWind: 1.0,
    cloudOctaves: 4,
    aoStrength: 1.0,
    hazeStrength: 1.0,
    maxUploadsPerFrame: 5,
  }),
  ultra: Object.freeze({
    key: "ultra",
    label: "Ultra",
    label_hi: "अति-उच्च",
    dprCap: 2.0,
    restingDprCap: 2.25,
    motionDprCap: 1.5,
    shadowMapSize: 4096,
    shadowEnabled: true,
    shadowRadius: 2.0,
    vegDensity: 1.0,
    lodDistScale: 1.35,
    instancedCapScale: 1.35,
    foliageWind: 1.0,
    cloudOctaves: 4,
    aoStrength: 1.15,
    hazeStrength: 1.0,
    maxUploadsPerFrame: 6,
  }),
});

export function getQualityPreset(presetKey) {
  const key = String(presetKey || "high").toLowerCase().trim();
  return QUALITY_PRESETS[key] || QUALITY_PRESETS.high;
}

/**
 * Shared global shader uniform block updated cleanly by ContinuousTimelineEngine
 * and synchronized during Same-Camera Split-Screen Scissor comparison passes.
 */
export function createSharedEnvironmentUniforms() {
  return {
    // Time & wind
    uTime: { value: 0.0 },
    uWindStrength: { value: 0.35 },
    uWindDir: { value: new THREE.Vector2(0.82, 0.57) },
    uQualityWindScale: { value: 1.0 },

    // Global era patina & localized biological growth channels (0..1)
    uWeatheringMix: { value: 0.72 },
    uMossAmount: { value: 0.42 },
    uStreakAmount: { value: 0.70 },
    uErosionMicro: { value: 0.48 },
    uBioNorthDamp: { value: 0.48 },
    uBioLedgeCrevice: { value: 0.42 },
    uBioLichenUpper: { value: 0.52 },
    uBioBaseSplash: { value: 0.40 },
    uBioMonsoonAlgae: { value: 0.56 },
    uCleaningMask: { value: 0.34 },

    // Shading, atmosphere & forest seasonal tone
    uDetailScale: { value: 1.0 },
    uAoStrength: { value: 1.0 },
    uMotionSurface: { value: 0 },
    uSunDir: { value: new THREE.Vector3(0.45, 0.65, 0.61).normalize() },
    uHazeColor: { value: new THREE.Color(0xc4daf0) },
    uHazeDensity: { value: 0.00055 },
    uForestTone: { value: 0.58 },

    // Subtle Architectural Element Inspection Highlight (world-space AABB rim glow)
    uHighlightActive: { value: 0.0 },
    uHighlightMin: { value: new THREE.Vector3(-9999, -9999, -9999) },
    uHighlightMax: { value: new THREE.Vector3(-9999, -9999, -9999) },
    uHighlightColor: { value: new THREE.Color(0xdca053) },

    // Survey & Environment texture availability flags
    uUseSurveyTex: { value: 0.0 },
    uHasCliffReal: { value: 0.0 },
    uHasAshlarReal: { value: 0.0 },
    uHasMossTex: { value: 0.0 },
    uHasTerrainMaps: { value: 0.0 },
    uHasCliffV2Maps: { value: 0.0 },
    uHasBarkMaps: { value: 0.0 },
    uHasLeafAtlas: { value: 0.0 },
    uHasLeafAlpha: { value: 0.0 },

    // Survey & Environment texture samplers (seeded with valid fallbacks)
    uFreshDiff: { value: null },
    uWeatheredDiff: { value: null },
    uWeatheredRough: { value: null },
    uMossTex: { value: null },
    uCliffRealDiff: { value: null },
    uAshlarRepairDiff: { value: null },

    // v14 Gyaraspur terrain / cliff / botanical maps
    uTerrainAlbedo: { value: null },
    uTerrainNormal: { value: null },
    uFieldAvailable: { value: 0 },
    uTerrainSplat: { value: null },
    uTerrainBoundsXZ: { value: new THREE.Vector4(-1600, -1600, 1600, 1600) },
    uCliffV2Albedo: { value: null },
    uCliffV2Normal: { value: null },
    uCliffV2RoughAo: { value: null },
    uBarkAlbedo: { value: null },
    uBarkNormal: { value: null },
    uLeafAtlasAlbedo: { value: null },
    uLeafAtlasAlpha: { value: null },
  };
}

/**
 * Per-component course-stepped build/detach uniforms (cloned per component material
 * while sharing the exact same compiled WebGL shader program!).
 */
export function createCourseBuildUniforms() {
  return {
    uBuildClipMax: { value: 9999.0 },
    uBuildClipMin: { value: -9999.0 },
    uBuildAxis: { value: 0.0 }, // 0 = Y vertical courses, 1 = X horizontal cut, 2 = Z horizontal cut
    uCourseHeight: { value: 0.28 },
    uCourseFrontier: { value: 0.0 }, // 1.0 while actively being built or dismantled
    uDetachClipMax: { value: 9999.0 },
    uDetachFrontier: { value: 0.0 },
    uFadeAlpha: { value: 1.0 }, // Continuous smooth 0..1 opacity/dither transition
    uWeatherBias: { value: 0.0 }, // Deterministic per-component weathering phase offset
    uMossBias: { value: 0.0 }, // Deterministic per-component moss/patina phase offset
    uWetness: { value: 0.0 }, // Continuous monsoon/rain surface wetness (0..1)
  };
}

/**
 * Common GLSL 3D trilinear noise, fBm, triplanar sampling, course-stepped clipping,
 * and subtle architectural inspection rim highlight.
 */
const GLSL_NOISE_AND_HELPERS = /* glsl */ `
float hash31(vec3 p) {
  p = fract(p * 0.1031);
  p += dot(p, p.yzx + 33.33);
  return fract((p.x + p.y) * p.z);
}

float noise3D(vec3 p) {
  vec3 i = floor(p);
  vec3 f = fract(p);
  f = f * f * (3.0 - 2.0 * f);
  float n000 = hash31(i + vec3(0.0, 0.0, 0.0));
  float n100 = hash31(i + vec3(1.0, 0.0, 0.0));
  float n010 = hash31(i + vec3(0.0, 1.0, 0.0));
  float n110 = hash31(i + vec3(1.0, 1.0, 0.0));
  float n001 = hash31(i + vec3(0.0, 0.0, 1.0));
  float n101 = hash31(i + vec3(1.0, 0.0, 1.0));
  float n011 = hash31(i + vec3(0.0, 1.0, 1.0));
  float n111 = hash31(i + vec3(1.0, 1.0, 1.0));
  float nx00 = mix(n000, n100, f.x);
  float nx10 = mix(n010, n110, f.x);
  float nx01 = mix(n001, n101, f.x);
  float nx11 = mix(n011, n111, f.x);
  float nxy0 = mix(nx00, nx10, f.y);
  float nxy1 = mix(nx01, nx11, f.y);
  return mix(nxy0, nxy1, f.z);
}

float fbm3D(vec3 p) {
#ifdef SURFACE_MOTION_BUDGET
  // Keep first octave, replacing finer detail by its expectation during motion.
  if (uMotionSurface > .5) return .52 * noise3D(p) + .1847;
#endif
  float v = 0.0;
  float a = 0.52;
  for (int i = 0; i < 3; i++) {
    v += a * noise3D(p);
    p = p * 2.03 + vec3(13.7, 7.3, 19.1);
    a *= 0.48;
  }
  return v;
}

vec3 triplanarColor(sampler2D tex, vec3 p, vec3 bw, float sc) {
#ifdef SURFACE_MOTION_BUDGET
  if(uMotionSurface>.5){
    vec2 uvFast=bw.y>=max(bw.x,bw.z)?p.xz:(bw.x>=bw.z?p.zy:p.xy);
    return texture2D(tex,uvFast*sc).rgb;
  }
#endif
  return texture2D(tex, p.zy * sc).rgb * bw.x
       + texture2D(tex, p.xz * sc).rgb * bw.y
       + texture2D(tex, p.xy * sc).rgb * bw.z;
}

vec2 dominantUv(vec3 p, vec3 bw) {
  return bw.y >= bw.x && bw.y >= bw.z ? p.xz : (bw.x >= bw.z ? p.zy : p.xy);
}

vec3 triplanarNormalDelta(sampler2D norTex, vec3 p, vec3 bw, float sc, float strength) {
#ifdef SURFACE_MOTION_BUDGET
  if(uMotionSurface>.5)return vec3(0.);
#endif
  vec3 tX = (texture2D(norTex, p.zy * sc).xyz * 2.0 - 1.0) * strength;
  vec3 tY = (texture2D(norTex, p.xz * sc).xyz * 2.0 - 1.0) * strength;
  vec3 tZ = (texture2D(norTex, p.xy * sc).xyz * 2.0 - 1.0) * strength;
  return vec3(0.0, tX.y, tX.x) * bw.x
       + vec3(tY.x, 0.0, tY.y) * bw.y
       + vec3(tZ.x, tZ.y, 0.0) * bw.z;
}

/**
 * Exact 16-level ordered 4x4 Bayer screen-door threshold in [0.03125, 0.96875].
 * Pure WebGL1/WebGL2 arithmetic (zero array indexing, zero depth-sorting artifacts).
 */
float bayer4Threshold(vec2 fragPos) {
  vec2 p = mod(floor(fragPos), 4.0);
  float x0 = mod(p.x, 2.0);
  float y0 = mod(p.y, 2.0);
  float x1 = floor(p.x * 0.5);
  float y1 = floor(p.y * 0.5);
  float m0 = 2.0 * abs(x0 - y0) + y0;
  float m1 = 2.0 * abs(x1 - y1) + y1;
  return (4.0 * m0 + m1 + 0.5) / 16.0;
}

/**
 * Evaluates smooth course-stepped physical masonry build clipping & continuous fade.
 * Returns frontier band weight in [0, 1] along active freshly chiselled bed frontier.
 * Eliminates binary block-popping and harsh single-frame clip edges via smooth per-block
 * seating ramps and ordered 4x4 Bayer feathered boundaries.
 */
float applyCourseSteppedClipping(
  vec3 p,
  float clipMax,
  float clipMin,
  float axisMode,
  float courseH,
  float frontierActive,
  float detachClipMax,
  float detachActive,
  float fadeAlpha
) {
  if (fadeAlpha <= 0.001) discard;
  float dither = 0.0;
  bool hasDither = false;
  if (fadeAlpha < 0.999) {
    dither = bayer4Threshold(gl_FragCoord.xy);
    hasDither = true;
    if (dither > fadeAlpha) discard;
  }

  float coord = axisMode < 0.5 ? p.y : (axisMode < 1.5 ? p.x : p.z);
  float cH = max(0.08, courseH);
  float softBand = min(0.065, cH * 0.24);
  float frontierBand = 0.0;

  if (frontierActive > 0.005 && clipMax < 9000.0) {
    float courseIdx = floor(clipMax / cH);
    float subFrac = fract(clipMax / cH);
    // Running-bond ashlar block staggering along horizontal wall perimeter
    float horiz = axisMode < 0.5 ? (p.x * 1.05 + p.z * 0.95) : (p.y * 1.1 + p.z * 0.85);
    float blkCoord = floor((horiz + mod(courseIdx, 2.0) * 0.34) / 0.68);
    float blkOrder = fract(sin(dot(vec2(blkCoord, courseIdx), vec2(127.1, 311.7))) * 43758.5453);
    // Smooth directional sweep across the course with continuous per-block seating ramp (zero binary pop!)
    float sweepOrder = clamp(blkOrder * 0.55 + fract((p.x + 12.0) * 0.042 + (p.z + 8.0) * 0.031) * 0.45, 0.0, 0.96);
    float blockWin = 0.26;
    float bStart = sweepOrder * (1.0 - blockWin);
    float blockSeated = smoothstep(bStart, bStart + blockWin, subFrac);
    float steppedLimit = (courseIdx + blockSeated) * cH + 0.004;

    float topKeep = 1.0 - smoothstep(steppedLimit - softBand, steppedLimit + softBand * 0.45, coord);
    if (topKeep <= 0.001) discard;
    if (topKeep < 0.999) {
      if (!hasDither) {
        dither = bayer4Threshold(gl_FragCoord.xy);
        hasDither = true;
      }
      if (dither > topKeep * fadeAlpha) discard;
    }

    if (clipMin > -9000.0) {
      float botKeep = smoothstep(clipMin - softBand * 0.45, clipMin + softBand, coord);
      if (botKeep <= 0.001) discard;
      if (botKeep < 0.999) {
        if (!hasDither) {
          dither = bayer4Threshold(gl_FragCoord.xy);
          hasDither = true;
        }
        if (dither > botKeep * fadeAlpha) discard;
      }
    }
    frontierBand = smoothstep(0.14, 0.0, abs(steppedLimit - coord)) * frontierActive;
  } else {
    if (clipMax < 9000.0) {
      float topKeep = 1.0 - smoothstep(clipMax - softBand * 0.75, clipMax + softBand * 0.35, coord);
      if (topKeep <= 0.001) discard;
      if (topKeep < 0.999) {
        if (!hasDither) {
          dither = bayer4Threshold(gl_FragCoord.xy);
          hasDither = true;
        }
        if (dither > topKeep * fadeAlpha) discard;
      }
    }
    if (clipMin > -9000.0) {
      float botKeep = smoothstep(clipMin - softBand * 0.35, clipMin + softBand * 0.75, coord);
      if (botKeep <= 0.001) discard;
      if (botKeep < 0.999) {
        if (!hasDither) {
          dither = bayer4Threshold(gl_FragCoord.xy);
          hasDither = true;
        }
        if (dither > botKeep * fadeAlpha) discard;
      }
    }
  }

  if (detachActive > 0.005 && detachClipMax < 9000.0) {
    // Jagged fracture stepping along dry-stone joints during localized collapse with soft feathered rim
    float jagg = (noise3D(vec3(p.x * 1.65, 0.0, p.z * 1.65)) - 0.5) * cH * 1.85;
    float dLimit = detachClipMax + jagg;
    if(detachActive>1.5){
      // Release neighbouring masonry cells at different times with solid edges.
      vec2 cell=floor(vec2(p.x+.14*floor(p.y*3.6),p.z)*1.9);
      float stepLoss=(noise3D(vec3(cell,3.7))-.5)*.58;
      if(p.y>dLimit+stepLoss)discard;
    } else {
    float detBand = min(0.085, cH * 0.30);
    float detKeep = 1.0 - smoothstep(dLimit - detBand, dLimit + detBand * 0.45, p.y);
    if (detKeep <= 0.001) discard;
    if (detKeep < 0.999) {
      if (!hasDither) {
        dither = bayer4Threshold(gl_FragCoord.xy);
        hasDither = true;
      }
      if (dither > detKeep * fadeAlpha) discard;
    }
    frontierBand = max(frontierBand, smoothstep(0.15, 0.0, abs(dLimit - p.y)) * detachActive * 0.60);
    }
  }
  return frontierBand;
}

vec3 applyInspectionHighlight(vec3 col, vec3 p, vec3 nWorld, vec3 camWorld, float isActive, vec3 bMin, vec3 bMax, vec3 hiCol) {
  if (isActive < 0.5) return col;
  vec3 inside = step(bMin - vec3(0.03), p) * step(p, bMax + vec3(0.03));
  float mask = inside.x * inside.y * inside.z;
  if (mask < 0.5) return col;
  vec3 vDir = normalize(camWorld - p);
  float rim = pow(1.0 - clamp(abs(dot(normalize(nWorld), vDir)), 0.0, 1.0), 2.1);
  return mix(col, hiCol, clamp(0.10 + rim * 0.44, 0.0, 0.52));
}
`;

/**
 * Factory creating the full museum-grade stone, bedrock, terrain, ashlar-repair,
 * and timber PBR material shaders sharing global environment uniforms.
 *
 * Variants:
 *  0 = Carved Malwa sandstone (fresh/weathered survey PBR + 5 localized bio channels + course clipping)
 *  1 = Terrace ashlar flagstones & paving
 *  2 = Upper Vindhyan stratified cliff bedrock (survey + v2 cliff maps + bedding fissures)
 *  3 = Legacy hillside soil terrain
 *  4 = 1934–36 Gwalior State coursed ashlar repair piers
 *  5 = Real Gyaraspur DEM regional valley terrain (splat/albedo/normal + near-field rock/grass micro detail)
 *  6 = v2 Stratified Upper Vindhyan cliff monoliths & outcrops
 */
export function createArchitecturalStoneMaterial({
  hex = 0xedd2b2,
  roughness = 0.82,
  polygonOffset = false,
  variant = 0,
  forceFresh = false,
  extraWeather = 0.0,
  sharedUniforms,
  baseTextures,
  courseUniforms = null,
}) {
  const buildU = courseUniforms || createCourseBuildUniforms();
  const mat = new THREE.MeshStandardMaterial({
    color: hex,
    side: THREE.DoubleSide,
    roughness,
    metalness: 0.02,
    envMapIntensity: variant === 2 || variant === 3 || variant === 5 || variant === 6 ? 0.28 : 0.36,
    polygonOffset,
    polygonOffsetFactor: polygonOffset ? -1.5 : 0,
    polygonOffsetUnits: polygonOffset ? -1.5 : 0,
  });

  mat.userData.courseUniforms = buildU;
  mat.userData.stoneVariant = variant;

  const cacheTag = `v14_${variant}_${polygonOffset ? 1 : 0}_${forceFresh ? 1 : 0}_${Math.round(extraWeather * 100)}`;
  mat.customProgramCacheKey = () => `maladevi_pbr_triplanar_${cacheTag}`;

  mat.onBeforeCompile = (shader) => {
    // Bind shared global uniforms
    shader.uniforms.uDetailScale = sharedUniforms.uDetailScale;
    shader.uniforms.uMotionSurface = sharedUniforms.uMotionSurface;
    shader.uniforms.uAoStrength = sharedUniforms.uAoStrength;
    shader.uniforms.uWeatheringMix = sharedUniforms.uWeatheringMix;
    shader.uniforms.uMossAmount = sharedUniforms.uMossAmount;
    shader.uniforms.uStreakAmount = sharedUniforms.uStreakAmount;
    shader.uniforms.uErosionMicro = sharedUniforms.uErosionMicro;
    shader.uniforms.uBioNorthDamp = sharedUniforms.uBioNorthDamp;
    shader.uniforms.uBioLedgeCrevice = sharedUniforms.uBioLedgeCrevice;
    shader.uniforms.uBioLichenUpper = sharedUniforms.uBioLichenUpper;
    shader.uniforms.uBioBaseSplash = sharedUniforms.uBioBaseSplash;
    shader.uniforms.uBioMonsoonAlgae = sharedUniforms.uBioMonsoonAlgae;
    shader.uniforms.uCleaningMask = sharedUniforms.uCleaningMask;
    shader.uniforms.uUseSurveyTex = sharedUniforms.uUseSurveyTex;
    shader.uniforms.uHasCliffReal = sharedUniforms.uHasCliffReal;
    shader.uniforms.uHasAshlarReal = sharedUniforms.uHasAshlarReal;
    shader.uniforms.uHasMossTex = sharedUniforms.uHasMossTex;
    shader.uniforms.uHasTerrainMaps = sharedUniforms.uHasTerrainMaps;
    shader.uniforms.uHasCliffV2Maps = sharedUniforms.uHasCliffV2Maps;
    shader.uniforms.uHazeColor = sharedUniforms.uHazeColor;
    shader.uniforms.uHazeDensity = sharedUniforms.uHazeDensity;
    shader.uniforms.uForestTone = sharedUniforms.uForestTone;
    shader.uniforms.uHighlightActive = sharedUniforms.uHighlightActive;
    shader.uniforms.uHighlightMin = sharedUniforms.uHighlightMin;
    shader.uniforms.uHighlightMax = sharedUniforms.uHighlightMax;
    shader.uniforms.uHighlightColor = sharedUniforms.uHighlightColor;

    // Per-material course-stepped build/detach & asynchronous weathering uniforms
    shader.uniforms.uBuildClipMax = buildU.uBuildClipMax;
    shader.uniforms.uBuildClipMin = buildU.uBuildClipMin;
    shader.uniforms.uBuildAxis = buildU.uBuildAxis;
    shader.uniforms.uCourseHeight = buildU.uCourseHeight;
    shader.uniforms.uCourseFrontier = buildU.uCourseFrontier;
    shader.uniforms.uDetachClipMax = buildU.uDetachClipMax;
    shader.uniforms.uDetachFrontier = buildU.uDetachFrontier;
    shader.uniforms.uFadeAlpha = buildU.uFadeAlpha;
    shader.uniforms.uWeatherBias = buildU.uWeatherBias;
    shader.uniforms.uMossBias = buildU.uMossBias;
    shader.uniforms.uWetness = buildU.uWetness;

    shader.uniforms.uFreshOnly = { value: forceFresh ? 1.0 : 0.0 };
    shader.uniforms.uExtraWeather = { value: Number(extraWeather || 0.0) };

    let samplerDecls = "";
    if (variant === 0) {
      shader.uniforms.uStoneDiff = { value: baseTextures.stoneDiff };
      shader.uniforms.uStoneNor = { value: baseTextures.stoneNor };
      shader.uniforms.uStoneRough = { value: baseTextures.stoneRough };
      shader.uniforms.uGrainDiff = { value: baseTextures.grainDiff };
      shader.uniforms.uFreshDiff = sharedUniforms.uFreshDiff;
      shader.uniforms.uWeatheredDiff = sharedUniforms.uWeatheredDiff;
      shader.uniforms.uWeatheredRough = sharedUniforms.uWeatheredRough;
      shader.uniforms.uMossTex = sharedUniforms.uMossTex;
      samplerDecls = /* glsl */ `
        uniform sampler2D uStoneDiff;
        uniform sampler2D uStoneNor;
        uniform sampler2D uStoneRough;
        uniform sampler2D uGrainDiff;
        uniform sampler2D uFreshDiff;
        uniform sampler2D uWeatheredDiff;
        uniform sampler2D uWeatheredRough;
        uniform sampler2D uMossTex;`;
    } else if (variant === 1) {
      shader.uniforms.uBlockDiff = { value: baseTextures.blockDiff };
      shader.uniforms.uBlockNor = { value: baseTextures.blockNor };
      shader.uniforms.uBlockRough = { value: baseTextures.blockRough };
      shader.uniforms.uGrainDiff = { value: baseTextures.grainDiff };
      shader.uniforms.uMossTex = sharedUniforms.uMossTex;
      samplerDecls = /* glsl */ `
        uniform sampler2D uBlockDiff;
        uniform sampler2D uBlockNor;
        uniform sampler2D uBlockRough;
        uniform sampler2D uGrainDiff;
        uniform sampler2D uMossTex;`;
    } else if (variant === 2 || variant === 6) {
      shader.uniforms.uRockDiff = { value: baseTextures.rockDiff };
      shader.uniforms.uRockNor = { value: baseTextures.rockNor };
      shader.uniforms.uRockRoughAo = { value: baseTextures.rockRoughAo };
      shader.uniforms.uCliffRealDiff = sharedUniforms.uCliffRealDiff;
      shader.uniforms.uCliffV2Albedo = sharedUniforms.uCliffV2Albedo;
      shader.uniforms.uCliffV2Normal = sharedUniforms.uCliffV2Normal;
      shader.uniforms.uCliffV2RoughAo = sharedUniforms.uCliffV2RoughAo;
      shader.uniforms.uMossTex = sharedUniforms.uMossTex;
      samplerDecls = /* glsl */ `
        uniform sampler2D uRockDiff;
        uniform sampler2D uRockNor;
        uniform sampler2D uRockRoughAo;
        uniform sampler2D uCliffRealDiff;
        uniform sampler2D uCliffV2Albedo;
        uniform sampler2D uCliffV2Normal;
        uniform sampler2D uCliffV2RoughAo;
        uniform sampler2D uMossTex;`;
    } else if (variant === 3 || variant === 5) {
      shader.uniforms.uGroundDiff = { value: baseTextures.groundDiff };
      shader.uniforms.uGroundNor = { value: baseTextures.groundNor };
      shader.uniforms.uGroundRoughAo = { value: baseTextures.groundRoughAo };
      shader.uniforms.uRockDiff = { value: baseTextures.rockDiff };
      shader.uniforms.uTerrainAlbedo = sharedUniforms.uTerrainAlbedo;
      shader.uniforms.uTerrainNormal = sharedUniforms.uTerrainNormal;
      shader.uniforms.uFieldAvailable = sharedUniforms.uFieldAvailable;
      shader.uniforms.uTerrainSplat = sharedUniforms.uTerrainSplat;
      shader.uniforms.uTerrainBoundsXZ = sharedUniforms.uTerrainBoundsXZ;
      samplerDecls = /* glsl */ `
        uniform sampler2D uGroundDiff;
        uniform sampler2D uGroundNor;
        uniform sampler2D uGroundRoughAo;
        uniform sampler2D uRockDiff;
        uniform sampler2D uTerrainAlbedo;
        uniform sampler2D uTerrainNormal;
        uniform float uFieldAvailable;
        uniform sampler2D uTerrainSplat;
        uniform vec4 uTerrainBoundsXZ;`;
    } else if (variant === 4) {
      shader.uniforms.uBlockDiff = { value: baseTextures.blockDiff };
      shader.uniforms.uBlockNor = { value: baseTextures.blockNor };
      shader.uniforms.uBlockRough = { value: baseTextures.blockRough };
      shader.uniforms.uAshlarRepairDiff = sharedUniforms.uAshlarRepairDiff;
      shader.uniforms.uMossTex = sharedUniforms.uMossTex;
      samplerDecls = /* glsl */ `
        uniform sampler2D uBlockDiff;
        uniform sampler2D uBlockNor;
        uniform sampler2D uBlockRough;
        uniform sampler2D uAshlarRepairDiff;
        uniform sampler2D uMossTex;`;
    }

    shader.vertexShader = shader.vertexShader
      .replace(
        "#include <common>",
        `#include <common>
         #ifdef HAS_CAVITY
           attribute float cavity;
           varying float vCavity;
         #endif
         varying vec3 vStonePos;
         varying vec3 vStoneNorm;
         varying vec3 vWorldPos3;`
      )
      .replace(
        "#include <begin_vertex>",
        `#include <begin_vertex>
         #ifdef USE_INSTANCING
           vec4 instPos = instanceMatrix * vec4(position, 1.0);
           vStonePos = instPos.xyz;
           vec3 rawStoneN = mat3(instanceMatrix) * objectNormal;
           vWorldPos3 = (modelMatrix * instPos).xyz;
         #else
           vStonePos = position;
           vec3 rawStoneN = objectNormal;
           vWorldPos3 = (modelMatrix * vec4(position, 1.0)).xyz;
         #endif
         #ifdef HAS_CAVITY
           vCavity = cavity;
         #endif
         vStoneNorm = dot(rawStoneN, rawStoneN) > 1e-8 ? normalize(rawStoneN) : vec3(0.0, 1.0, 0.0);`
      );

    shader.fragmentShader = shader.fragmentShader
      .replace(
        "#include <common>",
        `#include <common>
         ${samplerDecls}
         #ifdef HAS_CAVITY
           varying float vCavity;
         #endif
         uniform float uDetailScale;
         #define SURFACE_MOTION_BUDGET
         uniform float uMotionSurface;
         uniform float uAoStrength;
         uniform float uWeatheringMix;
         uniform float uMossAmount;
         uniform float uStreakAmount;
         uniform float uErosionMicro;
         uniform float uBioNorthDamp;
         uniform float uBioLedgeCrevice;
         uniform float uBioLichenUpper;
         uniform float uBioBaseSplash;
         uniform float uBioMonsoonAlgae;
         uniform float uCleaningMask;
         uniform float uUseSurveyTex;
         uniform float uHasCliffReal;
         uniform float uHasAshlarReal;
         uniform float uHasMossTex;
         uniform float uHasTerrainMaps;
         uniform float uHasCliffV2Maps;
         uniform vec3 uHazeColor;
         uniform float uHazeDensity;
         uniform float uForestTone;
         uniform float uHighlightActive;
         uniform vec3 uHighlightMin;
         uniform vec3 uHighlightMax;
         uniform vec3 uHighlightColor;
         uniform float uBuildClipMax;
         uniform float uBuildClipMin;
         uniform float uBuildAxis;
         uniform float uCourseHeight;
         uniform float uCourseFrontier;
         uniform float uDetachClipMax;
         uniform float uDetachFrontier;
         uniform float uFadeAlpha;
         uniform float uWeatherBias;
         uniform float uMossBias;
         uniform float uWetness;
         uniform float uFreshOnly;
         uniform float uExtraWeather;
         varying vec3 vStonePos;
         varying vec3 vStoneNorm;
         varying vec3 vWorldPos3;
         ${GLSL_NOISE_AND_HELPERS}`
      )
      .replace(
        "#include <color_fragment>",
        `#include <color_fragment>
         float frontierChisel = applyCourseSteppedClipping(
           vStonePos,
           uBuildClipMax,
           uBuildClipMin,
           uBuildAxis,
           uCourseHeight,
           uCourseFrontier,
           uDetachClipMax,
           uDetachFrontier,
           uFadeAlpha
         );
         vec3 nStone = gl_FrontFacing ? vStoneNorm : -vStoneNorm;
         vec3 bwTri = pow(abs(nStone), vec3(4.0));
         bwTri /= max(0.0001, bwTri.x + bwTri.y + bwTri.z);
         vec2 domUv = dominantUv(vStonePos, bwTri);
         float macroVar = 0.89 + noise3D(vStonePos * 0.42) * 0.18;

         // Natural roofed-hall & windowless-sanctum daylight occlusion
         float inX = smoothstep(8.4, 6.0, vStonePos.x) * smoothstep(-9.2, -7.2, vStonePos.x);
         float inZ = 1.0 - smoothstep(3.3, 4.5, abs(vStonePos.z));
         float inY = smoothstep(0.5, 1.2, vStonePos.y) * smoothstep(6.2, 5.1, vStonePos.y);
         float interiorMask = inX * inZ * inY;
         float sanctumDepth = smoothstep(4.2, -5.8, vStonePos.x);
         float cornerCeilAO = smoothstep(3.7, 5.5, vStonePos.y) * 0.30 + smoothstep(2.1, 3.6, abs(vStonePos.z)) * 0.24;
         float interiorAO = 1.0 - interiorMask * clamp((0.16 + sanctumDepth * 0.48 + cornerCeilAO) * uAoStrength, 0.0, 0.74);

         ${
           variant === 1
             ? `// Courtyard & terrace ashlar sandstone flagstones with localized joint moss & settling patina
                vec3 sFine = triplanarColor(uBlockDiff, vStonePos, bwTri, 0.62);
                vec3 sWarm = texture2D(uGrainDiff, domUv * 0.85).rgb;
                vec3 baseTex = pow(mix(sFine, sWarm, 0.36), vec3(1.12));
                vec2 slabCell = floor(vStonePos.xz / vec2(0.86, 0.60));
                float slabRnd = fract(sin(dot(slabCell, vec2(41.3, 289.1))) * 43758.5453);
                vec3 warmSlab = vec3(1.09, 0.98, 0.86);
                vec3 coolSlab = vec3(0.84, 0.82, 0.80);
                vec2 cellFrac = abs(fract(vStonePos.xz / vec2(0.86, 0.60)) - 0.5);
                float jointLine = smoothstep(0.465, 0.50, max(cellFrac.x, cellFrac.y)) * smoothstep(0.55, 0.85, abs(nStone.y));
                vec3 flagCol = baseTex * mix(coolSlab, warmSlab, slabRnd) * macroVar * (1.0 - jointLine * 0.44);
                float pavingWeather = clamp(uWeatheringMix + uWeatherBias * smoothstep(0.0, 0.18, uWeatheringMix), 0.0, 1.0);
                // Pale grey survey slabs with rain-darkened individual beds.
                vec3 lime = vec3(dot(flagCol,vec3(.27,.61,.12))) * vec3(1.10,1.04,.98);
                flagCol = mix(flagCol, lime * (.82+.53*slabRnd), pavingWeather*.77*(1.-interiorMask));
                float mossCluster = fbm3D(vStonePos * 0.85 + vec3(2.1, 0.0, 5.4));
                float dampEdge = (1.0-smoothstep(-4.5,0.,vStonePos.z)) * uBioNorthDamp + uBioLedgeCrevice * 0.65 + uMossBias * 0.35 * smoothstep(0.0, 0.15, uMossAmount);
                float cleanedFactor = 1.0 - uCleaningMask * 0.48;
                float jointMoss = clamp(dampEdge * cleanedFactor, 0.0, 1.0)
                  * (jointLine * 0.92 + smoothstep(0.56, 0.82, mossCluster) * 0.42)
                  * (1.0 - interiorMask);
                vec3 mossCol1 = mix(vec3(0.14, 0.21, 0.07), triplanarColor(uMossTex, vStonePos, bwTri, 0.72), uHasMossTex * 0.76);
                flagCol = mix(flagCol, mossCol1, clamp(jointMoss, 0.0, 0.72));
                flagCol *= mix(1.0, 0.80, clamp(uWetness, 0.0, 1.0) * 0.65);
                diffuseColor.rgb *= flagCol * interiorAO;`
             : variant === 2 || variant === 6
             ? `// Stratified Upper Vindhyan quartzitic sandstone cliffs: sharp horizontal bedding, vertical fissures & non-uniform moss
                vec3 rMacro = triplanarColor(uRockDiff, vStonePos, bwTri, 0.26);
                vec3 rMicro = texture2D(uRockDiff, domUv * 1.18 + vec2(0.37, 0.19)).rgb;
                vec3 rMacroRA = triplanarColor(uRockRoughAo, vStonePos, bwTri, 0.26);
                vec3 rockCol = pow(mix(rMacro, rMicro, 0.40), vec3(1.16));
                vec3 cliffSurvey = triplanarColor(uCliffRealDiff, vStonePos, bwTri, 0.25);
                rockCol = mix(rockCol, pow(max(cliffSurvey, vec3(0.02)), vec3(0.88)), uHasCliffReal * 0.62);
                vec3 cliffV2 = triplanarColor(uCliffV2Albedo, vStonePos, bwTri, 0.24);
                vec3 cliffV2RA = triplanarColor(uCliffV2RoughAo, vStonePos, bwTri, 0.24);
                rockCol = mix(rockCol, pow(max(cliffV2, vec3(0.02)), vec3(0.95)), uHasCliffV2Maps * 0.72);
                float texAO = mix(rMacroRA.g, cliffV2RA.g, uHasCliffV2Maps);
                float geomCurv = clamp(length(fwidth(nStone)) * 1.75, 0.0, 0.48);
                float overhang = clamp(-nStone.y * 0.50 + 0.05, 0.0, 0.46);
                // Sharp stepped horizontal sedimentary bedding strata & vertical tectonic cracks
                float bedWave = vStonePos.y * 5.4 + fbm3D(vec3(vStonePos.x * 0.18, vStonePos.y * 0.25, vStonePos.z * 0.18)) * 2.6;
                float strataSharp = 0.78 + 0.28 * smoothstep(-0.35, 0.55, sin(bedWave)) - 0.16 * smoothstep(0.90, 0.99, abs(sin(bedWave * 1.5)));
                float fissureCrack = smoothstep(0.76, 0.94, fbm3D(vec3(vStonePos.x * 0.85, vStonePos.y * 0.22, vStonePos.z * 0.85)));
                float ledgeMask = smoothstep(0.38, 0.86, nStone.y);
                float dampLedge = fbm3D(vStonePos * 0.95 + vec3(4.2, 1.1, 2.7));
                float lichenPatch = smoothstep(0.46, 0.78, dampLedge) * (ledgeMask * 0.85 + (1.-smoothstep(-.8,-.2,nStone.z)) * 0.35);
                vec3 ironOchre = mix(vec3(1.0), vec3(1.16, 0.98, 0.80), smoothstep(0.35, 0.78, noise3D(vStonePos * 0.35)) * 0.42);
                vec3 cliffMossCol = mix(vec3(0.22, 0.29, 0.11), triplanarColor(uMossTex, vStonePos, bwTri, 0.52), uHasMossTex * 0.68);
                vec3 weatheredCol = mix(rockCol * ironOchre, cliffMossCol, clamp(lichenPatch * (0.24 + uBioLedgeCrevice * 0.56), 0.0, 0.72));
                vec3 fissureAO = mix(vec3(0.20, 0.15, 0.12), vec3(1.0), clamp(texAO * (1.0 - geomCurv * 0.68 * uAoStrength) * (1.0 - overhang * 0.70) * (1.0 - fissureCrack * 0.38), 0.14, 1.0));
                float beddingBreak = abs(sin(bedWave*.5 + dampLedge*.47));
                float lipShadow = mix(.44,1.,smoothstep(.025,.18,beddingBreak));
                float ledgeGrowth = smoothstep(.54,.81,dampLedge)*ledgeMask;
                weatheredCol = mix(weatheredCol*vec3(.77,.71,.65),vec3(.046,.106,.018),ledgeGrowth*.78);
                diffuseColor.rgb *= weatheredCol * strataSharp * fissureAO * macroVar * lipShadow;`
             : variant === 3 || variant === 5
             ? `// Real Gyaraspur twin-hill topography, stratified rocky slopes, Vindhyan forest floor & Malwa valley fields
                vec2 tSpan = max(vec2(1.0), uTerrainBoundsXZ.zw - uTerrainBoundsXZ.xy);
                vec2 tUv = clamp((vStonePos.xz - uTerrainBoundsXZ.xy) / tSpan, vec2(0.001), vec2(0.999));
                vec3 gMacro = triplanarColor(uGroundDiff, vStonePos, bwTri, 0.20);
                vec3 gMicro = texture2D(uGroundDiff, domUv * 0.78 + vec2(0.21, 0.63)).rgb;
                vec3 gRA = triplanarColor(uGroundRoughAo, vStonePos, bwTri, 0.20);
                vec3 rockNear = triplanarColor(uRockDiff, vStonePos, bwTri, 0.22);
                float steepSlope = 1.0 - smoothstep(0.45, 0.86, nStone.y);
                vec3 rockEarth = mix(pow(mix(gMacro, gMicro, 0.44), vec3(1.22)) * vec3(0.76, 0.69, 0.57), rockNear * vec3(0.72, 0.66, 0.60), steepSlope * 0.72);
                float f1 = fbm3D(vStonePos * 0.08);
                float f2 = noise3D(vStonePos * 0.42 + vec3(3.1, 1.7, 2.4));
                float scrubMask = smoothstep(0.20, 0.68, f1 * 0.65 + f2 * 0.35) * smoothstep(0.26, 0.76, nStone.y);
                vec3 dryOlive = mix(vec3(0.11, 0.15, 0.05), vec3(0.20, 0.22, 0.08), f2);
                vec3 lushGreen = mix(vec3(0.032, 0.095, 0.016), vec3(0.095, 0.175, 0.028), f2);
                vec3 scrubCol = mix(dryOlive, lushGreen, uForestTone);
                vec3 procCol = mix(rockEarth, scrubCol, clamp(scrubMask * 0.82, 0.0, 0.88));

                // Malwa valley patchwork farmlands & Gyaraspur basin below terrace
                float distXZ = length(vStonePos.xz);
                float valleyMask = smoothstep(55.0, 145.0, distXZ) * (1.0 - smoothstep(-10.0, 8.0, vStonePos.y));
                vec2 fieldCell = floor(vStonePos.xz * 0.024);
                float fieldHash = fract(sin(dot(fieldCell, vec2(127.1, 311.7))) * 43758.5453);
                vec3 fieldCol = fieldHash < 0.56
                  ? mix(vec3(0.052, 0.135, 0.026), vec3(0.125, 0.215, 0.042), fieldHash / 0.56)
                  : mix(vec3(0.245, 0.195, 0.085), vec3(0.092, 0.155, 0.034), (fieldHash - 0.56) / 0.44);
                procCol = mix(procCol, fieldCol, valleyMask * 0.72);

                // Blend baked real DEM terrain albedo + splat map when provided by environment-artist
                // splat RGBA: R=bedrock, G=grass/fields, B=forest humus, A>0.75=Gyaraspur Talab water, 0.25..0.65=footpaths
                vec3 mapAlbedo = texture2D(uTerrainAlbedo, tUv).rgb;
                vec4 splat = texture2D(uTerrainSplat, tUv);
                vec3 splatDetail = mix(rockEarth, scrubCol, clamp(splat.g * 0.9, 0.0, 1.0));
                splatDetail = mix(splatDetail, rockNear * vec3(0.75, 0.68, 0.62), clamp(splat.r * 0.85, 0.0, 1.0));
                float pathMask = smoothstep(0.24, 0.36, splat.a) * (1.0 - smoothstep(0.58, 0.70, splat.a));
                float waterMask = smoothstep(0.74, 0.82, splat.a);
                splatDetail = mix(splatDetail, vec3(0.54, 0.45, 0.34), pathMask * 0.55);
                float nearDetailBlend = 1.0 - smoothstep(18.0, 110.0, distXZ);
                vec3 realTerrainCol = mix(mapAlbedo, mapAlbedo * (0.58 + 0.72 * splatDetail), 0.35 + nearDetailBlend * 0.45);
                // Distant Gyaraspur Talab valley tank water sheen
                vec3 waterCol = mix(vec3(0.11, 0.22, 0.29), uHazeColor * 0.72, 0.38);
                realTerrainCol = mix(realTerrainCol, waterCol, waterMask * 0.85);
                // The regional map alone resolves only about two metres per texel.
                float nearLand = nearDetailBlend * (1.0 - max(pathMask, waterMask));
                float grassCover = smoothstep(0.33, 0.69, f1 * .53 + f2 * .47)
                  * smoothstep(.43, .84, nStone.y);
                vec3 turf = mix(scrubCol, vec3(.125,.235,.044), .42) * (.68 + gMacro.g * 1.4);
                vec3 slopeCol = mix(rockEarth, turf, grassCover);
                float bedding = vStonePos.y * 4.3 + f1 * 2.1 + f2 * .7;
                float seam = smoothstep(.72, 1., cos(bedding));
                vec3 ledge = rockNear * vec3(.72,.58,.52) * (1. - .46*seam);
                slopeCol = mix(slopeCol, ledge, steepSlope * .86);
                vec3 soilCol = mix(procCol, mix(realTerrainCol, slopeCol, nearLand * .78), uHasTerrainMaps);
                // Local photometric field, masked to natural ground and canopy.
                vec2 relUv = vStonePos.xz / 96.0 + 0.5;
                vec4 sampleLand = texture2D(uTerrainNormal,clamp(relUv,0.0,1.0));
                float surveyEdge = 1.0 - smoothstep(0.38,0.49,max(abs(relUv.x-0.5),abs(relUv.y-0.5)));
                float survey = uFieldAvailable * surveyEdge * (1.0-waterMask);
                float grain = noise3D(vStonePos * 2.6);
                float flank = smoothstep(0.32,0.83,nStone.y+.24*(grain-.5));
                vec3 soilGreen = mix(vec3(.022,.066,.014),vec3(.123,.257,.056),f2);
                vec3 regolith = mix(rockNear * vec3(.65,.53,.5),vec3(.1,.067,.054),.52) * (.68+.26*seam+.18*grain);
                float slopeTurf = smoothstep(.26,.87,nStone.y+.25*(grain-.5)) * (.55+.45*smoothstep(.24,.59,f2));
                float bankGreen = smoothstep(10.,15.,vStonePos.z) * (1.-smoothstep(20.,25.,vStonePos.z));
                vec3 hill = mix(regolith,soilGreen, max(slopeTurf,bankGreen*.91));
                vec3 plant = pow(clamp(sampleLand.rgb,vec3(.018),vec3(.62)),vec3(2.36)) * vec3(.72,.8,.55);
                vec3 mineral = mix(plant,rockNear*vec3(.54,.42,.38),.44);
                vec3 natural = mix(mineral,plant,flank);
                float maskLand = smoothstep(.12,.86,sampleLand.a);
                vec3 surveyCol = mix(mix(soilCol,hill,.94),natural,maskLand*.66);
                // Keep the vertical cut bank mineral, grass on level shelves.
                float cutBank=(1.-smoothstep(.30,.69,nStone.y))*smoothstep(4.,9.,-vStonePos.z);
                surveyCol=mix(surveyCol,regolith*vec3(1.08,.93,.94),cutBank*.90);
                surveyCol *= (.42+.46*gMicro.g+.18*f2+.55*grain);
                soilCol = mix(soilCol,surveyCol,survey);
                float farHills=smoothstep(49.,135.,distXZ)*(1.-waterMask);
                float thicket=smoothstep(.27,.74,.50*f1+.32*f2+.18*grain);
                vec3 hills=mix(vec3(.033,.073,.023),vec3(.112,.198,.071),thicket);
                soilCol=mix(soilCol,hills,farHills*mix(.78,.16,valleyMask));
                soilCol*=1.+farHills*(grain-.5)*.34;
                soilCol *= (0.55 + 0.45 * gRA.g) * macroVar;
                diffuseColor.rgb *= soilCol;`
             : variant === 4
             ? `// 1934-36 Gwalior State coursed ashlar repair piers (rectified real survey ashlar_repair_1935 + lime mortar courses)
                vec3 aBase = triplanarColor(uBlockDiff, vStonePos, bwTri, 0.82);
                vec3 aSurvey = triplanarColor(uAshlarRepairDiff, vStonePos, bwTri, 0.72);
                vec3 ashlarCol = mix(pow(aBase, vec3(1.08)), pow(aSurvey, vec3(1.04)), uHasAshlarReal * 0.78);
                float courseY = abs(fract(vStonePos.y / 0.24) - 0.5);
                float courseRow = floor(vStonePos.y / 0.24);
                float horizCoord = (bwTri.x >= bwTri.z ? vStonePos.z : vStonePos.x) + mod(courseRow, 2.0) * 0.20;
                float jointX = abs(fract(horizCoord / 0.40) - 0.5);
                float mortarMask = max(smoothstep(0.45, 0.50, courseY), smoothstep(0.46, 0.50, jointX)) * (1.0 - smoothstep(0.65, 0.90, abs(nStone.y)));
                ashlarCol = mix(ashlarCol * (0.92 + 0.14 * noise3D(vec3(floor(horizCoord / 0.40), courseRow, 1.0))), vec3(0.66, 0.63, 0.58), mortarMask * 0.52);
                diffuseColor.rgb *= ashlarCol * macroVar * interiorAO;`
             : `// Carved Malwa sandstone: fresh/weathered survey PBR + 5 spatially-localized biological/weathering channels
                float freshGate = 1.0 - uFreshOnly;
                float weatherPhaseGate = smoothstep(0.0, 0.18, uWeatheringMix);
                float mossPhaseGate = smoothstep(0.0, 0.15, uMossAmount);
                float effWeather = clamp((uWeatheringMix + uExtraWeather + uWeatherBias * weatherPhaseGate) * freshGate, 0.0, 1.0);
                float effErosion = clamp((uErosionMicro + uExtraWeather * 0.4 + uWeatherBias * 0.5 * weatherPhaseGate) * freshGate, 0.0, 1.0);
                float effStreak = clamp((uStreakAmount * uBioMonsoonAlgae + uExtraWeather * 0.30 + uMossBias * 0.25 * mossPhaseGate) * freshGate, 0.0, 1.0);
                float compBioNorth = clamp(uBioNorthDamp + uMossBias * 0.55 * mossPhaseGate, 0.0, 1.0);
                float compBioLedge = clamp(uBioLedgeCrevice + uMossBias * 0.65 * mossPhaseGate, 0.0, 1.0);
                float compBioLichen = clamp(uBioLichenUpper + uMossBias * 0.45 * mossPhaseGate, 0.0, 1.0);

                vec3 sFine = triplanarColor(uStoneDiff, vStonePos, bwTri, 1.85);
                vec3 sWarm = texture2D(uGrainDiff, domUv * 0.82).rgb;
                vec3 baseFresh = pow(mix(sFine, sWarm, 0.44), vec3(1.14));
                vec3 surveyFresh = pow(triplanarColor(uFreshDiff, vStonePos, bwTri, 0.72), vec3(1.05));
                vec3 freshCol = mix(baseFresh, mix(baseFresh, surveyFresh, 0.64), uUseSurveyTex);

                vec3 surveyWeath = pow(triplanarColor(uWeatheredDiff, vStonePos, bwTri, 0.65), vec3(1.07));
                vec3 darkPatina = baseFresh * vec3(0.75, 0.71, 0.69);
                vec3 weathCol = mix(darkPatina, mix(darkPatina, surveyWeath, 0.74), uUseSurveyTex);

                // Non-uniform 3D spatial weathering modulation (sun-baked vs sheltered faces)
                float weatherPatch = 0.68 + 0.52 * fbm3D(vStonePos * 0.38 + vec3(5.2, 1.4, 3.8));
                float localWeather = clamp(effWeather * weatherPatch, 0.0, 1.0);
                vec3 stoneCol = mix(freshCol, weathCol, localWeather);

                // Individual hand-dressed dry-jointed ashlar block color variation
                vec3 blkCell = floor(vStonePos / vec3(0.72, 0.26, 0.72));
                float blkHash = hash31(blkCell);
                vec3 blkTint = blkHash < 0.35
                  ? mix(vec3(0.88, 0.84, 0.80), vec3(1.00, 0.96, 0.91), blkHash / 0.35)
                  : mix(vec3(1.00, 0.96, 0.91), vec3(1.07, 0.95, 0.82), (blkHash - 0.35) / 0.65);
                float courseTint = 0.94 + 0.07 * sin(vStonePos.y * 3.1 + noise3D(vStonePos * 0.55) * 2.0);

                // Cavity/crevice AO + gradual edge micro-erosion darkening
                float curv = clamp(length(fwidth(nStone)) * 1.65, 0.0, 0.46);
                float undercut = clamp(-nStone.y * 0.42 + 0.04, 0.0, 0.40);
                vec3 creviceTint = mix(vec3(1.0), vec3(0.34, 0.25, 0.17), clamp((curv + undercut) * (0.85 + effErosion * 0.35) * uAoStrength, 0.0, 0.68));

                // 1) Lower plinth capillary splash & pale mineral salt efflorescence (uBioBaseSplash)
                float lowZone = 1.0 - smoothstep(0.05, 1.95, vStonePos.y);
                float splashDark = 1.0 - (1.0 - smoothstep(0.0, 0.78, vStonePos.y)) * (0.12 + uBioBaseSplash * 0.22 * freshGate);
                float saltMask = smoothstep(0.56, 0.82, fbm3D(vStonePos * 1.9)) * smoothstep(0.45, 1.25, vStonePos.y) * lowZone * uBioBaseSplash * 0.22 * freshGate;

                // 2) Vertical monsoon rainwater drip channels (uBioMonsoonAlgae * uStreakAmount)
                float exteriorExpose = 1.0 - interiorMask * 0.88;
                float streakFbm = fbm3D(vec3(vStonePos.x * 2.1, vStonePos.y * 0.14, vStonePos.z * 2.1));
                float streakFine = noise3D(vec3(vStonePos.x * 6.4, vStonePos.y * 0.36, vStonePos.z * 6.4));
                float rainChannel = smoothstep(0.47, 0.82, streakFbm * 0.68 + streakFine * 0.32)
                                  * smoothstep(1.0, 6.2, vStonePos.y)
                                  * (1.0 - abs(nStone.y) * 0.48)
                                  * exteriorExpose;
                float cleanedLower = 1.0 - uCleaningMask * (1.0 - smoothstep(4.2, 8.8, vStonePos.y)) * 0.38;
                vec3 streakColor = mix(vec3(1.0), vec3(0.28, 0.26, 0.25), clamp(rainChannel * effStreak * cleanedLower * 0.80, 0.0, 0.74));

                // 3) Damp North-facing & Rock33 shaded dark moss/algae onset (compBioNorth)
                float northShadeBias = smoothstep(0.05, -0.78, nStone.z) * 0.75 + smoothstep(0.0, -5.2, vStonePos.z) * 0.55;
                float dampPatch = fbm3D(vStonePos * 0.92 + vec3(1.4, 3.1, 8.2));
                float northMoss = smoothstep(0.44 - compBioNorth * 0.16, 0.78, dampPatch * (0.55 + northShadeBias * 0.75))
                                * compBioNorth * freshGate * exteriorExpose * cleanedLower;

                // 4) Horizontal balcony ledges, roof-rim crevices & cornice moss mats (compBioLedge)
                float ledgeBias = smoothstep(0.18, 0.82, nStone.y) * 0.90 + curv * 0.65;
                float ledgePatch = fbm3D(vStonePos * 1.45 + vec3(7.3, 2.2, 4.1));
                float ledgeMoss = smoothstep(0.46 - compBioLedge * 0.18, 0.80, ledgePatch * ledgeBias)
                                * compBioLedge * freshGate * exteriorExpose * cleanedLower;

                // 5) Upper shikhara ribs & amalaka pale sage-jade crustose lichen (compBioLichen)
                float upperHeight = smoothstep(5.6, 10.2, vStonePos.y);
                float lichenColony = fbm3D(vStonePos * 1.35 + vec3(11.1, 4.8, 2.3));
                float upperLichen = smoothstep(0.48 - compBioLichen * 0.16, 0.79, lichenColony)
                                  * upperHeight * compBioLichen * freshGate * exteriorExpose;

                vec3 surveyMoss = pow(triplanarColor(uMossTex, vStonePos, bwTri, 0.72), vec3(1.04));
                vec3 darkDampMossCol = mix(vec3(0.11, 0.17, 0.06), surveyMoss * 0.72, uHasMossTex * 0.55);
                vec3 oliveLedgeMossCol = mix(vec3(0.20, 0.27, 0.10), surveyMoss, uHasMossTex * 0.75);
                vec3 paleSageLichenCol = mix(vec3(0.46, 0.51, 0.39), surveyMoss * vec3(1.18, 1.22, 1.12), uHasMossTex * 0.50);

                vec3 litStone = stoneCol * blkTint * macroVar * courseTint * splashDark * creviceTint * streakColor;
                // Monsoon-darkened capstones above the warm sheltered plinth.
                float exposedBed = smoothstep(2.6,7.2,vStonePos.y+.7*(blkHash-.5))*exteriorExpose;
                float patina = clamp(localWeather*(.45+.55*exposedBed)*(.68+.48*streakFbm),0.,1.);
                litStone *= mix(vec3(1.),vec3(.44,.51,.59)*(.78+.48*blkHash),patina);
                litStone = mix(litStone, vec3(0.84, 0.81, 0.76), saltMask);
                litStone = mix(litStone, darkDampMossCol, clamp(northMoss * 0.76, 0.0, 0.68));
                litStone = mix(litStone, oliveLedgeMossCol, clamp(ledgeMoss * 0.78, 0.0, 0.72));
                litStone = mix(litStone, paleSageLichenCol, clamp(upperLichen * 0.54, 0.0, 0.50));
                litStone *= mix(1.0, 0.82, clamp(uWetness, 0.0, 1.0) * 0.58 * exteriorExpose);

                // Freshly chiselled sandstone top-bed accent strictly along active construction course
                if (frontierChisel > 0.01) {
                  litStone = mix(litStone, freshCol * vec3(1.12, 1.06, 0.96), frontierChisel * 0.42);
                  if (!gl_FrontFacing) {
                    litStone *= 0.42;
                  }
                }
                diffuseColor.rgb *= litStone * interiorAO;`
         }

         #ifdef HAS_CAVITY
           // Keep exposed edges light and limit darkening in the already shaded hall.
           float recess = smoothstep(0.12, 0.94, vCavity);
           diffuseColor.rgb *= 1.0 - recess * min(uAoStrength, 1.2) * mix(0.34, 0.22, interiorMask);
         #endif
         // Subtle Architectural Element Inspection rim highlight (warm gold, zero clutter)
         diffuseColor.rgb = applyInspectionHighlight(
           diffuseColor.rgb,
           vStonePos,
           nStone,
           cameraPosition,
           uHighlightActive,
           uHighlightMin,
           uHighlightMax,
           uHighlightColor
         );

         // Subtle distance-based aerial perspective haze for distant Gyaraspur terrain & cliffs
         float camDist = length(cameraPosition - vWorldPos3);
         float aerialFade = 1.0 - exp(-max(0.0, camDist - 65.0) * uHazeDensity);
         diffuseColor.rgb = mix(diffuseColor.rgb, uHazeColor, clamp(aerialFade * ${variant === 3 || variant === 5 ? "0.21" : "0.19"}, 0.0, 0.78));`
      )
      .replace(
        "#include <roughnessmap_fragment>",
        `#include <roughnessmap_fragment>
         ${
           variant === 2 || variant === 6
             ? `float rSample = mix(texture2D(uRockRoughAo, domUv * 0.48).r, texture2D(uCliffV2RoughAo, domUv * 0.44).r, uHasCliffV2Maps);
                roughnessFactor = clamp(0.64 + rSample * 0.34, 0.54, 0.98);
                roughnessFactor = mix(roughnessFactor, max(0.32, roughnessFactor * 0.58), clamp(uWetness, 0.0, 1.0));`
             : variant === 3 || variant === 5
             ? `float rSample = texture2D(uGroundRoughAo, domUv * 0.35).r;
                roughnessFactor = clamp(0.78 + rSample * 0.20, 0.70, 0.99);
                roughnessFactor = mix(roughnessFactor, max(0.42, roughnessFactor * 0.65), clamp(uWetness, 0.0, 1.0));`
             : variant === 1 || variant === 4
             ? `float rSample = texture2D(uBlockRough, domUv * 0.62).r;
                roughnessFactor = clamp(roughnessFactor * (0.72 + rSample * 0.40), 0.38, 0.97);
                roughnessFactor = mix(roughnessFactor, max(0.28, roughnessFactor * 0.52), clamp(uWetness, 0.0, 1.0));`
             : `float rFresh = texture2D(uStoneRough, domUv * 1.85).r;
                float rWeath = texture2D(uWeatheredRough, domUv * 0.70).r;
                float rMix = mix(rFresh, mix(rFresh, rWeath, uUseSurveyTex * 0.76), clamp((uWeatheringMix + uExtraWeather + uWeatherBias * smoothstep(0.0, 0.18, uWeatheringMix)) * (1.0 - uFreshOnly), 0.0, 1.0));
                float microPit = noise3D(vStonePos * 14.0) * uErosionMicro * 0.10 * (1.0 - uFreshOnly);
                roughnessFactor = clamp(roughnessFactor * (0.74 + rMix * 0.38) + microPit, 0.34, 0.98);
                roughnessFactor = mix(roughnessFactor, max(0.28, roughnessFactor * 0.54), clamp(uWetness, 0.0, 1.0));`
         }`
      )
      .replace(
        "#include <normal_fragment_maps>",
        `#include <normal_fragment_maps>
         ${
           variant === 2 || variant === 6
             ? `vec3 triDeltaW = mix(
                  triplanarNormalDelta(uRockNor, vStonePos, bwTri, 0.26, 1.38) + triplanarNormalDelta(uRockNor, vStonePos + vec3(1.7, 0.4, 2.3), bwTri, 1.15, 0.85),
                  triplanarNormalDelta(uCliffV2Normal, vStonePos, bwTri, 0.24, 1.42) + triplanarNormalDelta(uRockNor, vStonePos + vec3(1.7, 0.4, 2.3), bwTri, 1.15, 0.70),
                  uHasCliffV2Maps
                );`
             : variant === 3 || variant === 5
             ? `vec3 triDeltaW = triplanarNormalDelta(uGroundNor, vStonePos, bwTri, 0.22, 1.20)
                              + triplanarNormalDelta(uGroundNor, vStonePos + vec3(0.9, 1.3, 0.5), bwTri, 0.82, 0.58);`
             : variant === 1 || variant === 4
             ? `vec3 triDeltaW = triplanarNormalDelta(uBlockNor, vStonePos, bwTri, 0.62, 1.05);`
             : `vec3 triDeltaW = triplanarNormalDelta(uStoneNor, vStonePos, bwTri, 1.85, 0.86)
                              + triplanarNormalDelta(uStoneNor, vStonePos + vec3(0.4, 0.7, 0.2), bwTri, 4.40, 0.34 + uErosionMicro * 0.14);`
         }
         vec3 triDeltaV = (viewMatrix * vec4(triDeltaW, 0.0)).xyz;
         float proxRelief = ${variant === 0 ? "uDetailScale" : "mix(0.84, 1.15, clamp((uDetailScale - 0.62) / 0.80, 0.0, 1.0))"};
         // Keep grain tangent to the carved surface and suppress subpixel shimmer.
         triDeltaV -= normal * dot(normal, triDeltaV);
         float footprint = max(length(dFdx(vStonePos)), length(dFdy(vStonePos)));
         normal = normalize(normal + triDeltaV * proxRelief * mix(1.0, 0.48, smoothstep(0.008, 0.055, footprint)));`
      );
  };

  return mat;
}

/**
 * Alpha-tested translucent botanical foliage material with multi-frequency GPU wind sway
 * and warm sun backlighting. Works cleanly with BOTH UV-mapped .glb leaf cards AND
 * non-UV .mxr/.mxri botanical leaf clusters.
 */
export function createFoliageMaterial({
  sharedUniforms,
  archetype = "canopy", // "canopy" | "jungle" | "scrub" | "grass" | "vine"
  windMultiplier = 1.0,
  alphaCutout = false,
  albedoTex = null,
  alphaTex = null,
  translucencyTex = null,
  courseUniforms = null,
}) {
  const isJungle = archetype === "jungle" || archetype === "vine";
  const isGrass = archetype === "grass";
  const isScrub = archetype === "scrub";
  const hasCustomAlbedo = Boolean(albedoTex);
  const hasCustomAlpha = Boolean(alphaTex);
  const hasCustomTrans = Boolean(translucencyTex);
  const hasCourseClip = Boolean(courseUniforms);
  const buildU = courseUniforms || null;

  const mat = new THREE.MeshStandardMaterial({
    color: 0xffffff,
    roughness: isGrass ? 0.88 : isJungle ? 0.86 : 0.82,
    metalness: 0.0,
    envMapIntensity: 0.24,
    side: THREE.DoubleSide,
    alphaTest: alphaCutout ? 0.38 : 0.0,
  });
  if (alphaCutout) {
    mat.defines = { HAS_QUAD4_UV: 1 };
  }

  const windScaleUniform = { value: Number(windMultiplier || 1.0) };
  mat.userData.windScaleUniform = windScaleUniform;
  if (buildU) mat.userData.courseUniforms = buildU;
  mat.userData.foliageAlbedoUniform = { value: albedoTex || sharedUniforms.uLeafAtlasAlbedo.value };
  mat.userData.foliageAlphaUniform = { value: alphaTex || sharedUniforms.uLeafAtlasAlpha.value };
  mat.userData.foliageTransUniform = { value: translucencyTex || sharedUniforms.uLeafAtlasAlpha.value };
  mat.userData.hasCustomAlbedoUniform = { value: Boolean(albedoTex?.image) ? 1.0 : 0.0 };
  mat.userData.hasCustomAlphaUniform = { value: Boolean(alphaTex?.image) ? 1.0 : 0.0 };
  mat.userData.hasCustomTransUniform = { value: Boolean(translucencyTex?.image) ? 1.0 : 0.0 };
  mat.customProgramCacheKey = () => `maladevi_foliage_wind_v14_${archetype}_${alphaCutout ? 1 : 0}_${hasCourseClip ? 1 : 0}`;

  mat.onBeforeCompile = (shader) => {
    shader.uniforms.uTime = sharedUniforms.uTime;
    shader.uniforms.uWindStrength = sharedUniforms.uWindStrength;
    shader.uniforms.uWindDir = sharedUniforms.uWindDir;
    shader.uniforms.uQualityWindScale = sharedUniforms.uQualityWindScale;
    shader.uniforms.uSunDir = sharedUniforms.uSunDir;
    shader.uniforms.uHazeColor = sharedUniforms.uHazeColor;
    shader.uniforms.uHazeDensity = sharedUniforms.uHazeDensity;
    shader.uniforms.uForestTone = sharedUniforms.uForestTone;
    shader.uniforms.uLeafAtlasAlbedo = hasCustomAlbedo ? mat.userData.foliageAlbedoUniform : sharedUniforms.uLeafAtlasAlbedo;
    shader.uniforms.uLeafAtlasAlpha = hasCustomAlpha ? mat.userData.foliageAlphaUniform : sharedUniforms.uLeafAtlasAlpha;
    shader.uniforms.uLeafTransTex = mat.userData.foliageTransUniform;
    shader.uniforms.uHasLeafAtlas = hasCustomAlbedo ? mat.userData.hasCustomAlbedoUniform : sharedUniforms.uHasLeafAtlas;
    // CRITICAL: When a species supplies its own RGBA albedoMap without a separate alphaMap,
    // force uHasLeafAlpha = 0.0 so the shader cuts out using atlasSample.a of THAT species instead of the shared atlas!
    shader.uniforms.uHasLeafAlpha = hasCustomAlpha
      ? mat.userData.hasCustomAlphaUniform
      : hasCustomAlbedo
      ? { value: 0.0 }
      : sharedUniforms.uHasLeafAlpha;
    shader.uniforms.uHasLeafTrans = mat.userData.hasCustomTransUniform;
    shader.uniforms.uLocalWindMult = windScaleUniform;
    if (hasCourseClip) {
      shader.uniforms.uBuildClipMax = buildU.uBuildClipMax;
      shader.uniforms.uBuildClipMin = buildU.uBuildClipMin;
      shader.uniforms.uBuildAxis = buildU.uBuildAxis;
      shader.uniforms.uCourseHeight = buildU.uCourseHeight;
      shader.uniforms.uCourseFrontier = buildU.uCourseFrontier;
      shader.uniforms.uDetachClipMax = buildU.uDetachClipMax;
      shader.uniforms.uDetachFrontier = buildU.uDetachFrontier;
      shader.uniforms.uFadeAlpha = buildU.uFadeAlpha;
      shader.uniforms.uHighlightActive = sharedUniforms.uHighlightActive;
      shader.uniforms.uHighlightMin = sharedUniforms.uHighlightMin;
      shader.uniforms.uHighlightMax = sharedUniforms.uHighlightMax;
      shader.uniforms.uHighlightColor = sharedUniforms.uHighlightColor;
    }

    shader.vertexShader = shader.vertexShader
      .replace(
        "#include <common>",
        `#include <common>
         uniform float uTime;
         uniform float uWindStrength;
         uniform vec2 uWindDir;
         uniform float uQualityWindScale;
         uniform float uLocalWindMult;
         varying vec3 vLeafWorld;
         varying vec3 vLeafLocal;
         varying vec3 vLeafNorm;
         varying vec2 vLeafCardUv;`
      )
      .replace(
        "#include <begin_vertex>",
        `#include <begin_vertex>
         vLeafLocal = position;
         #if defined(HAS_QUAD4_UV) || defined(USE_UV)
           vLeafCardUv = uv;
           float tipFlutterW = clamp(uv.y, 0.0, 1.0);
         #else
           // Deterministic local-card UV fallback when loaded via non-UV .mxri/.mxr
           vec3 absN = abs(objectNormal);
           vLeafCardUv = absN.y >= absN.x && absN.y >= absN.z
             ? fract(position.xz * 1.45 + 0.5)
             : (absN.x >= absN.z ? fract(position.zy * 1.45 + 0.5) : fract(position.xy * 1.45 + 0.5));
           float tipFlutterW = 1.0;
         #endif

         #ifdef USE_INSTANCING
           vec4 leafW4 = modelMatrix * instanceMatrix * vec4(transformed, 1.0);
           vec3 instOriginW = (modelMatrix * instanceMatrix * vec4(0.0, 0.0, 0.0, 1.0)).xyz;
           vLeafNorm = normalize(mat3(modelMatrix) * mat3(instanceMatrix) * objectNormal);
         #else
           vec4 leafW4 = modelMatrix * vec4(transformed, 1.0);
           vec3 instOriginW = vec3(leafW4.x, 0.0, leafW4.z);
           vLeafNorm = normalize(mat3(modelMatrix) * objectNormal);
         #endif

         float wAmp = uWindStrength * uQualityWindScale * uLocalWindMult;
         if (wAmp > 0.002) {
           // Pin roots/ground attachment; sway increases smoothly with canopy height and quad v=0..1 tip
           float hWeight = ${
             isGrass
               ? "clamp(position.y * 1.4, 0.0, 1.0) * tipFlutterW"
               : isScrub
               ? "clamp(position.y * 0.55, 0.0, 1.0) * (0.35 + 0.65 * tipFlutterW)"
               : "clamp(max(0.0, position.y - 0.8) / 5.5, 0.08, 1.0)"
           };
           float gustPhase = dot(instOriginW.xz, uWindDir) * 0.28 + uTime * 1.15;
           float primarySway = sin(gustPhase) * 0.14 + sin(gustPhase * 0.47 + 1.3) * 0.08;
           float branchWave = sin(uTime * 2.15 + leafW4.x * 0.72 + leafW4.z * 0.65) * 0.055;
           float leafFlutter = sin(uTime * 4.6 + leafW4.x * 3.4 + leafW4.y * 2.9 + leafW4.z * 3.1) * 0.026 * tipFlutterW;
           vec2 swayXZ = uWindDir * ((primarySway + branchWave) * hWeight * wAmp)
                       + vec2(-uWindDir.y, uWindDir.x) * (leafFlutter * wAmp);
           transformed.x += swayXZ.x;
           transformed.z += swayXZ.y;
           transformed.y += leafFlutter * 0.45 * wAmp * hWeight;
         }
         #ifdef USE_INSTANCING
           vLeafWorld = (modelMatrix * instanceMatrix * vec4(transformed, 1.0)).xyz;
         #else
           vLeafWorld = (modelMatrix * vec4(transformed, 1.0)).xyz;
         #endif`
      );

    shader.fragmentShader = shader.fragmentShader
      .replace(
        "#include <common>",
        `#include <common>
         uniform vec3 uSunDir;
         uniform vec3 uHazeColor;
         uniform float uHazeDensity;
         uniform float uForestTone;
         uniform sampler2D uLeafAtlasAlbedo;
         uniform sampler2D uLeafAtlasAlpha;
         uniform sampler2D uLeafTransTex;
         uniform float uHasLeafAtlas;
         uniform float uHasLeafAlpha;
         uniform float uHasLeafTrans;
         varying vec3 vLeafWorld;
         varying vec3 vLeafLocal;
         varying vec3 vLeafNorm;
         varying vec2 vLeafCardUv;
         ${
           hasCourseClip
             ? `uniform float uBuildClipMax;
                uniform float uBuildClipMin;
                uniform float uBuildAxis;
                uniform float uCourseHeight;
                uniform float uCourseFrontier;
                uniform float uDetachClipMax;
                uniform float uDetachFrontier;
                uniform float uFadeAlpha;
                uniform float uHighlightActive;
                uniform vec3 uHighlightMin;
                uniform vec3 uHighlightMax;
                uniform vec3 uHighlightColor;
                ${GLSL_NOISE_AND_HELPERS}`
             : ""
         }
         float leafHash3(vec3 p) {
           p = fract(p * 0.1031);
           p += dot(p, p.yzx + 33.33);
           return fract((p.x + p.y) * p.z);
         }`
      )
      .replace(
        "#include <color_fragment>",
        `#include <color_fragment>
         ${
           hasCourseClip
             ? `applyCourseSteppedClipping(
                  vLeafLocal, uBuildClipMax, uBuildClipMin, uBuildAxis, uCourseHeight, uCourseFrontier, uDetachClipMax, uDetachFrontier, uFadeAlpha
                );`
             : ""
         }
         vec4 atlasSample = vec4(1.0);
         if (uHasLeafAtlas > 0.5) {
           atlasSample = texture2D(uLeafAtlasAlbedo, vLeafCardUv);
         }
         if (${alphaCutout ? "true" : "false"}) {
           if (uHasLeafAlpha > 0.5) {
             float aSample = texture2D(uLeafAtlasAlpha, vLeafCardUv).r;
             if (aSample < 0.36) discard;
           } else if (uHasLeafAtlas > 0.5) {
             if (atlasSample.a < 0.36) discard;
           }
         }

         float lh1 = leafHash3(floor(vLeafWorld * 2.4));
         float lh2 = leafHash3(floor(vLeafWorld * 0.42));
         vec3 nW = gl_FrontFacing ? normalize(vLeafNorm) : -normalize(vLeafNorm);
         float sunTip = smoothstep(-0.32, 0.78, nW.y);

         // Central Indian Vindhyan dry-deciduous palette (Neem, Palash, Teak, hill scrub)
         vec3 deepCanopy = ${
           isGrass
             ? "vec3(0.055, 0.088, 0.022)"
             : isJungle
             ? "vec3(0.012, 0.044, 0.008)"
             : "vec3(0.016, 0.052, 0.010)"
         };
         vec3 midGreen = ${
           isGrass
             ? "vec3(0.145, 0.185, 0.045)"
             : isScrub
             ? "vec3(0.068, 0.125, 0.024)"
             : "vec3(0.042, 0.118, 0.018)"
         };
         vec3 sunOlive = ${
           isGrass
             ? "vec3(0.245, 0.235, 0.068)"
             : "vec3(0.108, 0.195, 0.030)"
         };
         vec3 dryGoldTip = vec3(0.215, 0.190, 0.055);

         vec3 baseLeaf = mix(deepCanopy, midGreen, clamp(0.28 + lh1 * 0.72, 0.0, 1.0));
         baseLeaf = mix(baseLeaf, sunOlive, sunTip * (0.40 + 0.60 * lh2));
         baseLeaf = mix(baseLeaf, dryGoldTip, smoothstep(0.68, 0.96, lh1) * mix(0.45, 0.18, uForestTone));

         if (uHasLeafAtlas > 0.5) {
           baseLeaf = mix(baseLeaf, atlasSample.rgb * mix(vec3(0.88, 0.85, 0.76), vec3(1.02, 1.06, 0.96), uForestTone), 0.78);
         }

         // Warm backlit solar translucency through botanical leaves
         vec3 viewW = normalize(cameraPosition - vLeafWorld);
         float transMask = uHasLeafTrans > 0.5 ? texture2D(uLeafTransTex, vLeafCardUv).r : (0.35 + 0.45 * sunTip);
         float trans = pow(clamp(dot(-viewW, normalize(uSunDir)), 0.0, 1.0), 2.8) * transMask;
         baseLeaf += vec3(0.24, 0.34, 0.06) * trans;

         // Distance aerial perspective haze
         float camDist = length(cameraPosition - vLeafWorld);
         float aerialFade = 1.0 - exp(-max(0.0, camDist - 36.0) * uHazeDensity);
         float foliageShade=.55+.41*lh2+.19*lh1;
         baseLeaf *= vec3(.49,.60,.41)*foliageShade;
         baseLeaf = mix(baseLeaf, uHazeColor, clamp(aerialFade * 0.10, 0.0, 0.50));

         diffuseColor.rgb *= baseLeaf;`
      );
  };

  return mat;
}

/**
 * Wind-synchronized tree bark material matching the primary trunk sway of createFoliageMaterial()
 * so tree branches and leaf canopies never detach during gusts.
 */
export function createBarkMaterial({ sharedUniforms, windMultiplier = 1.0, courseUniforms = null }) {
  const hasCourseClip = Boolean(courseUniforms);
  const buildU = courseUniforms || null;
  const mat = new THREE.MeshStandardMaterial({
    color: 0x5c4734,
    roughness: 0.94,
    metalness: 0.0,
    envMapIntensity: 0.22,
    side: THREE.DoubleSide,
  });
  const windScaleUniform = { value: Number(windMultiplier || 1.0) };
  mat.userData.windScaleUniform = windScaleUniform;
  if (buildU) mat.userData.courseUniforms = buildU;
  mat.customProgramCacheKey = () => `maladevi_vindhyan_bark_v14_${hasCourseClip ? 1 : 0}`;

  mat.onBeforeCompile = (shader) => {
    shader.uniforms.uTime = sharedUniforms.uTime;
    shader.uniforms.uWindStrength = sharedUniforms.uWindStrength;
    shader.uniforms.uWindDir = sharedUniforms.uWindDir;
    shader.uniforms.uQualityWindScale = sharedUniforms.uQualityWindScale;
    shader.uniforms.uLocalWindMult = windScaleUniform;
    shader.uniforms.uBarkAlbedo = sharedUniforms.uBarkAlbedo;
    shader.uniforms.uBarkNormal = sharedUniforms.uBarkNormal;
    shader.uniforms.uHasBarkMaps = sharedUniforms.uHasBarkMaps;
    shader.uniforms.uHazeColor = sharedUniforms.uHazeColor;
    shader.uniforms.uHazeDensity = sharedUniforms.uHazeDensity;
    if (hasCourseClip) {
      shader.uniforms.uBuildClipMax = buildU.uBuildClipMax;
      shader.uniforms.uBuildClipMin = buildU.uBuildClipMin;
      shader.uniforms.uBuildAxis = buildU.uBuildAxis;
      shader.uniforms.uCourseHeight = buildU.uCourseHeight;
      shader.uniforms.uCourseFrontier = buildU.uCourseFrontier;
      shader.uniforms.uDetachClipMax = buildU.uDetachClipMax;
      shader.uniforms.uDetachFrontier = buildU.uDetachFrontier;
      shader.uniforms.uFadeAlpha = buildU.uFadeAlpha;
      shader.uniforms.uHighlightActive = sharedUniforms.uHighlightActive;
      shader.uniforms.uHighlightMin = sharedUniforms.uHighlightMin;
      shader.uniforms.uHighlightMax = sharedUniforms.uHighlightMax;
      shader.uniforms.uHighlightColor = sharedUniforms.uHighlightColor;
    }

    shader.vertexShader = shader.vertexShader
      .replace(
        "#include <common>",
        `#include <common>
         uniform float uTime;
         uniform float uWindStrength;
         uniform vec2 uWindDir;
         uniform float uQualityWindScale;
         uniform float uLocalWindMult;
         varying vec3 vBarkPos;
         varying vec3 vBarkWorld;
         varying vec3 vBarkNorm;`
      )
      .replace(
        "#include <begin_vertex>",
        `#include <begin_vertex>
         vBarkPos = position;
         #ifdef USE_INSTANCING
           vec3 instOriginW = (modelMatrix * instanceMatrix * vec4(0.0, 0.0, 0.0, 1.0)).xyz;
           vBarkNorm = normalize(mat3(instanceMatrix) * objectNormal);
         #else
           vec3 instOriginW = (modelMatrix * vec4(position.x, 0.0, position.z, 1.0)).xyz;
           vBarkNorm = normalize(objectNormal);
         #endif

         float wAmp = uWindStrength * uQualityWindScale * uLocalWindMult;
         if (wAmp > 0.002) {
           float hWeight = clamp(max(0.0, position.y - 0.8) / 5.5, 0.0, 1.0);
           float gustPhase = dot(instOriginW.xz, uWindDir) * 0.28 + uTime * 1.15;
           float primarySway = sin(gustPhase) * 0.14 + sin(gustPhase * 0.47 + 1.3) * 0.08;
           vec2 swayXZ = uWindDir * (primarySway * hWeight * wAmp);
           transformed.x += swayXZ.x;
           transformed.z += swayXZ.y;
         }
         #ifdef USE_INSTANCING
           vBarkWorld = (modelMatrix * instanceMatrix * vec4(transformed, 1.0)).xyz;
         #else
           vBarkWorld = (modelMatrix * vec4(transformed, 1.0)).xyz;
         #endif`
      );

    shader.fragmentShader = shader.fragmentShader
      .replace(
        "#include <common>",
        `#include <common>
         uniform sampler2D uBarkAlbedo;
         uniform sampler2D uBarkNormal;
         uniform float uHasBarkMaps;
         uniform vec3 uHazeColor;
         uniform float uHazeDensity;
         varying vec3 vBarkPos;
         varying vec3 vBarkWorld;
         varying vec3 vBarkNorm;
         ${
           hasCourseClip
             ? `uniform float uBuildClipMax;
                uniform float uBuildClipMin;
                uniform float uBuildAxis;
                uniform float uCourseHeight;
                uniform float uCourseFrontier;
                uniform float uDetachClipMax;
                uniform float uDetachFrontier;
                uniform float uFadeAlpha;
                uniform float uHighlightActive;
                uniform vec3 uHighlightMin;
                uniform vec3 uHighlightMax;
                uniform vec3 uHighlightColor;
                ${GLSL_NOISE_AND_HELPERS}`
             : ""
         }`
      )
      .replace(
        "#include <color_fragment>",
        `#include <color_fragment>
         ${
           hasCourseClip
             ? `applyCourseSteppedClipping(
                  vBarkPos, uBuildClipMax, uBuildClipMin, uBuildAxis, uCourseHeight, uCourseFrontier, uDetachClipMax, uDetachFrontier, uFadeAlpha
                );`
             : ""
         }
         float furrow = 0.78 + 0.26 * sin((vBarkPos.x + vBarkPos.z) * 34.0 + sin(vBarkPos.y * 6.5) * 2.2);
         vec2 bUv = vec2(atan(vBarkNorm.z, vBarkNorm.x) * 0.65, vBarkPos.y * 0.55);
         vec3 barkCol = vec3(furrow);
         if (uHasBarkMaps > 0.5) {
           vec3 texB = texture2D(uBarkAlbedo, bUv).rgb;
           barkCol = mix(barkCol, texB * 1.25, 0.78);
         }
         float camDist = length(cameraPosition - vBarkWorld);
         float aerialFade = 1.0 - exp(-max(0.0, camDist - 38.0) * uHazeDensity);
         diffuseColor.rgb = mix(diffuseColor.rgb * barkCol, uHazeColor, clamp(aerialFade * 0.62, 0.0, 0.68));`
      );
  };

  return mat;
}

/**
 * Timber/bamboo scaffolding material supporting course-stepped rising & top-down dismantling.
 */
export function createTimberMaterial({ sharedUniforms, courseUniforms = null }) {
  const buildU = courseUniforms || createCourseBuildUniforms();
  const mat = new THREE.MeshStandardMaterial({
    color: 0x9b7245,
    roughness: 0.87,
    metalness: 0.0,
    envMapIntensity: 0.24,
    side: THREE.DoubleSide,
  });
  mat.userData.courseUniforms = buildU;
  mat.customProgramCacheKey = () => "maladevi_timber_bamboo_v14";

  mat.onBeforeCompile = (shader) => {
    shader.uniforms.uBuildClipMax = buildU.uBuildClipMax;
    shader.uniforms.uBuildClipMin = buildU.uBuildClipMin;
    shader.uniforms.uBuildAxis = buildU.uBuildAxis;
    shader.uniforms.uCourseHeight = buildU.uCourseHeight;
    shader.uniforms.uCourseFrontier = buildU.uCourseFrontier;
    shader.uniforms.uDetachClipMax = buildU.uDetachClipMax;
    shader.uniforms.uDetachFrontier = buildU.uDetachFrontier;
    shader.uniforms.uFadeAlpha = buildU.uFadeAlpha;
    shader.uniforms.uHighlightActive = sharedUniforms.uHighlightActive;
    shader.uniforms.uHighlightMin = sharedUniforms.uHighlightMin;
    shader.uniforms.uHighlightMax = sharedUniforms.uHighlightMax;
    shader.uniforms.uHighlightColor = sharedUniforms.uHighlightColor;

    shader.vertexShader = shader.vertexShader
      .replace("#include <common>", "#include <common>\nvarying vec3 vWoodPos;\nvarying vec3 vWoodNorm;")
      .replace(
        "#include <begin_vertex>",
        "#include <begin_vertex>\nvWoodPos = position;\nvWoodNorm = normalize(objectNormal);"
      );
    shader.fragmentShader = shader.fragmentShader
      .replace(
        "#include <common>",
        `#include <common>
         uniform float uBuildClipMax;
         uniform float uBuildClipMin;
         uniform float uBuildAxis;
         uniform float uCourseHeight;
         uniform float uCourseFrontier;
         uniform float uDetachClipMax;
         uniform float uDetachFrontier;
         uniform float uFadeAlpha;
         uniform float uHighlightActive;
         uniform vec3 uHighlightMin;
         uniform vec3 uHighlightMax;
         uniform vec3 uHighlightColor;
         varying vec3 vWoodPos;
         varying vec3 vWoodNorm;
         ${GLSL_NOISE_AND_HELPERS}`
      )
      .replace(
        "#include <color_fragment>",
        `#include <color_fragment>
         applyCourseSteppedClipping(
           vWoodPos, uBuildClipMax, uBuildClipMin, uBuildAxis, uCourseHeight, uCourseFrontier, uDetachClipMax, uDetachFrontier, uFadeAlpha
         );
         float grain = 0.86 + 0.16 * sin((vWoodPos.x + vWoodPos.z) * 42.0 + sin(vWoodPos.y * 5.0) * 1.4);
         float nodeRing = 1.0 - smoothstep(0.92, 0.99, abs(sin(vWoodPos.y * 8.5))) * 0.24;
         float poleVar = 0.88 + 0.22 * fract(sin(dot(floor(vWoodPos * 1.4), vec3(12.9898, 78.233, 37.719))) * 43758.5453);
         diffuseColor.rgb *= grain * nodeRing * poleVar;
         diffuseColor.rgb = applyInspectionHighlight(
           diffuseColor.rgb, vWoodPos, vWoodNorm, cameraPosition, uHighlightActive, uHighlightMin, uHighlightMax, uHighlightColor
         );`
      );
  };
  return mat;
}

/**
 * General-purpose course-clipped + smoothly-faded PBR material for non-stone timeline components
 * (earth haulage ramps, rope lashings, dark cavities, steel/iron rails, GI railings, concrete, moss).
 * All instances share one compiled WebGL program while owning independent courseUniforms & uFadeAlpha.
 */
export function createCourseClippedStandardMaterial({
  color = 0xb8a898,
  roughness = 0.86,
  metalness = 0.0,
  envMapIntensity = 0.3,
  sharedUniforms,
  courseUniforms = null,
}) {
  const buildU = courseUniforms || createCourseBuildUniforms();
  const mat = new THREE.MeshStandardMaterial({
    color,
    roughness,
    metalness,
    envMapIntensity,
    side: THREE.DoubleSide,
  });
  mat.userData.courseUniforms = buildU;
  mat.customProgramCacheKey = () => "maladevi_clipped_std_v14";

  mat.onBeforeCompile = (shader) => {
    shader.uniforms.uBuildClipMax = buildU.uBuildClipMax;
    shader.uniforms.uBuildClipMin = buildU.uBuildClipMin;
    shader.uniforms.uBuildAxis = buildU.uBuildAxis;
    shader.uniforms.uCourseHeight = buildU.uCourseHeight;
    shader.uniforms.uCourseFrontier = buildU.uCourseFrontier;
    shader.uniforms.uDetachClipMax = buildU.uDetachClipMax;
    shader.uniforms.uDetachFrontier = buildU.uDetachFrontier;
    shader.uniforms.uFadeAlpha = buildU.uFadeAlpha;
    shader.uniforms.uWetness = buildU.uWetness;
    shader.uniforms.uHazeColor = sharedUniforms.uHazeColor;
    shader.uniforms.uHazeDensity = sharedUniforms.uHazeDensity;
    shader.uniforms.uHighlightActive = sharedUniforms.uHighlightActive;
    shader.uniforms.uHighlightMin = sharedUniforms.uHighlightMin;
    shader.uniforms.uHighlightMax = sharedUniforms.uHighlightMax;
    shader.uniforms.uHighlightColor = sharedUniforms.uHighlightColor;

    shader.vertexShader = shader.vertexShader
      .replace(
        "#include <common>",
        `#include <common>
         varying vec3 vStdLocalPos;
         varying vec3 vStdWorldPos;
         varying vec3 vStdNorm;`
      )
      .replace(
        "#include <begin_vertex>",
        `#include <begin_vertex>
         vStdLocalPos = position;
         vStdWorldPos = (modelMatrix * vec4(position, 1.0)).xyz;
         vStdNorm = dot(objectNormal, objectNormal) > 1e-8 ? normalize(objectNormal) : vec3(0.0, 1.0, 0.0);`
      );

    shader.fragmentShader = shader.fragmentShader
      .replace(
        "#include <common>",
        `#include <common>
         uniform float uBuildClipMax;
         uniform float uBuildClipMin;
         uniform float uBuildAxis;
         uniform float uCourseHeight;
         uniform float uCourseFrontier;
         uniform float uDetachClipMax;
         uniform float uDetachFrontier;
         uniform float uFadeAlpha;
         uniform float uWetness;
         uniform vec3 uHazeColor;
         uniform float uHazeDensity;
         uniform float uHighlightActive;
         uniform vec3 uHighlightMin;
         uniform vec3 uHighlightMax;
         uniform vec3 uHighlightColor;
         varying vec3 vStdLocalPos;
         varying vec3 vStdWorldPos;
         varying vec3 vStdNorm;
         ${GLSL_NOISE_AND_HELPERS}`
      )
      .replace(
        "#include <color_fragment>",
        `#include <color_fragment>
         applyCourseSteppedClipping(
           vStdLocalPos, uBuildClipMax, uBuildClipMin, uBuildAxis, uCourseHeight, uCourseFrontier, uDetachClipMax, uDetachFrontier, uFadeAlpha
         );
         float subtleVar = 0.93 + 0.14 * noise3D(vStdLocalPos * 2.2);
         diffuseColor.rgb *= subtleVar * mix(1.0, 0.84, clamp(uWetness, 0.0, 1.0) * 0.45);
         vec3 nStd = gl_FrontFacing ? vStdNorm : -vStdNorm;
         diffuseColor.rgb = applyInspectionHighlight(
           diffuseColor.rgb, vStdLocalPos, nStd, cameraPosition, uHighlightActive, uHighlightMin, uHighlightMax, uHighlightColor
         );
         float camDist = length(cameraPosition - vStdWorldPos);
         float aerialFade = 1.0 - exp(-max(0.0, camDist - 38.0) * uHazeDensity);
         diffuseColor.rgb = mix(diffuseColor.rgb, uHazeColor, clamp(aerialFade * 0.42, 0.0, 0.72));`
      );
  };
  return mat;
}

/**
 * Physically tuned Rayleigh + Mie sky dome with subtly drifting cumulus/cirrus cloud deck.
 */
export function createAtmosphericSkyDome(sharedUniforms) {
  const skyGeo = new THREE.SphereGeometry(4200, 48, 28);
  const skyMat = new THREE.ShaderMaterial({
    side: THREE.BackSide,
    depthWrite: false,
    uniforms: {
      uTopColor: { value: new THREE.Color(0x2a69c7) },
      uMidColor: { value: new THREE.Color(0x6ba7e8) },
      uHorizonColor: { value: new THREE.Color(0xcde0f2) },
      uSunDir: sharedUniforms.uSunDir,
      uTime: sharedUniforms.uTime,
      uCloudCover: { value: 0.42 },
      uCloudOctaves: { value: 4.0 },
      uWarmHorizon: { value: 0.20 },
    },
    vertexShader: /* glsl */ `
      varying vec3 vSkyWorld;
      void main() {
        vec4 wp = modelMatrix * vec4(position, 1.0);
        vSkyWorld = wp.xyz;
        gl_Position = projectionMatrix * viewMatrix * wp;
      }
    `,
    fragmentShader: /* glsl */ `
      uniform vec3 uTopColor;
      uniform vec3 uMidColor;
      uniform vec3 uHorizonColor;
      uniform vec3 uSunDir;
      uniform float uTime;
      uniform float uCloudCover;
      uniform float uCloudOctaves;
      uniform float uWarmHorizon;
      varying vec3 vSkyWorld;

      float sHash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453123); }
      float sNoise(vec2 p) {
        vec2 i = floor(p), f = fract(p);
        f = f * f * (3.0 - 2.0 * f);
        return mix(
          mix(sHash(i), sHash(i + vec2(1.0, 0.0)), f.x),
          mix(sHash(i + vec2(0.0, 1.0)), sHash(i + vec2(1.0, 1.0)), f.x),
          f.y
        );
      }
      float fbmCloud(vec2 p, float octaves) {
        float v = 0.0, a = 0.52;
        mat2 m = mat2(0.8, 0.6, -0.6, 0.8);
        for (int i = 0; i < 4; i++) {
          if (float(i) >= octaves) break;
          v += a * sNoise(p);
          p = m * p * 2.04;
          a *= 0.48;
        }
        return v;
      }

      void main() {
        vec3 dir = normalize(vSkyWorld);
        float h = clamp(dir.y, 0.0, 1.0);
        vec3 col = h < 0.24
          ? mix(uHorizonColor, uMidColor, pow(h / 0.24, 0.82))
          : mix(uMidColor, uTopColor, pow((h - 0.24) / 0.76, 0.72));

        // Mie forward scattering solar aureole & subtle horizon dust band
        vec3 sDir = normalize(uSunDir);
        float sunDot = max(0.0, dot(dir, sDir));
        float horizonGlow = (1.0 - smoothstep(0.0, 0.26, h)) * (0.35 + 0.65 * pow(sunDot, 2.0));
        col += vec3(1.0, 0.88, 0.72) * horizonGlow * uWarmHorizon;
        col += vec3(1.0, 0.95, 0.84) * (pow(sunDot, 14.0) * 0.16 + pow(sunDot, 220.0) * 0.46);

        // Gently drifting sunlit cumulus / high cirrus deck over Vindhyan hills
        if (h > 0.025 && uCloudCover > 0.01) {
          vec2 drift = vec2(uTime * 0.0055, -uTime * 0.0022);
          vec2 cloudUv = dir.xz / (h + 0.17) * 1.08 + vec2(1.3, -0.7) + drift;
          float n = fbmCloud(cloudUv, uCloudOctaves);
          float detail = fbmCloud(cloudUv * 2.3 - drift * 1.4, min(2.0, uCloudOctaves));
          float density = n * 0.76 + detail * 0.24;
          float cMask = smoothstep(0.54 - uCloudCover * 0.14, 0.79, density)
                      * smoothstep(0.025, 0.19, h)
                      * (1.0 - smoothstep(0.65, 0.97, h))
                      * clamp(uCloudCover * 1.15, 0.0, 1.0);
          vec3 cloudShadow = mix(uHorizonColor * 0.84, vec3(0.76, 0.81, 0.88), 0.5);
          vec3 cloudLit = mix(vec3(0.95, 0.96, 0.98), vec3(1.0, 0.94, 0.84), pow(sunDot, 2.0) * 0.45 + uWarmHorizon * 0.35);
          vec3 cloudCol = mix(cloudShadow, cloudLit, smoothstep(0.42, 0.84, density + sunDot * 0.14));
          col = mix(col, cloudCol, cMask * 0.84);
        }

        // Below-horizon soft valley haze continuity
        if (dir.y < 0.0) {
          col = mix(uHorizonColor, uHorizonColor * 0.78, smoothstep(0.0, -0.22, dir.y));
        }

        gl_FragColor = vec4(col, 1.0);
      }
    `,
  });
  return new THREE.Mesh(skyGeo, skyMat);
}
