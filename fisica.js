/* Magnitudes de la solución analítica lineal; unidades SI. */
(function(root){
function estado(p,r,t){
 const w=r.omega, q0=r.qa[0], u0=r.ua[0], A=Math.hypot(q0,u0/w), phase=w*t;
 const q=q0*Math.cos(phase)+u0/w*Math.sin(phase), u=-q0*w*Math.sin(phase)+u0*Math.cos(phase), a=-w*w*q;
 const pend=p.modelo==='pendulo', L=Number(p.L), m=Number(p.m), I=pend?m*L*L:m;
 const x=pend?L*Math.sin(q):q, X=pend?L*Math.sin(A):A;
 const v=pend?L*Math.cos(q)*u:u, ax=pend?L*(Math.cos(q)*a-Math.sin(q)*u*u):a;
 const vmax=(pend?L:1)*w*A, amax=pend?L*w*w*A*Math.cos(A):w*w*A;
 const K=.5*I*u*u, U=.5*I*w*w*q*q;
 return {t,w,T:r.T,f:1/r.T,q,u,a,A,x,X,v,ax,vmax,amax,K,U,E:K+U};
}
const api={estado}; if(typeof module!=='undefined')module.exports=api; else root.Fisica=api;
})(globalThis);
