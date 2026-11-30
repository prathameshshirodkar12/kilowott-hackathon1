const API='/api';
export function token(){return localStorage.getItem('woocrm_token')}
export async function request(path,options={}){const headers={'Content-Type':'application/json',...(token()?{Authorization:`Bearer ${token()}`}:{})};const r=await fetch(API+path,{...options,headers:{...headers,...options.headers}});if(r.status===204)return null;const data=await r.json().catch(()=>({detail:'Unexpected server response'}));if(!r.ok)throw new Error(data.detail||`Request failed (${r.status})`);return data}
