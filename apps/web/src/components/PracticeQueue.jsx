import React, { useEffect, useState } from 'react';
import { ArrowUpRight, BookOpen, Gamepad2, Mic } from 'lucide-react';
import { Link } from 'react-router-dom';
import api from '../api';
import { useAuth } from '../auth/AuthProvider';
import { continuation } from './moduleContinuation';

const tools = [
  { name: 'learn', title: 'Learn a topic', detail: 'Read, practice, check your understanding', to: '/learn', Icon: BookOpen },
  { name: 'interview', title: 'Rehearse an interview', detail: 'Explain your thinking and review feedback', to: '/interview', Icon: Mic },
  { name: 'arcade', title: 'Take a short challenge', detail: 'Debug, reason, and try a different approach', to: '/arcade', Icon: Gamepad2 },
];
export default function PracticeQueue() {
  const { user } = useAuth();
  const [state, setState] = useState({ loading: true, modules: {}, error: '' });
  const [attempt, setAttempt] = useState(0);
  useEffect(() => {
    const controller = new AbortController();
    setState({ loading: true, modules: {}, error: '' });
    api.get('/me/module-progress', { signal: controller.signal }).then(({ data }) => {
      if (!controller.signal.aborted) setState({ loading: false, modules: data.modules || {}, error: '' });
    }).catch(() => {
      if (!controller.signal.aborted) setState({ loading: false, modules: {}, error: 'Saved practice could not be checked. You can still open a tool below.' });
    });
    return () => controller.abort();
  }, [user._id, user.hubId, user.membershipVersion, attempt]);
  const saved = tools.map(tool => ({ ...tool, next: continuation(tool.name, state.modules[tool.name]) })).filter(tool => tool.next);
  return <section className="home-practice" aria-label="Your next practice" aria-busy={state.loading}>
    <h2>{saved.length ? 'Pick up where you left off.' : 'A little practice goes a long way.'}</h2>
    <p>{saved.length ? 'Your saved work is ready. Choose an activity to continue.' : 'Choose one thing to work on. Your college workspace keeps it together.'}</p>
    {state.loading && <p role="status">Checking your saved practice…</p>}
    {state.error && <p role="alert">{state.error} <button className="queue-retry" onClick={() => setAttempt(value => value + 1)}>Retry saved practice</button></p>}
    {saved.length > 0 && <Link className="wb-primary" to={saved[0].next.to}>{saved[0].next.label}<ArrowUpRight size={17} aria-hidden="true" /></Link>}
    <ul className="practice-choices">{tools.map(({ name, title, detail, to, Icon }) => {
      const next = continuation(name, state.modules[name]);
      return <li key={name}><Link to={next?.to || to}><Icon size={20} aria-hidden="true" /><span><strong>{next?.label || title}</strong><small>{next ? 'Saved in ' + name : detail}</small></span><ArrowUpRight size={18} aria-hidden="true" /></Link></li>;
    })}</ul>
  </section>;
}
