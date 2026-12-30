import {Feelings} from "./client.js";
import assert from "node:assert/strict";
const api=new Feelings(process.env.TOKEN,process.env.BASE)
assert.equal((await api.health()).status,"ok")
await api.setPersonality("friendly")
assert.equal((await api.personality()).name,"friendly")
assert.ok((await api.process({message:"thanks"})).emotions.gratitude)
assert.equal((await api.mood()).mood,"uplifted")
assert.equal((await api.voice()).style,"warm")
assert.ok((await api.exportData()).history.length)
await api.forget()
assert.deepEqual((await api.state()).emotions,{})
await api.reset()
await assert.rejects(new Feelings("wrong",process.env.BASE).health(),/401/)
