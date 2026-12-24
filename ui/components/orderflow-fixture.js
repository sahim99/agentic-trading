const API=process.env.NEXT_PUBLIC_LOCAL_API||"";
export async function loadOrderflow(){
 const res=await fetch(API?API+"/orderflow/demo":"/orderflow.json.gz");
 if(!res.ok)throw Error("Order-flow replay data is unavailable.");
 const bytes=await res.arrayBuffer();
 let source;
 if(new Uint8Array(bytes)[0]===31&&new Uint8Array(bytes)[1]===139){
  if(typeof DecompressionStream!=="function")throw Error("This browser cannot unpack the demo. Use a modern browser or local backend.");
  source=await new Response(new Blob([bytes]).stream().pipeThrough(new DecompressionStream("gzip"))).text();
 }else source=new TextDecoder().decode(bytes);
 const data=JSON.parse(source);
 if(data.schema!==1||data.mode!=="SYNTHETIC_ORDERFLOW_REPLAY"||data.live_feed!==false||data.broker_orders!==false||!data.frames?.length||!data.universe?.length)throw Error("Unexpected or non-synthetic order-flow dataset.");
 return data;
}
