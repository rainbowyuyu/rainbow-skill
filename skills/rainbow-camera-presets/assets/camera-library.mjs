// Original product-camera adaptations of Perspective Illusion's lens vocabulary.
// The upstream architectural rig stays level; these product rigs allow pitch.
// Monotone Hermite and log lens/framing interpolation: simcraft (MIT).
export const PRESETS = [
 {id:'01-dolly',title:'透视拉伸',en:'DOLLY REVEAL',duration:10,scene:'single',
  use:'片头揭示 · 产品登场 · 从图纸进入实体',
  idea:'主体尺寸基本不变，长焦逐渐打开为空间；让翼肋的纵深自己说话。',
  source:'长焦压平 → dolly zoom',poster:4.8,
  keys:[[0,0,.10,0,1.22,3,-28,28],[1,0,.10,0,1.21,3.3,-28,28],[4.4,0,.10,0,1.21,62,-28,28],[5.8,0,.10,0,1.20,60,-28,28],[8.9,0,.10,0,1.22,3.4,-28,28],[10,0,.10,0,1.22,3,-28,28]]},
 {id:'02-corners',title:'双侧转角',en:'CORNER TO CORNER',duration:10,scene:'single',
  use:'结构比较 · 两侧接口 · 外观转内部',
  idea:'左侧先压平再展开，穿过正面，右侧再次显出深度。',
  source:'成对 corner view：先窄后宽',poster:2.6,
  keys:[[0,0,.10,0,1.22,4,-34,42],[2.3,0,.10,0,1.18,42,-34,42],[4.6,0,.10,0,1.24,4,34,42],[6.8,0,.10,0,1.18,42,34,42],[8.9,0,.10,0,1.23,4.4,-34,42],[10,0,.10,0,1.22,4,-34,42]]},
 {id:'03-skim',title:'贴面巡航',en:'SURFACE GLIDE',duration:10,scene:'single',
  use:'材料纹理 · 肋板阵列 · 装配路径',
  idea:'从全貌滑向翼尖，再沿结构贴面巡航；抵达翼根时放慢。',
  source:'diagonal and low 的沿面运动适配',poster:4.5,
  keys:[[0,0,.10,0,1.25,38,22,34],[1.8,.27,.105,0,.54,48,-10,19],[4.7,-.25,.105,0,.47,48,-28,24],[6.2,-.35,.11,0,.39,38,-48,35],[8.9,0,.10,0,1.24,38,22,34],[10,0,.10,0,1.25,38,22,34]]},
 {id:'04-crane',title:'俯冲入微',en:'CRANE INTO DETAIL',duration:10,scene:'single',
  use:'全局定位 → 接口特写 · 关键工序 · 受力解释',
  idea:'高位看清轮廓，弧线下降进入翼根；细节有停留，返回仍是一条镜头。',
  source:'high diagonal + 产品特写适配',poster:5.5,
  keys:[[0,0,.10,0,1.29,8,0,79],[2.7,-.08,.105,0,.85,38,-23,62],[5,-.35,.105,0,.33,31,-39,45],[6.2,-.36,.105,0,.32,31,-42,44],[8.9,0,.10,0,1.28,8.5,0,79],[10,0,.10,0,1.29,8,0,79]]},
 {id:'05-low',title:'低位英雄镜头',en:'LOW ANGLE HERO',duration:10,scene:'single',
  use:'机械登场 · 完成组装 · 片尾定格前的抬升',
  idea:'镜头降到板件边缘，用广角放大翼肋层次，再向高处展开。',
  source:'worm’s eye 广角低机位的产品适配',poster:4.3,
  keys:[[0,0,.10,0,1.24,36,38,34],[3.4,0,.10,0,1.40,82,-15,6],[4.8,0,.10,0,1.40,78,-32,7],[7.1,0,.10,0,1.28,50,-52,29],[10,0,.10,0,1.24,36,38,34]]},
 {id:'06-parallax',title:'阵列视差揭示',en:'DEPTH UNFOLD',duration:10,scene:'array',
  use:'零件陈列 · 多方案比较 · 重复结构的空间揭示',
  idea:'三块同样的翼板在长焦下叠合；转动镜头，才看清前后的真实间距。',
  source:'重复物件的深度压缩；静态陈列，不改变工程几何',poster:5.0,
  keys:[[0,0,.10,0,1.72,3,0,10],[1,0,.10,0,1.71,3.3,0,10],[4.3,0,.10,0,2.92,61,-38,39],[5.8,0,.10,0,2.88,58,-44,44],[8.9,0,.10,0,1.72,3.4,0,10],[10,0,.10,0,1.72,3,0,10]]},
];

export function createRig(keys,{duration=keys.at(-1)[0],center=[0,.10,0],unit=1}={}){
 if(!(duration>0&&unit>0)||keys.length<2)throw Error('Positive duration/unit and at least two keys required');
 const baseDuration=keys.at(-1)[0];
 for(let i=0;i<keys.length;i++){
  if(keys[i].length!==8||keys[i].some(v=>!Number.isFinite(v))||keys[i][4]<=0||keys[i][5]<=0||keys[i][5]>=160||(i&&keys[i][0]<=keys[i-1][0]))throw Error('Invalid camera key');
 }
 const times=keys.map(k=>k[0]);
 const values=keys.map(k=>[k[1],k[2],k[3],Math.log(k[4]),Math.log(k[5]),k[6],k[7]]);
 const slopes=values[0].map((_,j)=>{
  const n=times.length,d=[],m=new Array(n).fill(0);
  for(let i=0;i<n-1;i++)d.push((values[i+1][j]-values[i][j])/(times[i+1]-times[i]));
  for(let i=1;i<n-1;i++)m[i]=d[i-1]*d[i]<=0?0:(d[i-1]+d[i])/2;
  for(let i=0;i<n-1;i++){
   if(d[i]===0){m[i]=m[i+1]=0;continue;}
   const a=m[i]/d[i],b=m[i+1]/d[i],h=a*a+b*b;
   if(h>9){const q=3/Math.sqrt(h);m[i]=q*a*d[i];m[i+1]=q*b*d[i];}
  }
  return m;
 });
 return seconds=>{
  const t=Math.max(0,Math.min(duration,seconds))*baseDuration/duration;
  let k=0;while(k<times.length-2&&t>=times[k+1])k++;
  const h=times[k+1]-times[k],u=(t-times[k])/h;
  const h00=2*u**3-3*u*u+1,h10=u**3-2*u*u+u,h01=-2*u**3+3*u*u,h11=u**3-u*u;
  const v=values[k].map((a,j)=>h00*a+h10*h*slopes[j][k]+h01*values[k+1][j]+h11*h*slopes[j][k+1]);
  const target=v.slice(0,3).map((a,j)=>(a-[0,.10,0][j])*unit+center[j]);
  const width=Math.exp(v[3])*unit,hfov=Math.exp(v[4]),distance=width/2/Math.tan(hfov*Math.PI/360),yaw=v[5]*Math.PI/180,pitch=v[6]*Math.PI/180;
  return {target,position:[target[0]+distance*Math.cos(pitch)*Math.sin(yaw),target[1]+distance*Math.sin(pitch),target[2]+distance*Math.cos(pitch)*Math.cos(yaw)],width,hfov,distance,yaw:v[5],pitch:v[6]};
 };
}
export function presetRig(id,options={}){
 const preset=PRESETS.find(p=>p.id===id);if(!preset)throw Error(`Unknown camera preset: ${id}`);
 return createRig(preset.keys,{duration:preset.duration,...options});
}
