const test = require('node:test');
const assert = require('node:assert/strict');
const mongoose = require('mongoose');
const fs = require('node:fs/promises');
const { MongoMemoryReplSet } = require('mongodb-memory-server');
Object.assign(process.env, { JWT_SECRET: 'disposable-recovery-test-secret', ALLOWED_ORIGINS: 'http://127.0.0.1:5173', NODE_ENV: 'test', ENABLE_MODULES: '', VERIFICATION_MAIL_MODE: 'capture', CORE_SESSION_ENABLED: 'true' });

test('password recovery and username changes preserve identity and enforce ownership', { timeout: 120000 }, async t => {
  const repl = await MongoMemoryReplSet.create({ replSet: { count: 1 } });
  let server;
  try {
    process.env.MONGO_URI = repl.getUri('collegehubs_demo_recovery');
    await mongoose.connect(process.env.MONGO_URI);
    const User = require('../../services/core/models/User');
    const Reset = require('../../services/core/models/PasswordReset');
    await Promise.all([User.init(), Reset.init()]);
    server = require('../../services/core/app').createApp().listen(0, '127.0.0.1');
    await new Promise(resolve => server.once('listening', resolve));
    const base = 'http://127.0.0.1:' + server.address().port + '/api';
    async function call(path, body, token, method = 'POST') {
      const response = await fetch(base + path, { method, headers: { Origin: process.env.ALLOWED_ORIGINS, 'Content-Type': 'application/json', ...(token ? { Authorization: 'Bearer ' + token } : {}) }, ...(body ? { body: JSON.stringify(body) } : {}) });
      return { status: response.status, body: await response.json() };
    }
    const register = async username => (await call('/auth/register', { username, email: username + '@cvr.ac.in', password: 'Original-password-123' })).body;
    const owner = await register('recovery-owner'), other = await register('recovery-other');
    const readMail = async account => JSON.parse(await fs.readFile('.local/verification-mail/' + account.user._id + '-password-reset.json', 'utf8'));
    const proof = mail => ({ challengeId: mail.challengeId, token: mail.token, password: 'New-password-123' });

    await t.test('available username saves; conflict, invalid syntax and concurrent claims fail safely', async () => {
      assert.equal((await call('/me/username-availability?username=recovery-other', null, owner.token, 'GET')).body.available, false);
      assert.equal((await call('/me/username-availability?username=new-name', null, owner.token, 'GET')).body.available, true);
      assert.equal((await call('/me', { username: 'RECOVERY-RENAMED' }, owner.token, 'PATCH')).body.username, 'recovery-renamed');
      assert.equal((await call('/me', { username: 'recovery-other' }, owner.token, 'PATCH')).status, 409);
      assert.equal((await call('/me', { username: 'bad name' }, owner.token, 'PATCH')).status, 400);
      const results = await Promise.all([owner, other].map(account => call('/me', { username: 'same-new-name' }, account.token, 'PATCH')));
      assert.deepEqual(results.map(r => r.status).sort(), [200, 409]);
      assert.equal(String((await User.findById(owner.user._id))._id), owner.user._id);
    });

    await t.test('unknown and known accounts receive the same response; reset secrets stay private', async () => {
      const known = await call('/auth/forgot-password', { email: owner.user.email });
      const unknown = await call('/auth/forgot-password', { email: 'absent@cvr.ac.in' });
      assert.equal(known.status, 202); assert.deepEqual(known, unknown);
      const mail = await readMail(owner);
      assert.match(mail.link, /\/reset-password#challengeId=/);
      const stored = await Reset.findById(mail.challengeId).select('+tokenHash');
      assert.notEqual(stored.tokenHash, mail.token);
      assert.ok(!JSON.stringify(known).includes(mail.token));
      assert.equal((await call('/auth/reset-password', { ...proof(mail), token: 'x'.repeat(43) })).status, 400);
      assert.equal((await call('/auth/reset-password', { ...proof(mail), password: 'short' })).status, 400);
      const reset = await Promise.all([1, 2].map(() => call('/auth/reset-password', proof(mail))));
      assert.deepEqual(reset.map(r => r.status).sort(), [200, 400]);
      assert.equal((await call('/me', null, owner.token, 'GET')).status, 401);
      assert.equal((await call('/auth/login', { email: owner.user.email, password: 'Original-password-123' })).status, 401);
      assert.equal((await call('/auth/login', { email: owner.user.email, password: 'New-password-123' })).status, 200);
      assert.equal((await call('/auth/reset-password', proof(mail))).status, 400);
    });

    await t.test('expired links and changed email cannot reset; recovery is rate limited', async () => {
      await call('/auth/forgot-password', { email: other.user.email });
      const mail = await readMail(other);
      await Reset.updateOne({ _id: mail.challengeId }, { $set: { expiresAt: new Date(0) } });
      assert.equal((await call('/auth/reset-password', proof(mail))).status, 400);
      await call('/auth/forgot-password', { email: other.user.email });
      const changed = await readMail(other);
      await User.updateOne({ _id: other.user._id }, { $set: { email: 'changed@cvr.ac.in' } });
      assert.equal((await call('/auth/reset-password', proof(changed))).status, 400);
      for (let i = 0; i < 3; i++) assert.equal((await call('/auth/forgot-password', { email: 'budget@cvr.ac.in' })).status, 202);
      assert.equal((await call('/auth/forgot-password', { email: 'budget@cvr.ac.in' })).status, 429);
      process.env.VERIFICATION_MAIL_MODE = 'unavailable';
      assert.equal((await call('/auth/forgot-password', { email: 'mail-down@cvr.ac.in' })).status, 503);
    });
  } finally {
    if (server) await new Promise(resolve => server.close(resolve));
    await mongoose.disconnect(); await repl.stop();
  }
});
