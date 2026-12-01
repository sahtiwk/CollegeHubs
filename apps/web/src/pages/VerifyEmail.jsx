import React, {useEffect,useState} from 'react';
import {GoogleLogin} from '@react-oauth/google';
import {Link,useLocation,useNavigate} from 'react-router-dom';
import {useAuth} from '../auth/AuthProvider';
import {returnIntent} from '../auth/returnIntent';
import {useIdentityCapabilities} from '../hooks/useIdentityCapabilities';
import api,{logout,saveSession,getSessionKey} from '../api';
import {Button,Card,Field,Status} from '../components/ui';
import '../styles/identity.css';
let memoryProof=null;
function captureProof(){
 const hash=window.location.hash;
 if(hash){const params=new URLSearchParams(hash.slice(1)),challengeId=params.get('challengeId'),token=params.get('token');
  memoryProof=/^[a-f0-9]{24}$/i.test(challengeId||'')&&/^[A-Za-z0-9_-]{43}$/.test(token||'')?{challengeId,token}:null;
  history.replaceState(null,'',window.location.pathname+window.location.search);
 }
 return memoryProof;
}
export default function VerifyEmail(){
 const {user,loading,error,refresh}=useAuth(),navigate=useNavigate(),{googleEnabled}=useIdentityCapabilities();
 const location=useLocation();
 const [proof,setProof]=useState(()=>memoryProof),[email,setEmail]=useState(''),[message,setMessage]=useState(''),[failure,setFailure]=useState(''),[busy,setBusy]=useState(false),[nonce,setNonce]=useState(null),[retryAt,setRetryAt]=useState(0),[now,setNow]=useState(Date.now()),[changing,setChanging]=useState(false);
 useEffect(()=>{if(!retryAt)return;const timer=setInterval(()=>setNow(Date.now()),1000);return()=>clearInterval(timer);},[retryAt]);
 useEffect(()=>{if(location.hash)setProof(captureProof());},[location.hash]);
 async function run(work){setBusy(true);setFailure('');setMessage('');const token=getSessionKey();try{await work(data=>{if(token!==getSessionKey())throw new Error('Sign-in changed.');saveSession(data);});}catch(err){setFailure(err.response?.data?.error||'Could not complete this step. Please retry.');}finally{setBusy(false);}}
 async function request(){await run(async()=>{const {data}=await api.post('/auth/verification/request',{});setRetryAt(Date.now()+data.retryAfterSeconds*1000);setNow(Date.now());setMessage(data.delivery==='local-capture'?'Verification captured in the private local mailbox. No real email was sent.':'Check your inbox for the verification email.');await refresh();});}
 async function confirm(){await run(async commit=>{const {data}=await api.post('/auth/verification/consume',proof);commit(data);memoryProof=null;setProof(null);await refresh();setMessage('Email verified. Your saved work is still yours.');if(data.user.membershipStatus==='active'&&data.user.membershipVerified)navigate(returnIntent(data.user._id,true),{replace:true});});}
 if(loading)return <main className="status-page" role="status">Loading your account…</main>;
 if(!user)return <main className="status-page stack"><h1>Sign in to verify.</h1><p>{error||'Use the account that requested this email. Nothing changes until you confirm.'}</p><Link to="/login?verify=1">Sign in</Link><p className="muted">If you reload, reopen the verification email after signing in.</p></main>;
 const disabled=user.membershipStatus==='disabled',pending=user.identity?.pendingEmail,verified=user.identity?.emailVerified,mail=user.identity?.mail;
 const wait=Math.max(0,Math.ceil((retryAt-now)/1000));
 const active=user.membershipStatus==='active'&&user.membershipVerified;
 const step=proof?3:retryAt||pending?2:1;
 return <main className="identity-page verification-workbench"><header><Link className="wordmark" to="/dashboard"><span className="account-brand-symbol" aria-hidden="true">ch</span>CollegeHubs</Link><button onClick={()=>{memoryProof=null;logout();}}>Sign out</button></header>
 <div className="identity-heading"><h1>{disabled?'Membership needs attention':verified&&!pending?'Your email is verified':'Join your college Hub'}</h1><p>{verified&&!pending?'Your next step is below.':'Verify your college email to connect with classmates.'}</p></div>
 {!disabled&&<ol className="identity-steps" aria-label="Email verification progress">{['Choose email','Check inbox','Confirm email'].map((label,index)=><li key={label} aria-current={step===index+1?'step':undefined} className={verified&&!pending||step>index+1?'complete':''}><span>{verified&&!pending||step>index+1?'Done':index+1}</span>{label}</li>)}</ol>}
 {failure&&<div role="alert" className="ui-status ui-status--error">{failure}</div>}{message&&<Status tone="success" live>{message}</Status>}
 {disabled?<Card><h2>Membership is disabled</h2><p>Contact your college administrator to restore access.</p></Card>:<div className="identity-flow"><Card className="verification-focus">
 <h2>{proof?'Confirm your email':pending?'Verify your new college email':verified?'Email ownership confirmed':'Check your college inbox'}</h2>
 <div className="verification-address"><span>{pending?'New college email':'College email'}</span><strong>{pending||user.email}</strong></div>
 <p>{proof?'Ready to finish? Confirm below if you requested this verification email.':pending?`Open the link in your new inbox. Until you confirm, sign in with ${user.email}.`:verified?'Your mailbox is verified.':"We'll email you a secure link. Open it, then confirm your email to continue."}</p>
 {!mail?.available&&(!verified||pending)&&<Status tone="warning">Email delivery is currently unavailable. Your account is saved; please try again later.</Status>}
 {proof?<Button busy={busy} onClick={confirm}>Confirm email ownership</Button>:(!verified||pending)?<><Button busy={busy} disabled={!mail?.available||wait>0} onClick={request}>{wait>0?`Resend available in ${wait}s`:retryAt?'Resend verification email':'Send verification email'}</Button>{retryAt>0&&<p className="muted">Check your spam folder too. Verification links expire in 30 minutes.</p>}</>:active?<Button onClick={()=>navigate(returnIntent(user._id,true),{replace:true})}>Continue to your workspace</Button>:<><Status tone="warning">Your college domain is not configured for access. Try another college email or contact your administrator.</Status><Button busy={busy} onClick={()=>run(async commit=>{const {data}=await api.post('/me/assignment/retry',{});commit(data);await refresh();setMessage(data.assignment?.message||'College assignment checked.');if(data.user.membershipStatus==='active'&&data.user.membershipVerified)navigate(returnIntent(user._id,true),{replace:true});})}>Check college eligibility again</Button></>}
 {!proof&&<div className="verification-change">{pending?<Button variant="secondary" busy={busy} onClick={()=>run(async()=>{await api.delete('/me/email-change');await refresh();setRetryAt(0);setChanging(false);setMessage('Email change cancelled. Your login email is unchanged.');})}>Cancel email change</Button>:<Button variant="secondary" disabled={busy} aria-expanded={changing} onClick={()=>setChanging(!changing)}>{changing?'Keep current email':'Use a different college email'}</Button>}
 {changing&&!pending&&<form className="stack" onSubmit={e=>{e.preventDefault();run(async()=>{const {data}=await api.post('/me/email-change',{email});setRetryAt(Date.now()+data.retryAfterSeconds*1000);setNow(Date.now());await refresh();setEmail('');setChanging(false);setMessage(data.delivery==='local-capture'?'Replacement-email proof captured locally. Your login email has not changed.':'Verification sent. Check your new inbox.');});}}><p className="muted">Use an email from your college. This replaces your sign-in email after verification.</p><Field label="New college email" type="email" autoComplete="email" required maxLength={254} value={email} onChange={e=>setEmail(e.target.value)}/><Button type="submit" busy={busy} disabled={!mail?.available}>Verify a different email</Button></form>}</div>}
 </Card>
 <aside className="identity-help"><h2>What happens next?</h2><p>Once your email is confirmed, we check your college and open your workspace.</p><p className="muted">Your profile and saved work stay with this account.</p><details><summary>Need help with verification?</summary><p>Open the latest email link while signed in to this account. Links expire after 30 minutes and work once. If a link has expired, request another.</p><p>College access needs an approved college domain. Contact your administrator if your college is unavailable.</p></details>
 <details><summary>Google sign-in (optional)</summary><p>Link Google to this account for another way to sign in.</p>{user.identity?.googleLinked?<p className="username-available">Google is linked.</p>:googleEnabled?<><Button disabled={busy} onClick={()=>run(async()=>{const {data}=await api.post('/google/link/start',{});setNonce(data.nonce);})}>Start linking Google</Button>{nonce&&<div inert={busy?'':undefined}><GoogleLogin key={nonce} nonce={nonce} onSuccess={({credential})=>run(async commit=>{const {data}=await api.post('/google/link',{credential,nonce});commit(data);setNonce(null);await refresh();setMessage('Google linked to this account.');})} onError={()=>setFailure('Google sign-in failed. Start linking again.')}/></div>}</>:<p>Google linking is currently unavailable.</p>}</details></aside>
 </div>}</main>;
}
