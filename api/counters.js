const {createHmac}=require('node:crypto');
const SCRIPT=`local seen=KEYS[1]; local rate=KEYS[2]; local count=KEYS[3]; if redis.call('EXISTS',seen)==0 then local n=redis.call('INCR',rate); if n==1 then redis.call('EXPIRE',rate,3600) end; if n<=tonumber(ARGV[2]) then if redis.call('SET',seen,'1','NX','EX',ARGV[1]) then redis.call('INCR',count) end end end; return {tonumber(redis.call('GET',KEYS[4]) or '0'),tonumber(redis.call('GET',KEYS[5]) or '0')}`;
module.exports=async(req,res)=>{
 res.setHeader('Cache-Control','no-store'); if(req.method!=='POST')return res.status(405).json({error:'Method'});
 const direct=process.env.UPSTASH_REDIS_REST_URL&&process.env.UPSTASH_REDIS_REST_TOKEN;
 const url=direct?process.env.UPSTASH_REDIS_REST_URL:process.env.KV_REST_API_URL,token=direct?process.env.UPSTASH_REDIS_REST_TOKEN:process.env.KV_REST_API_TOKEN;if(!url||!token)return res.status(200).json({enabled:false});
 try{
 const origin=req.headers.origin;if(!origin||new URL(origin).host!==req.headers.host||req.headers['sec-fetch-site']==='cross-site')return res.status(403).json({error:'Origin'});
 if(Number(req.headers['content-length']||0)>2048)return res.status(413).json({error:'Size'});
 const body=typeof req.body==='string'?JSON.parse(req.body):req.body||{}, {kind,id}=body;
 if(!['visit','plan'].includes(kind)||typeof id!=='string'||!/^[a-zA-Z0-9-]{8,100}$/.test(id)||Object.keys(body).some(k=>!['kind','id'].includes(k)))return res.status(400).json({error:'Invalid event'});
 const ip=String(req.headers['x-vercel-forwarded-for']||req.headers['x-forwarded-for']||req.socket?.remoteAddress||'unknown').split(',')[0].trim();
 const bucket=createHmac('sha256',process.env.COUNTER_HASH_SECRET||token).update(new Date().toISOString().slice(0,10)+'|'+ip).digest('hex');
 const ttl=kind==='visit'?86400:31536000, limit=kind==='visit'?30:90;
 const keys=[`yawmi:seen:${kind}:${id}`,`yawmi:rate:${kind}:${bucket}`,kind==='visit'?'yawmi:visits':'yawmi:plans','yawmi:visits','yawmi:plans'];
 const r=await fetch(url,{method:'POST',headers:{Authorization:`Bearer ${token}`,'Content-Type':'application/json'},body:JSON.stringify(['EVAL',SCRIPT,keys.length,...keys,String(ttl),String(limit)])});
 const data=await r.json();if(!r.ok||!Array.isArray(data.result))throw Error('Redis');return res.status(200).json({enabled:true,visits:data.result[0],plans:data.result[1]});
 }catch{return res.status(503).json({enabled:false})}
};
