/**
 * Spatial 3D Web Audio (HRTF PannerNode) + Era-Evolving Environmental Soundscape
 * + Optional Multilingual Documentary Narration (EN + HI)
 * + Cross-Platform Geospatial AR Helper.
 *
 * Strictly opt-in: NEVER forces autoplay on load; AudioContext initializes only after user interaction.
 */

// Maladevi Temple, Gyaraspur verified survey coordinates (29 Aug 2026 DJI SRT median, Vidisha District, MP)
export const MALADEVI_GEO = {
  lat: 23.658777,
  lon: 78.113668,
  elevationM: 525.6,
};

export class SpatialAudioAndTtsEngine {
  constructor() {
    this.ctx = null;
    this.masterGain = null;
    this.windGain = null;
    this.windFilter = null;
    this.rainGain = null;
    this.droneGain = null;
    this.beaconPanner = null;

    this.speaking = false;
    this.muted = false;
    this.ambienceEnabled = false;
    this.narrationEnabled = false;
    this.weather = "sun";
    this.timelineT = 1.0;

    this._lastNarratedKey = null;
    this._eventTimer = null;
    this._simTimer = null;
    this.onCaption = null;
    this.onSpeakingChange = null;
  }

  ensureContext() {
    if (this.ctx) {
      if (this.ctx.state === "suspended") this.ctx.resume().catch(() => {});
      return;
    }
    const AudioCtx = window.AudioContext || window.webkitAudioContext;
    if (!AudioCtx) return;
    this.ctx = new AudioCtx();

    this.masterGain = this.ctx.createGain();
    this.masterGain.gain.value = this.ambienceEnabled && !this.muted ? 1.0 : 0.0001;
    this.masterGain.connect(this.ctx.destination);

    // 3-second seamless pink-brown noise buffer for hilltop wind & monsoon rain
    const bufferSize = this.ctx.sampleRate * 3;
    const noiseBuffer = this.ctx.createBuffer(1, bufferSize, this.ctx.sampleRate);
    const out = noiseBuffer.getChannelData(0);
    let lastOut = 0;
    for (let i = 0; i < bufferSize; i++) {
      const white = Math.random() * 2 - 1;
      out[i] = (lastOut + 0.022 * white) / 1.022;
      lastOut = out[i];
      out[i] *= 2.1;
    }

    // Layer 1: Vindhyan ridge wind bed
    const windSrc = this.ctx.createBufferSource();
    windSrc.buffer = noiseBuffer;
    windSrc.loop = true;
    this.windFilter = this.ctx.createBiquadFilter();
    this.windFilter.type = "lowpass";
    this.windFilter.frequency.value = 340;
    this.windGain = this.ctx.createGain();
    this.windGain.gain.value = 0.042;
    windSrc.connect(this.windFilter).connect(this.windGain).connect(this.masterGain);
    windSrc.start();

    // Layer 2: Monsoon rain / heavy weather bed
    const rainSrc = this.ctx.createBufferSource();
    rainSrc.buffer = noiseBuffer;
    rainSrc.loop = true;
    const rainFilter = this.ctx.createBiquadFilter();
    rainFilter.type = "bandpass";
    rainFilter.frequency.value = 1520;
    rainFilter.Q.value = 0.65;
    this.rainGain = this.ctx.createGain();
    this.rainGain.gain.value = 0.0;
    rainSrc.connect(rainFilter).connect(this.rainGain).connect(this.masterGain);
    rainSrc.start();

    // Layer 3: Subtle resonant stone-sanctuary warmth (active quietly during completed & protected eras)
    const droneOsc = this.ctx.createOscillator();
    droneOsc.type = "sine";
    droneOsc.frequency.value = 136.1; // Gentle acoustic C# harmonic resonance
    const droneFilter = this.ctx.createBiquadFilter();
    droneFilter.type = "lowpass";
    droneFilter.frequency.value = 260;
    this.droneGain = this.ctx.createGain();
    this.droneGain.gain.value = 0.0;
    droneOsc.connect(droneFilter).connect(this.droneGain).connect(this.masterGain);
    droneOsc.start();

    // 3D HRTF Spatial POI Resonance Beacon (always connected directly to destination)
    this.beaconPanner = this.ctx.createPanner();
    this.beaconPanner.panningModel = "HRTF";
    this.beaconPanner.distanceModel = "inverse";
    this.beaconPanner.refDistance = 2.0;
    this.beaconPanner.maxDistance = 40.0;
    this.beaconPanner.rolloffFactor = 1.2;
    this.beaconPanner.connect(this.ctx.destination);

    this._applyTimelineMix();
    this._startAmbientEventScheduler();
  }

  _startAmbientEventScheduler() {
    if (this._eventTimer) return;
    this._eventTimer = setInterval(() => {
      if (!this.ctx || this.ctx.state !== "running" || !this.ambienceEnabled || this.muted) return;
      const t = this.timelineT;
      if (t >= 0.06 && t <= 0.44) {
        // Subtle distant stone-chisel tap during Pratihara construction phase
        if (Math.random() < 0.62) this._triggerStoneChiselTap();
      } else if (t < 0.06 || (t > 0.44 && t < 0.64) || t >= 0.88) {
        // Gentle Vindhyan ridge birdsong during peaceful pre-construction, active temple, or present day
        if (Math.random() < 0.42) this._triggerHilltopBirdChirp();
      }
    }, 1650);
  }

  _triggerStoneChiselTap() {
    if (!this.ctx || !this.masterGain) return;
    const now = this.ctx.currentTime + Math.random() * 0.25;
    const baseFreq = 1650 + Math.random() * 900;
    const osc = this.ctx.createOscillator();
    const bp = this.ctx.createBiquadFilter();
    const g = this.ctx.createGain();
    osc.type = "triangle";
    osc.frequency.setValueAtTime(baseFreq, now);
    osc.frequency.exponentialRampToValueAtTime(baseFreq * 0.58, now + 0.045);
    bp.type = "bandpass";
    bp.frequency.value = baseFreq;
    bp.Q.value = 3.2;
    g.gain.setValueAtTime(0.0001, now);
    g.gain.exponentialRampToValueAtTime(0.016, now + 0.004);
    g.gain.exponentialRampToValueAtTime(0.0001, now + 0.065);
    osc.connect(bp).connect(g).connect(this.masterGain);
    osc.start(now);
    osc.stop(now + 0.08);
  }

  _triggerHilltopBirdChirp() {
    if (!this.ctx || !this.masterGain) return;
    const now = this.ctx.currentTime + Math.random() * 0.3;
    const startF = 2400 + Math.random() * 900;
    const osc = this.ctx.createOscillator();
    const g = this.ctx.createGain();
    osc.type = "sine";
    osc.frequency.setValueAtTime(startF, now);
    osc.frequency.exponentialRampToValueAtTime(startF * 1.24, now + 0.07);
    osc.frequency.exponentialRampToValueAtTime(startF * 0.92, now + 0.16);
    g.gain.setValueAtTime(0.0001, now);
    g.gain.exponentialRampToValueAtTime(0.009, now + 0.025);
    g.gain.exponentialRampToValueAtTime(0.0001, now + 0.19);
    osc.connect(g).connect(this.masterGain);
    osc.start(now);
    osc.stop(now + 0.22);
  }

  setAmbienceEnabled(enabled) {
    this.ambienceEnabled = Boolean(enabled);
    if (this.ambienceEnabled) {
      this.ensureContext();
    }
    if (this.ctx && this.masterGain) {
      const now = this.ctx.currentTime;
      this.masterGain.gain.setTargetAtTime(this.ambienceEnabled && !this.muted ? 1.0 : 0.0001, now, 0.35);
      this._applyTimelineMix();
    }
    return this.ambienceEnabled;
  }

  setNarrationEnabled(enabled) {
    this.narrationEnabled = Boolean(enabled);
    if (!this.narrationEnabled) {
      this.stopSpeech();
    }
    return this.narrationEnabled;
  }

  setMuted(muted) {
    this.muted = Boolean(muted);
    if (this.muted) this.stopSpeech();
    if (this.ctx && this.masterGain) {
      const now = this.ctx.currentTime;
      this.masterGain.gain.setTargetAtTime(this.ambienceEnabled && !this.muted ? 1.0 : 0.0001, now, 0.25);
    }
    return this.muted;
  }

  setTimelineAmbience(t) {
    const clamped = Math.max(0, Math.min(1, Number(t) || 0));
    this.timelineT = clamped;
    this._applyTimelineMix();
  }

  _applyTimelineMix() {
    if (!this.ctx) return;
    const now = this.ctx.currentTime;
    const t = this.timelineT;
    const isRain = this.weather === "rain";
    const isDecayMonsoon = t >= 0.64 && t <= 0.86;
    const isCompletedSacred = t >= 0.44 && t <= 0.62;
    const isConstruction = t >= 0.06 && t < 0.44;

    const targetWind = isDecayMonsoon ? 0.065 : isConstruction ? 0.036 : 0.044;
    const targetWindFreq = isDecayMonsoon ? 540 : isConstruction ? 390 : 310;
    const targetRain = isRain ? 0.085 : isDecayMonsoon ? 0.026 : 0.0;
    const targetDrone = isCompletedSacred ? 0.007 : 0.0;

    if (this.windGain) this.windGain.gain.setTargetAtTime(targetWind, now, 0.45);
    if (this.windFilter) this.windFilter.frequency.setTargetAtTime(targetWindFreq, now, 0.45);
    if (this.rainGain) this.rainGain.gain.setTargetAtTime(targetRain, now, 0.45);
    if (this.droneGain) this.droneGain.gain.setTargetAtTime(targetDrone, now, 0.6);
  }

  playSpatialChimeAt(pos3d) {
    if (this.muted) return;
    this.ensureContext();
    if (!this.ctx || !this.beaconPanner) return;
    this.beaconPanner.positionX.setValueAtTime(pos3d[0], this.ctx.currentTime);
    this.beaconPanner.positionY.setValueAtTime(pos3d[1] + 1.5, this.ctx.currentTime);
    this.beaconPanner.positionZ.setValueAtTime(pos3d[2], this.ctx.currentTime);

    const now = this.ctx.currentTime;
    for (const [freq, amp, dur] of [
      [528, 0.055, 1.2],
      [792, 0.032, 0.9],
      [1056, 0.018, 0.7],
    ]) {
      const osc = this.ctx.createOscillator();
      const g = this.ctx.createGain();
      osc.type = "sine";
      osc.frequency.setValueAtTime(freq, now);
      g.gain.setValueAtTime(0.0001, now);
      g.gain.exponentialRampToValueAtTime(amp, now + 0.04);
      g.gain.exponentialRampToValueAtTime(0.0001, now + dur);
      osc.connect(g).connect(this.beaconPanner);
      osc.start(now);
      osc.stop(now + dur + 0.05);
    }
  }

  updateListenerFromCamera(camera) {
    if (!this.ctx || !camera) return;
    const l = this.ctx.listener;
    const p = this._tmpPos || (this._tmpPos = camera.position.clone());
    if (typeof camera.getWorldPosition === "function") {
      camera.getWorldPosition(p);
    } else {
      p.copy(camera.position);
    }
    const fwd = camera.getWorldDirection(this._tmpFwd || (this._tmpFwd = p.clone()));
    if (l.positionX) {
      l.positionX.value = p.x;
      l.positionY.value = p.y;
      l.positionZ.value = p.z;
      l.forwardX.value = fwd.x;
      l.forwardY.value = fwd.y;
      l.forwardZ.value = fwd.z;
      l.upX.value = 0;
      l.upY.value = 1;
      l.upZ.value = 0;
    }
  }

  setWeatherAudio(weather) {
    this.weather = weather || "sun";
    this._applyTimelineMix();
  }

  narrateMilestone(text, lang = "en", key = null) {
    if (!this.narrationEnabled || this.muted || !text) return;
    if (key && key === this._lastNarratedKey) return;
    this._lastNarratedKey = key;
    this.speak(text, lang, null);
  }

  speak(text, lang = "en", poiPosition = null) {
    this.stopSpeech();
    if (poiPosition && this.ambienceEnabled) this.playSpatialChimeAt(poiPosition);
    if (this.onCaption) this.onCaption(text);

    if (!("speechSynthesis" in window) || this.muted) {
      this.speaking = false;
      this.onSpeakingChange?.(false);
      this.onCaption?.((lang==="hi"?"केवल पाठ · ":"Captions only · ")+text);
      return;
    }

    const utter = new SpeechSynthesisUtterance(text);
    const voices = window.speechSynthesis.getVoices();
    const targetPrefix = lang === "hi" ? "hi" : "en";
    const match =
      voices.find((v) => v.lang.toLowerCase().startsWith(lang === "hi" ? "hi-in" : "en-in")) ||
      voices.find((v) => v.lang.toLowerCase().startsWith(targetPrefix));
    if (match) utter.voice = match;
    utter.lang = lang === "hi" ? "hi-IN" : "en-IN";
    utter.rate = lang === "hi" ? 0.95 : 0.98;

    utter.onstart = () => {
      this.speaking = true;
      this.onSpeakingChange?.(true);
    };
    utter.onend = () => {
      this.speaking = false;
      this.onSpeakingChange?.(false);
    };
    utter.onerror = (event) => {
      if(!["canceled","interrupted"].includes(event.error))
        this.onCaption?.((lang==="hi"?"आवाज़ उपलब्ध नहीं · ":"Voice unavailable · ")+text);
      this.speaking = false;
      this.onSpeakingChange?.(false);
    };
    window.speechSynthesis.speak(utter);
  }

  stopSpeech() {
    clearTimeout(this._simTimer);
    if ("speechSynthesis" in window) {
      try {
        window.speechSynthesis.cancel();
      } catch {}
    }
    this.speaking = false;
    this.onSpeakingChange?.(false);
  }
}

/**
 * Haversine distance & bearing from user GPS coordinates to Maladevi Temple, Gyaraspur.
 */
export function computeGeospatialOffset(userLat, userLon) {
  const R = 6371000;
  const toRad = (d) => (d * Math.PI) / 180;
  const dLat = toRad(MALADEVI_GEO.lat - userLat);
  const dLon = toRad(MALADEVI_GEO.lon - userLon);
  const a =
    Math.sin(dLat / 2) ** 2 +
    Math.cos(toRad(userLat)) * Math.cos(toRad(MALADEVI_GEO.lat)) * Math.sin(dLon / 2) ** 2;
  const distM = 2 * R * Math.atan2(Math.sqrt(a), Math.sqrt(1 - a));
  const y = Math.sin(dLon) * Math.cos(toRad(MALADEVI_GEO.lat));
  const x =
    Math.cos(toRad(userLat)) * Math.sin(toRad(MALADEVI_GEO.lat)) -
    Math.sin(toRad(userLat)) * Math.cos(toRad(MALADEVI_GEO.lat)) * Math.cos(dLon);
  const bearingDeg = ((Math.atan2(y, x) * 180) / Math.PI + 360) % 360;
  return {
    distanceKm: Number((distM / 1000).toFixed(2)),
    distanceM: Math.round(distM),
    bearingDeg: Math.round(bearingDeg),
    onSite: distM < 350,
  };
}
