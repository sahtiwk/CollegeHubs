import React, { useState, useEffect } from 'react';
import api from '../api';
import { readDraft, writeDraft } from '../auth/drafts';
import { useAuth } from '../auth/AuthProvider';
import { useHubTheme } from '../theme/HubThemeProvider';
const fields = [['fullName', 'Full name', 100], ['bio', 'Bio', 1000], ['leetcodeHandle', 'LeetCode handle', 100], ['codeforcesHandle', 'Codeforces handle', 100], ['githubHandle', 'GitHub handle', 100]];
export default function ProfileForm({ onboarding = false, onClose }) {
  const { user, refresh } = useAuth();
  const { hub } = useHubTheme();
  const draftKey = [user._id, user.hubId, 'profile'].join(':');
  const [values, setValues] = useState(() => ({ username: user.username, ...Object.fromEntries(fields.map(([key]) => [key, user[key] || ''])), ...readDraft(draftKey) }));
  const [availability, setAvailability] = useState(null);
  useEffect(() => {
    const username = values.username.trim().toLowerCase();
    setAvailability(null);
    if (username === user.username) return;
    if (!/^[a-z0-9_.-]{3,50}$/.test(username)) { setAvailability({ username, available: false, message: 'Use 3–50 letters, numbers, dots, underscores or hyphens.' }); return; }
    let active = true;
    const timer = setTimeout(() => {
      api.get('/me/username-availability', { params: { username } }).then(({ data }) => { if (active) setAvailability({ ...data, message: data.available ? 'This username is available.' : 'This username is already taken. Try another.' }); })
        .catch(() => { if (active) setAvailability({ username, message: 'Could not check availability. Try again or save to check.' }); });
    }, 350);
    return () => { active = false; clearTimeout(timer); };
  }, [values.username, user.username]);
  useEffect(() => { writeDraft(draftKey, values); }, [draftKey, values]);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  async function submit(event) {
    event.preventDefault(); setBusy(true); setError('');
    try {
      if (onboarding) await api.put('/users/onboarding', values);
      else await api.patch('/me', values);
      writeDraft(draftKey, null); onClose(); await refresh();
    } catch (err) { setError(err.response?.data?.error || 'Unable to save profile. Please retry.'); setBusy(false); }
  }
  const currentAvailability = availability?.username === values.username.trim().toLowerCase() ? availability : null;
  const renderField = ([key, label, max]) => <label key={key} htmlFor={'profile-' + key}>{label} <span className="muted">(optional)</span>
      {key === 'bio' ? <textarea id={'profile-' + key} rows={3} maxLength={max} value={values[key]} onChange={e => setValues({ ...values, [key]: e.target.value })} /> :
        <input id={'profile-' + key} maxLength={max} value={values[key]} onChange={e => setValues({ ...values, [key]: e.target.value })} />}
    </label>;
  return <form className="stack profile-form" onSubmit={submit}>
    <p className="muted">{onboarding ? 'Choose how classmates see you. You can edit these details anytime.' : 'Update your public profile.'}</p>
    <p className="profile-college"><span>College</span><strong>{hub?.name || 'Awaiting college assignment'}</strong></p>
    <label htmlFor="profile-username">Username<input id="profile-username" required minLength={3} maxLength={50} pattern="[a-zA-Z0-9_.\-]{3,50}" autoComplete="username" value={values.username} aria-describedby="username-status" aria-invalid={currentAvailability?.available === false} onChange={e => setValues({ ...values, username: e.target.value })} /></label>
    <p id="username-status" role="status" className={currentAvailability?.available === false ? 'error' : currentAvailability?.available ? 'username-available' : 'muted'}>{currentAvailability?.message || (values.username.trim().toLowerCase() === user.username ? 'Your unique name in CollegeHubs.' : 'Checking username…')}</p>
    {fields.slice(0, 2).map(renderField)}
    <details className="profile-optional"><summary>Add coding profiles (optional)</summary><div className="stack">{fields.slice(2).map(renderField)}</div></details>
    {error && <p role="alert" className="error">{error}</p>}
    <button className="primary" disabled={busy || currentAvailability?.available === false} aria-busy={busy || undefined}>{busy ? 'Saving…' : onboarding ? 'Complete profile' : 'Save changes'}</button>
  </form>;
}
