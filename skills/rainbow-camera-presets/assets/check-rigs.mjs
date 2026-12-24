import {PRESETS,presetRig} from './camera-library.mjs';
const results=[];
const dist=(a,b)=>Math.hypot(...a.map((v,i)=>v-b[i]));
for(const p of PRESETS){
 const f=presetRig(p.id),states=Array.from({length:2401},(_,i)=>f(i*p.duration/2400));
 if(states.some(s=>[...s.position,...s.target,s.width,s.hfov].some(v=>!Number.isFinite(v))))throw Error(p.id+' nonfinite');
 const seam=dist(f(0).position,f(p.duration).position);
 const stepJumps=[];const dt=.0001;
 for(const k of p.keys.slice(1,-1)){
  const a=f(k[0]-dt),b=f(k[0]),c=f(k[0]+dt);
  const va=b.position.map((x,i)=>(x-a.position[i])/dt),vb=c.position.map((x,i)=>(x-b.position[i])/dt);
  stepJumps.push(dist(va,vb));
 }
 const scaled=presetRig(p.id,{center:[3,4,5],unit:2,duration:20});
 if(Math.abs(scaled(8).width-2*f(4).width)>1e-10||seam>1e-10)throw Error('Scale/loop contract failed');
 results.push({id:p.id,samples:states.length,loopPositionError:seam,maximumFiniteDifferenceVelocityError:Math.max(...stepJumps),minimumCameraY:Math.min(...states.map(s=>s.position[1])),duration:p.duration});
}
console.log(JSON.stringify(results,null,2));
