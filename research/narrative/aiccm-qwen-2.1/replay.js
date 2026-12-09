// Usage: node replay.js /path/to/aiccm
// Compare against source blobs recorded in replay-results.json.
'use strict';
const path=require('node:path');
const root=path.resolve(process.argv[2]);
const data=Object.fromEntries(['nodes','edges','items','initial_state','engine_schema'].map(n=>[n,require(path.join(root,'src',n+'.json'))]));
const {createGame}=require(path.join(root,'src','reference.js'));
const {rows}=require('./qwen-transcript.json');
const game=createGame(data);game.opening();
const actual=rows.map(r=>{const z=game.command(r.command);return {step:r.step,command:r.command,ok:z.ok,reported_location:r.location,actual_location:z.state.location,reported_score:r.reported_score,actual_score:z.state.score,status:z.state.status,rng_draws:z.randomDraws,events:z.events};});
console.log(JSON.stringify({actual,final:game.getState()},null,2));
