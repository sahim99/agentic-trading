const API=process.env.NEXT_PUBLIC_LOCAL_API||"";
export async function loadFixture(){
 const r=await fetch(API?API+"/intelligence/demo":"/intelligence.json.gz");
 if(!r.ok)throw new Error("Market replay data is unavailable");
 const bytes=await r.arrayBuffer();
 let string;
 if(new Uint8Array(bytes)[0]===0x1f&&new Uint8Array(bytes)[1]===0x8b){
   if(typeof DecompressionStream!=="function")throw Error("This browser cannot unpack the offline dataset. Use the local backend with a modern browser.");
   string=await new Response(new Blob([bytes]).stream().pipeThrough(new DecompressionStream("gzip"))).text();
 }else string=new TextDecoder().decode(bytes);
 const data=JSON.parse(string);
 if(data.schema!==1||data.mode!=="SYNTHETIC_MARKET_REPLAY"||data.live_feed||data.broker_orders||!data.frames?.length)throw Error("Unexpected replay dataset");
 return data;
}
