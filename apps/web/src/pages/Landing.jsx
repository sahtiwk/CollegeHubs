import React, { lazy, Suspense, useEffect, useRef, useState } from 'react';
import { ArrowUpRight, Braces, Code2, Gamepad2, GraduationCap, MessagesSquare, Mic } from 'lucide-react';
import { Link } from 'react-router-dom';
import { useAuth } from '../auth/AuthProvider';
import { hasSessionHint } from '../api';
import { useMotionPreference } from '../hooks/useMotionPreference';
import { previews } from '../components/landing/samples';
import SamplePanel from '../components/landing/SamplePanel';
import '../styles/landing.css';
const ShaderBackdrop = lazy(() => import('../components/visual/ShaderBackdrop'));
const source = 'https://github.com/sahtiwk/CollegeHubs';
const intents = [
  ['Channels', 'Ask questions and share code with classmates.', MessagesSquare],
  ['Study', 'Solve a problem, then compare approaches.', Code2],
  ['Learn', 'Work through a technical path at your pace.', GraduationCap],
  ['Interview', 'Rehearse answers and review feedback.', Mic],
  ['Arcade', 'Practice debugging, sorting and more.', Gamepad2],
];
const faq = [
  ['Can I join with any college email?', 'Hub access requires verified ownership of your email and an exact domain listed in the active college registry. If your college is not configured, your account stays in onboarding. A college name or logo here does not imply endorsement.'],
  ['What happens after I sign up?', 'Verify your email, then open your college workspace. Mail delivery and Google sign-in depend on deployment configuration; the sign-in screens show what is available. This preview needs neither an account nor email delivery.'],
  ['Will these previews save anything?', 'No. All five previews use invented examples bundled with this page. Your sample interactions and typed practice response stay in memory and disappear when you leave or switch previews. They do not create progress or rewards.'],
  ['Why might a feature take time to open?', 'The project is designed for free hosting. Services can sleep, and AI features depend on provider availability and quotas. Your workspace shows loading or retry states. This page and its samples remain available without waking those services.'],
  ['Who can see my work?', 'Your real Hub is college-scoped. Study drafts stay private during a session and become available for peer comparison after it closes. Interview practice and resumes belong to your account. Never include sensitive information in shared messages.'],
  ['Is everything shown here available?', 'Channels, Study, Learn, Interview and ten ranked Arcade games have implemented flows. Deployment availability can vary. Badges reflect verified activity. External progress and bonuses depend on provider availability and verified ownership. Interview feedback is practice guidance, not an employment assessment.'],
];
export default function Landing() {
  const { user } = useAuth(), motion = useMotionPreference();
  const [selected, setSelected] = useState(0), [effect, setEffect] = useState(false);
  const [compactPreview, setCompactPreview] = useState(() => window.matchMedia('(max-width: 760px)').matches);
  useEffect(() => {
    const media = window.matchMedia('(max-width: 760px)');
    const change = () => setCompactPreview(media.matches);
    change(); media.addEventListener('change', change);
    return () => media.removeEventListener('change', change);
  }, []);
  const tabs = useRef([]), sample = previews[selected], returning = !!user || hasSessionHint();
  const join = route => returning ? route : '/register?returnTo=' + encodeURIComponent(route);
  function choose(index, focus = false) { setSelected(index); if (focus) tabs.current[index]?.focus(); }
  function explore(name) { const index = previews.findIndex(item => item.name === name); choose(index); document.getElementById('explore').scrollIntoView({ block: 'center' }); tabs.current[index]?.focus({ preventScroll: true }); }
  return <div className="wb-landing">
    <a href="#landing-main" className="skip-link">Skip to content</a>
    <header className="wb-public-header wb-container"><Link className="wb-wordmark" to="/" aria-label="CollegeHubs home"><Braces size={24} aria-hidden="true"/>CollegeHubs</Link><nav aria-label="Public navigation"><a href="#explore">The workspace</a><a href="#how-it-works">Joining your Hub</a><a href="#open-source">Open source</a></nav><Link className="wb-signin" to="/login?returnTo=%2Fdashboard">Sign in<ArrowUpRight size={16} aria-hidden="true"/></Link></header>
    <main id="landing-main" tabIndex={-1}>
      <section className="wb-public-hero wb-container" aria-labelledby="landing-title"><h1 id="landing-title">Build skills<br/>with your classmates.</h1><div className="wb-hero-aside"><p>Your college community, study sessions, and technical practice in one workspace.</p><Link className="wb-primary" to={join('/dashboard')}>{returning?'Open your workspace':'Join your college Hub'}<ArrowUpRight size={18} aria-hidden="true"/></Link><a className="wb-quiet-link" href="#explore">Try the workspace first</a></div></section>
      <section className="wb-demo wb-container" id="explore" aria-label="Interactive sample workspace">
        <div className="wb-demo-layout"><div className="wb-demo-rail"><span className="wb-demo-label">Find your starting point</span><div role="tablist" aria-label="Workspace previews" aria-orientation={compactPreview?"horizontal":"vertical"}>{previews.map((item,index)=><button key={item.name} ref={el=>{tabs.current[index]=el;}} id={'preview-tab-'+index} role="tab" aria-selected={selected===index} aria-controls="preview-panel" tabIndex={selected===index?0:-1} onClick={()=>choose(index)} onKeyDown={event=>{if(!['ArrowLeft','ArrowRight','ArrowUp','ArrowDown','Home','End'].includes(event.key))return;event.preventDefault();choose(event.key==='Home'?0:event.key==='End'?previews.length-1:(index+(['ArrowRight','ArrowDown'].includes(event.key)?1:previews.length-1))%previews.length,true);}}>{item.name}<ArrowUpRight size={16} aria-hidden="true"/></button>)}</div><p>Explore before you join.<br/>No account needed.</p></div>
        <div className="wb-demo-main"><div className="wb-demo-heading"><span>{sample.label}</span><span className="wb-demo-sample">Interactive preview</span></div><div id="preview-panel" role="tabpanel" aria-labelledby={'preview-tab-'+selected} tabIndex={0}><SamplePanel key={sample.name} name={sample.name}/></div><div className="wb-demo-bottom"><Link to={join(sample.route)}>{sample.action}<ArrowUpRight size={16} aria-hidden="true"/></Link><small>Sample activity stays on this page.</small></div></div></div>
      </section>
      <section className="wb-purpose wb-container" aria-labelledby="intent-title"><div><h2 id="intent-title">Good questions deserve<br/>good company.</h2><p>A difficult topic. An interview to prepare for. A problem worth another attempt. Bring it to your college Hub.</p></div><div className="wb-tool-directory">{intents.map(([tab,detail,Icon])=><div key={tab}><Icon size={22} aria-hidden="true"/><span><strong>{tab}</strong><span>{detail}</span></span><button aria-label={"Preview "+tab} onClick={()=>explore(tab)}><ArrowUpRight size={18} aria-hidden="true"/></button></div>)}</div></section>
      <section className="wb-join-band" id="how-it-works"><div className="wb-container wb-join-layout"><div><h2>One college email.<br/>Your shared workspace.</h2><Link className="wb-primary" to={join('/dashboard')}>{returning?'Open your workspace':'Join your Hub'}<ArrowUpRight size={17} aria-hidden="true"/></Link><a href="#eligibility">Check college eligibility</a></div><ol><li><span>1</span><div><h3>Verify your email</h3><p>Use an email from a supported college.</p></div></li><li><span>2</span><div><h3>Find your subject</h3><p>Ask a question or work in a timed Study room.</p></div></li><li><span>3</span><div><h3>Keep your practice moving</h3><p>Return to saved work, learning paths, and interview practice.</p></div></li></ol></div></section>
      <section className="wb-questions wb-container" id="eligibility" aria-labelledby="faq-title"><div><h2 id="faq-title">Before you join.</h2><p>College access, saved work, and what to expect.</p></div><div>{faq.map(([question,answer])=><details key={question}><summary>{question}<span aria-hidden="true">+</span></summary><p>{answer}</p></details>)}</div></section>
      <section className="wb-close wb-container" aria-labelledby="join-title"><h2 id="join-title">A place for<br/>your next attempt.</h2><div><Link className="wb-primary" to={join('/dashboard')}>{returning?'Open your workspace':'Join your college Hub'}<ArrowUpRight size={18} aria-hidden="true"/></Link><p>Already have an account? <Link to="/login?returnTo=%2Fdashboard">Sign in</Link></p></div></section>
    </main>
    <footer className="wb-public-footer wb-container" id="open-source"><div><Link className="wb-wordmark" to="/"><Braces size={24} aria-hidden="true"/>CollegeHubs</Link><p>Study together. Practice what comes next.</p></div><nav aria-label="Source and project links"><a href={source}>Source repository</a><a href={source+'/blob/main/LICENSE'}>Project license</a><a href={source+'/blob/main/docs/THIRD_PARTY.md'}>Source acknowledgements</a><Link to="/about">About the project</Link><a href="/privacy.html">Privacy notice</a></nav><details className="wb-motion"><summary>Display preferences</summary><label><input type="checkbox" checked={motion.off} onChange={event=>motion.setMotionOff(event.target.checked)}/>Turn decorative motion off</label><button aria-pressed={effect} disabled={!motion.motionAllowed} onClick={()=>setEffect(!effect)}>{effect?'Disable optional background':'Try optional background'}</button>{effect&&motion.motionAllowed&&<Suspense fallback={null}><ShaderBackdrop enabled/></Suspense>}<small>{motion.reduced?'System reduced motion is respected.':'Static by default. No graphics support required.'}</small></details><small className="wb-legal">Original project work is MIT licensed. Third-party notices retain their own terms. No institution endorsement implied.</small></footer>
  </div>;
}
