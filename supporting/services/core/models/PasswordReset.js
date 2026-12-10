const mongoose = require('mongoose');
const schema = new mongoose.Schema({
  userId: { type: mongoose.Schema.Types.ObjectId, required: true, index: true },
  email: { type: String, required: true },
  tokenHash: { type: String, required: true, select: false },
  sessionVersion: { type: Number, required: true },
  expiresAt: { type: Date, required: true, index: { expires: 0 } },
  consumedAt: { type: Date, default: null },
  delivered: { type: Boolean, default: false },
});
module.exports = mongoose.model('PasswordReset', schema);
