import * as T from 'three';
const profiles={fire:[0xff7733,1.8,.12],sparks:[0xffcc66,3,.055],rain:[0x8abfff,-7,.045],snow:[0xffffff,-.6,.09],smoke:[0x999999,.7,.2]};
export class Particles {
 constructor(scene,count=1500){
 this.count=count;this.seed=42;this.mode='fire';this.positions=new Float32Array(count*3);this.life=new Float32Array(count);this.velocity=new Float32Array(count*3);
 this.geometry=new T.BufferGeometry();this.geometry.setAttribute('position',new T.BufferAttribute(this.positions,3).setUsage(T.DynamicDrawUsage));
 this.material=new T.PointsMaterial({transparent:true,opacity:.75,depthWrite:false,size:.1});
 this.points=new T.Points(this.geometry,this.material);this.points.frustumCulled=false;scene.add(this.points);this.setMode('off');
 }
 random(){this.seed=(Math.imul(1664525,this.seed)+1013904223)>>>0;return this.seed/4294967296}
 setMode(mode){if(mode!=='off'&&!profiles[mode])throw Error('Unknown effect');this.mode=mode;this.points.visible=mode!=='off';if(mode==='off')return;this.seed=42;const [color,,size]=profiles[mode];this.material.color.setHex(color);this.material.size=size;this.material.blending=['fire','sparks'].includes(mode)?T.AdditiveBlending:T.NormalBlending;for(let i=0;i<this.count;i++){this.spawn(i);this.life[i]*=this.random()}}
 spawn(i){let j=i*3,r=()=>this.random()-.5,fall=profiles[this.mode][1]<0;this.positions[j]=r()*(fall?9:1.2);this.positions[j+1]=fall?5:0.15;this.positions[j+2]=r()*(fall?9:1.2);this.velocity[j]=r()*.7;this.velocity[j+1]=profiles[this.mode][1]*(.6+this.random()*.8);this.velocity[j+2]=r()*.7;this.life[i]=fall?8:1+this.random()*2}
 update(dt){if(this.mode==='off')return;dt=Math.max(0,Math.min(.05,dt));for(let i=0;i<this.count;i++){let j=i*3;this.life[i]-=dt;if(this.life[i]<=0||this.positions[j+1]<0||this.positions[j+1]>7)this.spawn(i);for(let k=0;k<3;k++)this.positions[j+k]+=this.velocity[j+k]*dt;}this.geometry.attributes.position.needsUpdate=true}
 dispose(){this.points.removeFromParent();this.geometry.dispose();this.material.dispose()}
}
