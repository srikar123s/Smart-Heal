import { useEffect, useState } from 'react';
import { Activity, HeartPulse, Moon, Sun, ShieldCheck, CircleAlert, ArrowUpRight, Stethoscope } from 'lucide-react';
import { health } from './api';
import { SymptomPanel } from './components/SymptomPanel';
import { ChatPanel } from './components/ChatPanel';

export default function App() {
  const [dark, setDark] = useState(() => { try { return localStorage.getItem('smart-heal-theme') === 'dark' || (!localStorage.getItem('smart-heal-theme') && matchMedia('(prefers-color-scheme: dark)').matches); } catch { return false; } });
  const [configured, setConfigured] = useState<boolean | null>(null);
  const [online, setOnline] = useState<boolean | null>(null);
  useEffect(() => { document.documentElement.classList.toggle('dark', dark); try {localStorage.setItem('smart-heal-theme', dark ? 'dark' : 'light');} catch { /* Theme works without storage. */ } }, [dark]);
  useEffect(() => { const controller = new AbortController(); health(controller.signal).then(data => {setOnline(true);setConfigured(data.chat_configured);}).catch(() => { if(!controller.signal.aborted) setOnline(false); }); return () => controller.abort(); }, []);

  return <div className="app-shell">
    <header className="site-header">
      <div className="header-inner"><a href="#top" className="brand" aria-label="Smart Heal home"><span className="brand-icon"><HeartPulse size={24} strokeWidth={2.3}/></span><span>Smart<span className="accent">Heal</span></span></a>
        <nav aria-label="Main navigation" className="hidden md:flex nav-links"><a href="#symptoms">Symptom explorer</a><a href="#assistant">Health assistant</a></nav>
        <div className="flex items-center gap-3"><div className="status hidden sm:flex" role="status"><span className={`status-dot ${online === false ? 'offline' : online === null ? 'unknown' : ''}`}/>{online === null ? 'Checking service' : online ? 'Service online' : 'Service unavailable'}</div><button className="theme-button" type="button" aria-label={`Switch to ${dark ? 'light' : 'dark'} mode`} title={`Switch to ${dark ? 'light' : 'dark'} mode`} onClick={() => setDark(value => !value)}>{dark ? <Sun size={19}/> : <Moon size={19}/>}</button></div>
      </div>
    </header>
    <main id="top" className="page-content">
      <section className="hero"><div className="hero-copy"><div className="hero-kicker"><Stethoscope size={16}/> YOUR HEALTH INFORMATION COMPANION</div><h1>Health information,<br className="hidden sm:block"/> <span>made clearer.</span></h1><p>Explore symptom information and ask health questions in one safe, simple workspace.</p></div><div className="hero-art" aria-hidden="true"><div className="pulse-orbit orbit-one"/><div className="pulse-orbit orbit-two"/><div className="pulse-core"><Activity size={52} strokeWidth={1.5}/></div></div></section>
      <div className="workspace-heading"><div><h2>Your health workspace</h2><p>Choose a tool to get started.</p></div><div className="privacy-label"><ShieldCheck size={17}/> No account required</div></div>
      <div className="workspace-grid"><SymptomPanel/><ChatPanel configured={configured}/></div>
      <aside className="safety-strip"><div className="safety-icon"><CircleAlert size={20}/></div><div className="flex-1"><h3>For information, not diagnosis</h3><p>Smart Heal is an educational tool, not a substitute for professional medical advice. For urgent symptoms, contact local emergency services.</p></div><a href="https://www.who.int/health-topics" target="_blank" rel="noreferrer" className="resource-link">WHO health topics <ArrowUpRight size={15}/></a></aside>
    </main>
    <footer className="site-footer"><div className="footer-inner"><span className="flex items-center gap-2"><HeartPulse size={18} className="accent"/> Smart Heal</span><span>Health information · Educational prototype</span></div></footer>
  </div>;
}
