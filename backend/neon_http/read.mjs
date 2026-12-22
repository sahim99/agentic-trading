// Official Neon HTTP driver bridge; fixed, parameterized read-only research query.
import {neon} from '@neondatabase/serverless';
import {readFileSync} from 'node:fs';
try {
 const dsn=process.env.AGENTIC_NEON_DATABASE_URL;
 const url=new URL(dsn);
 if (!url.hostname.endsWith('.neon.tech') || url.pathname!=='/agentic_trading')
   throw new Error('Wrong database');
 const {vector,asOf,k}=JSON.parse(readFileSync(0,'utf8'));
 if (typeof vector!=='string'|| !/^\[[0-9eE+.,-]+\]$/.test(vector)||vector.length>1400||!Number.isInteger(k)||k<1||k>10||!Number.isFinite(Date.parse(asOf))) throw new Error('Invalid query');
 const sql=neon(dsn,{fetchOptions:{signal:AbortSignal.timeout(8000)}});
 const rows=await sql.query(
   "SELECT evidence_id, source, observed_at, body, 1-(embedding <=> $1::vector) AS similarity FROM research_documents WHERE permitted AND dataset='synthetic_methodology' AND embedding_model='token-hash-v1-64' AND observed_at <= $2 AND (embedding <=> $1::vector) < 1 ORDER BY embedding <=> $1::vector, evidence_id LIMIT $3", [vector,asOf,k]);
 console.log(JSON.stringify(rows));
} catch {
 console.log(JSON.stringify({unavailable:true}));
 process.exitCode=1;
}
