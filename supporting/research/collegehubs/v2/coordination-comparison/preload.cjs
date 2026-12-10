// NODE_OPTIONS propagates this exact research variant into the guard's Core children.
const fs = require('node:fs');
const Module = require('node:module');
const path = require('node:path');
const { generate, servicePath, hash } = require('./variant.cjs');
const arm = process.env.COORDINATION_ARM;
const variant = generate(arm);
const original = Module._extensions['.js'];
Module._extensions['.js'] = function (mod, filename) {
  if (path.resolve(filename).toLowerCase() === servicePath.toLowerCase()) {
    if (process.env.COORDINATION_LOAD_LOG) fs.appendFileSync(process.env.COORDINATION_LOAD_LOG, JSON.stringify({ pid: process.pid, arm, sourceSha256: hash(variant.source) }) + '\n');
    return mod._compile(variant.source, filename);
  }
  return original(mod, filename);
};
