import React, { useState } from 'react';
import { Link } from 'react-router-dom';
import api from '../api';
import '../styles/identity.css';

let memoryResetProof = null;
export default function PasswordRecovery({ reset = false }) {
  const [proof] = useState(() => {
    if (!reset) return null;
    if (!window.location.hash) return memoryResetProof;
    const params = new URLSearchParams(window.location.hash.slice(1));
    const value = { challengeId: params.get('challengeId'), token: params.get('token') };
    history.replaceState(null, '', window.location.pathname);
    memoryResetProof = /^[a-f0-9]{24}$/i.test(value.challengeId || '') && /^[A-Za-z0-9_-]{43}$/.test(value.token || '') ? value : null;
    return memoryResetProof;
  });
  const [email, setEmail] = useState(''), [password, setPassword] = useState(''), [confirmation, setConfirmation] = useState('');
  const [busy, setBusy] = useState(false), [error, setError] = useState(''), [message, setMessage] = useState('');
  async function submit(event) {
    event.preventDefault(); setError('');
    if (reset && password !== confirmation) { setError('The passwords do not match. Please check both fields.'); return; }
    setBusy(true);
    try {
      const { data } = await api.post(reset ? '/auth/reset-password' : '/auth/forgot-password', reset ? { ...proof, password } : { email });
      setMessage(data.message); setPassword(''); setConfirmation('');
      if (reset) memoryResetProof = null;
    } catch (err) { setError(err.response?.data?.error || 'Could not complete your request. Please try again.'); }
    finally { setBusy(false); }
  }
  return <main className="identity-page recovery-page">
    <header><Link to="/" className="wordmark"><span className="account-brand-symbol" aria-hidden="true">ch</span>CollegeHubs</Link><Link to="/login">Back to sign in</Link></header>
    <section className="recovery-card stack">
      <h1>{reset ? 'Choose a new password' : 'Forgot your password?'}</h1>
      <p className="muted">{reset ? 'Use at least 8 characters. After saving, sign in again on your devices.' : 'Enter your sign-in email and we’ll send a link to reset your password.'}</p>
      {message ? <div className="stack"><p role="status" className="recovery-success">{message}</p>{reset ? <Link className="btn primary" to="/login">Sign in</Link> : <><p className="muted">The link expires in 30 minutes. If you use Google, continue with Google on the sign-in page.</p><button onClick={() => setMessage('')}>Try another email</button></>}</div> : reset && !proof ? <div className="stack"><p role="alert">This reset link is missing or incomplete. Reopen the email or request a fresh link.</p><Link to="/forgot-password">Request another reset link</Link></div> : <form className="stack" onSubmit={submit}>
        {reset ? <><label htmlFor="new-password">New password<input id="new-password" type="password" autoComplete="new-password" required minLength={8} value={password} onChange={e => setPassword(e.target.value)} /></label><label htmlFor="confirm-password">Confirm new password<input id="confirm-password" type="password" autoComplete="new-password" required minLength={8} value={confirmation} onChange={e => setConfirmation(e.target.value)} /></label></> : <label htmlFor="recovery-email">Sign-in email<input id="recovery-email" type="email" autoComplete="email" required maxLength={254} value={email} onChange={e => setEmail(e.target.value)} /></label>}
        {error && <p role="alert" className="error">{error}</p>}
        <button className="primary" disabled={busy} aria-busy={busy || undefined}>{busy ? 'Please wait…' : reset ? 'Save new password' : 'Send reset link'}</button>
      </form>}
    </section>
  </main>;
}
