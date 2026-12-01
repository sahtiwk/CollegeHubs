import React, { useEffect, useState } from 'react';
import { ArrowUpRight, CalendarDays, Hash, History } from 'lucide-react';
import { Link } from 'react-router-dom';
import { useAuth } from '../auth/AuthProvider';
import { useHubTheme } from '../theme/HubThemeProvider';
import api from '../api';
import Feed from '../components/Feed';
import AuraCard from '../components/AuraCard';
import LearnProgressCard from '../components/LearnProgressCard';
import AcademicCalendar from '../components/AcademicCalendar';
import RightSidebar from '../components/RightSidebar';
import OnboardingModal from '../components/OnboardingModal';
import PracticeQueue from '../components/PracticeQueue';
export default function Dashboard() {
  const { user } = useAuth();
  const { hub } = useHubTheme();
  const [profileOpen, setProfileOpen] = useState(false);
  const [channels, setChannels] = useState([]);
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(true);
  const [attempt, setAttempt] = useState(0);
  const [showAllChannels, setShowAllChannels] = useState(false);
  useEffect(() => {
    let active = true; setChannels([]); setError(''); setLoading(true);
    const hubId = user.hubs[0].hubId;
    api.get('/hubs/' + hubId + '/channels').then(({ data }) => { if (active) setChannels(data.items); })
      .catch(() => { if (active) setError('Subject channels could not be loaded.'); }).finally(() => { if (active) setLoading(false); });
    return () => { active = false; };
  }, [user.hubId, attempt]);
  return <div className="workspace-home">
    <section className="workspace-welcome">
      <div><h1>Your workspace, {user.fullName?.split(' ')[0] || user.username}.</h1><p>A place to work things out, together.</p></div>
      <div className="home-heading-actions"><a className="wb-primary" href="#subject-spaces">Find your classmates<ArrowUpRight size={17} aria-hidden="true" /></a></div>
    </section>
    <div className="home-main"><div className="home-primary"><PracticeQueue /><nav className="home-meta" aria-label="Workspace shortcuts">
      <a href="#workspace-calendar" onClick={() => document.querySelector('#workspace-calendar details')?.setAttribute('open', '')}><CalendarDays size={16} aria-hidden="true" />College calendar</a>
      <a href="#workspace-progress" onClick={() => document.querySelector('#workspace-progress details')?.setAttribute('open', '')}><History size={16} aria-hidden="true" />Saved practice details</a>
    </nav></div>
    <section className="workspace-subjects home-community" id="subject-spaces" aria-labelledby="subjects-heading"><div className="section-heading"><h2 id="subjects-heading">Subject channels</h2><span className="pill">Your college</span></div>
      <p className="muted">Ask a question. Share an approach.</p>
      {loading ? <p role="status">Loading your subject spaces…</p> : error ? <p role="alert">{error} <button onClick={() => setAttempt(value => value + 1)}>Retry channels</button></p> : channels.length ? <><ul className="subject-grid">{(showAllChannels ? channels : channels.slice(0, 4)).map(channel => <li key={channel._id}><Hash size={20} className="subject-icon" aria-hidden="true" /><h3>{channel.title}</h3><div><Link to={'/channels/' + channel._id}>Open conversation</Link><Link to={'/channels/' + channel._id + '/study'}>Study together</Link></div></li>)}</ul>{channels.length > 4 && <button className="channel-toggle" aria-expanded={showAllChannels} onClick={() => setShowAllChannels(!showAllChannels)}>{showAllChannels ? 'Show fewer channels' : `View all ${channels.length} channels`}</button>}</> : <div className="empty-state"><h3>No subject spaces yet.</h3><p>Your college has not published any channels.</p></div>}
    </section>
    </div>
    <div className="home-secondary">
    <section id="workspace-calendar" aria-label="Your schedule"><details className="workspace-disclosure"><summary><CalendarDays size={22} aria-hidden="true" /><span><strong>College calendar</strong><span>Academic dates and upcoming contests</span></span></summary><div className="schedule-layout"><AcademicCalendar /><RightSidebar /></div></details></section>
    <section className="workspace-feed" aria-label="College feed"><details className="workspace-disclosure"><summary><Hash size={22} aria-hidden="true" /><span><strong>College feed</strong><span>Share an update with your campus</span></span></summary><Feed /></details></section>
    </div>
    <section id="workspace-progress" aria-label="Continue saved practice"><details className="workspace-disclosure"><summary><History size={22} aria-hidden="true" /><span><strong>Your practice and progress</strong><span>Saved activities, profile setup, and learning paths</span></span></summary><div className="dashboard-progress"><LearnProgressCard firstSteps onProfile={() => setProfileOpen(true)} /></div></details></section>
    <div className="home-rewards"><p>Every useful contribution counts. Follow your Aura, achievements, and activity in Progress.</p><Link to="/progress">View your progress</Link></div>
    <details className="home-aura-detail workspace-disclosure"><summary><span><strong>Your Aura</strong><span>Contribution totals and reward details</span></span></summary><AuraCard /></details>
    <OnboardingModal isOpen={profileOpen} onClose={() => setProfileOpen(false)} />
  </div>;
}
