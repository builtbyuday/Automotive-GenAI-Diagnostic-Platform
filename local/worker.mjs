// Single-user CPU inference. Only reads JSON from the parent process.
import { getLlama,LlamaChatSession } from "node-llama-cpp";
import readline from "node:readline";
const llama=await getLlama({gpu:false,build:"never",progressLogs:false});
const model=await llama.loadModel({modelPath:process.env.GGUF_MODEL});
const context=await model.createContext({contextSize:3072,threads:4});
const sequence=context.getSequence();
const lines=readline.createInterface({input:process.stdin});
for await(const line of lines){
  let session;
  try{
    const {prompt,schema,limit}=JSON.parse(line);
    await sequence.clearHistory();
    session=new LlamaChatSession({contextSequence:sequence});
    const grammar=await llama.createGrammarForJsonSchema(schema);
    const before=sequence.tokenMeter.getState();
    const text=await session.prompt(prompt,{grammar,maxTokens:limit,temperature:0,seed:42});
    const meter=sequence.tokenMeter.getState();
    for(const k in meter)meter[k]-=before[k];
    console.log("ADJSON "+JSON.stringify({value:grammar.parse(text),meter}));
  }catch(e){console.log("ADJSON "+JSON.stringify({error:String(e).slice(0,180)}))}
  finally{if(session) session.dispose({disposeSequence:false})}
}
await context.dispose();
