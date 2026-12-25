const assert = require("node:assert/strict");
const fs = require("node:fs");
const vm = require("node:vm");
class Element {
  constructor() { this.children = []; this.style = {}; this.value = ""; }
  append(...items) {
    this.children.push(...items);
    if (!this.value && items[0]?.value) this.value = items[0].value;
  }
  replaceChildren(...items) { this.children = items; }
  setAttribute() {}
  play() { return Promise.resolve(); }
}
const ids = ["seed", "weight", "results", "diversity", "chips", "weightValue", "diversityValue", "addSeed", "playSeed", "player", "nowPlaying"];
const nodes = Object.fromEntries(ids.map(id => [id, new Element()]));
nodes.weight.value = "65"; nodes.diversity.value = "25";
const document = {getElementById: id => nodes[id], createElement: () => new Element()};
const html = fs.readFileSync("demo.html", "utf8");
vm.runInNewContext(html.match(/<script>([\s\S]*?)<\/script>/)[1], {document});
assert.equal(nodes.results.children.length, 5);
nodes.seed.value = JSON.parse(fs.readFileSync("catalog.json", "utf8"))[1].id; nodes.addSeed.onclick();
assert.equal(nodes.chips.children.length, 2);
nodes.chips.children[0].onclick();
assert.equal(nodes.chips.children.length, 1);
nodes.diversity.value = "70"; nodes.diversity.oninput();
assert.equal(nodes.diversityValue.textContent, "70%");
nodes.playSeed.onclick();
assert.ok(nodes.player.src.startsWith("data:audio/mpeg;base64,"));
console.log("Studio interactions passed.");
