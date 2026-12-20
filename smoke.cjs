const assert = require("node:assert/strict")
const url = "http://127.0.0.1:8766"
async function get(path, options) {
  const response = await fetch(url + path, options)
  if (!response.ok) throw Error(await response.text())
  return response
}
async function test() {
  const html = await (await get("/")).text()
  const key = html.match(/key='([a-f0-9]{48})'/)[1]
  const config = (await (await get("/list")).json()).default
  assert.equal(config.model, "")
  Object.assign(config, {model:"cube.stl",level:3,steps:100,end:0,sx:0.01,sy:0.01,sz:0.01})
  const mesh = require("node:vm").runInNewContext(html.slice(html.indexOf("function demoMesh"),html.indexOf("$('demo').onclick"))+"demoMesh()")
  const id = await (await get("/run",{method:"POST",body:Buffer.from(mesh),headers:{Origin:url,"X-Aero":key,"X-Config":JSON.stringify(config)}})).json()
  for(let n=0;n<150;n++){
    await new Promise(resolve=>setTimeout(resolve,3000))
    const result = await (await get("/data/"+id)).json()
    if(result.active) continue
    const row=result.rows[0]
    console.log(row)
    for(const k of ["cx","cy","cz"])assert(Number.isFinite(row[k]))
    assert(row.cx>0 && row.n===100)
    assert.equal((await (await get("/slice/"+id+"/0")).arrayBuffer()).byteLength,241*141*12)
    return
  }
  throw Error("Timeout")
}
test().catch(err=>{console.error(err);process.exitCode=1})
