/** Relative heights in metres, +X east, +Z south. The bank is an interpretation
 * of the slope in DJI_0008, not survey-grade recovery of the stair foundation. */
const ramp = (x, a, b) => {
  const t = Math.max(0, Math.min(1, (x-a)/(b-a)));
  return t*t*(3-2*t);
};

export function fitRidge(positions, stairs) {
  const size = Math.sqrt(positions.length / 3);
  if (!Number.isInteger(size)) return () => 0;
  const axis = Array.from({length:size}, (_, i) => positions[i*3]);
  // The MXRW exporter writes one contiguous group per step including both curbs.
  const steps = [];
  if (stairs?.length === 38 * 612 * 3) {
    for (let i = 0; i < stairs.length; i += 612 * 3) {
      let x0=Infinity, x1=-Infinity, z0=Infinity, z1=-Infinity, bottom=Infinity;
      for (let k=i; k<i+612*3; k+=3) {
        x0=Math.min(x0,stairs[k]); x1=Math.max(x1,stairs[k]);
        z0=Math.min(z0,stairs[k+2]); z1=Math.max(z1,stairs[k+2]);
        bottom=Math.min(bottom,stairs[k+1]);
      }
      steps.push([(x0+x1)/2, (z0+z1)/2, bottom]);
    }
  }
  const changes = new Float32Array(size*size);
  for (let i=0; i<positions.length; i+=3) {
    const x=positions[i], y=positions[i+1], z=positions[i+2];
    if (x < -17 || x > 46 || z > 6 || z < -37) continue;
    const d = -z + .22*Math.sin(x*.55) + .12*Math.sin(x*1.17);
    const weight = ramp(x,-17,-9) * (1-ramp(x,13,21));
    const bench = -2.55*ramp(d,9,12.7)*(1-ramp(d,13,17.8)) + .65*ramp(d,21,30)*(1-ramp(d,30,37));
    let height = y + weight*bench;
    if (x>18.2 && steps.length) {
      let distance=Infinity, base=0;
      for (const [sx,sz,bottom] of steps) {
        const gap = Math.hypot(x-sx,z-sz);
        if (gap<distance) { distance=gap; base=bottom; }
      }
      // Bed the 1.4 m skirt into the hillside, blending to the regional surface.
      const bank = base + .65 - Math.max(0,distance-1.6)*.76;
      const blend = ramp(x,18.2,19.5)*(1-ramp(distance,1.8,11));
      height += (Math.max(height, bank)-height)*blend;
    }
    changes[i/3]=height-y;
    positions[i+1]=height;
  }
  // Use the same grid triangles for gravel, trunks and crowns.
  return (x,z) => {
    if (x < -19 || x > 49 || z > 8 || z < -39) return 0;
    const ix=axis.findIndex(t=>t>x)-1, iz=axis.findIndex(t=>t>z)-1;
    if (ix<0 || iz<0) return 0;
    const u=(x-axis[ix])/(axis[ix+1]-axis[ix]), v=(z-axis[iz])/(axis[iz+1]-axis[iz]);
    const k=ix+size*iz;
    return changes[k]*(1-Math.max(u,v)) + changes[k+size+1]*Math.min(u,v)
      + changes[k+(u>v ? 1 : size)]*Math.abs(u-v);
  };
}
