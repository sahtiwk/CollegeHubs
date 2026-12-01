const { randomBytes, createHash } = require('node:crypto');
const mongoose = require('mongoose');
const User = require('../models/User');
const Reset = require('../models/PasswordReset');
const mail = require('./verificationMail');
const digest = token => createHash('sha256').update(token).digest('hex');
const invalid = () => Object.assign(new Error('This reset link is invalid or expired. Request a new one.'), { status: 400 });
async function request(email) {
  if (!mail.capability().available) throw Object.assign(new Error('Password recovery email is temporarily unavailable. Please retry later.'), { status: 503 });
  const user = await User.findOne({ email, membershipStatus: { $ne: 'disabled' } }).select('+password');
  // Google-only accounts keep their existing Google sign-in method.
  if (!user?.password) return;
  const token = randomBytes(32).toString('base64url');
  const row = await Reset.create({ userId: user._id, email, tokenHash: digest(token), sessionVersion: user.sessionVersion || 0, expiresAt: new Date(Date.now() + 1800000) });
  try {
    await mail.deliver({ userId: String(user._id), email, challengeId: String(row._id), token, purpose: 'password-reset' });
    await Reset.updateOne({ _id: row._id }, { $set: { delivered: true } });
  } catch {
    await Reset.deleteOne({ _id: row._id });
    // Same response as an unknown address; no account information escapes.
  }
}
async function consume({ challengeId, token, password }) {
  if (typeof challengeId !== 'string' || !/^[a-f0-9]{24}$/i.test(challengeId) || typeof token !== 'string' || !/^[A-Za-z0-9_-]{43}$/.test(token)) throw invalid();
  await mongoose.connection.transaction(async session => {
    const row = await Reset.findOneAndUpdate({ _id: challengeId, tokenHash: digest(token), delivered: true, consumedAt: null, expiresAt: { $gt: new Date() } }, { $set: { consumedAt: new Date() } }, { new: true, session });
    if (!row) throw invalid();
    const user = await User.findOne({ _id: row.userId, email: row.email, sessionVersion: row.sessionVersion, membershipStatus: { $ne: 'disabled' } }).select('+password').session(session);
    if (!user?.password) throw invalid();
    user.password = password;
    user.sessionVersion = (user.sessionVersion || 0) + 1;
    user.membershipVersion = (user.membershipVersion || 0) + 1;
    await user.save({ session });
    await require('../models/AuthSession').updateMany({ userId: user._id, revokedAt: null }, { $set: { revokedAt: new Date() } }, { session });
    await Reset.updateMany({ userId: user._id, consumedAt: null }, { $set: { consumedAt: new Date() } }, { session });
  });
}
module.exports = { request, consume };
