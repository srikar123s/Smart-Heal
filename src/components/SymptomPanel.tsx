import { useEffect, useRef, useState } from 'react';
import { Activity, ArrowRight, ClipboardList, RotateCcw, ScanLine, ShieldAlert } from 'lucide-react';
import { predict, type PredictionResponse } from '../api';
import { Button, ErrorNotice, Panel } from './ui';

const examples = ['Fever and cough', 'Headache and fatigue', 'Sore throat'];

export function SymptomPanel() {
  const [symptoms, setSymptoms] = useState('');
  const [result, setResult] = useState<PredictionResponse | null>(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const active = useRef<AbortController | null>(null);
  useEffect(() => () => active.current?.abort(), []);

  function reset() {
    active.current?.abort(); active.current = null;
    setSymptoms(''); setResult(null); setBusy(false); setError('');
  }

  async function submit(event: React.FormEvent) {
    event.preventDefault();
    if (!symptoms.trim()) { setError('Please describe your symptoms.'); return; }
    active.current?.abort();
    const controller = new AbortController(); active.current = controller;
    setBusy(true); setError(''); setResult(null);
    try { const data = await predict(symptoms.trim(), controller.signal); if (active.current === controller) setResult(data); }
    catch (err) { if (!controller.signal.aborted) setError(err instanceof Error ? err.message : 'Prediction failed.'); }
    finally { if (active.current === controller) { setBusy(false); active.current = null; } }
  }

  return <Panel id="symptoms" icon={<Activity size={21}/>} title="Symptom explorer" description="Explore possible labels from the trained model.">
    <form className="flex flex-col gap-4" onSubmit={submit}>
      <div>
        <label className="field-label" htmlFor="symptom-input">Describe your symptoms</label>
        <div className="textarea-wrap">
          <textarea id="symptom-input" className="text-field min-h-[128px] resize-y" placeholder="e.g. I've had a sore throat, cough and a headache..." maxLength={2000} value={symptoms} onChange={e => setSymptoms(e.target.value)} disabled={busy}/>
          <span className="character-count">{symptoms.length}/2000</span>
        </div>
        <div className="mt-3 flex flex-wrap gap-2 items-center"><span className="text-xs muted">Examples:</span>{examples.map(example => <button type="button" className="chip" key={example} onClick={() => { setSymptoms(example); setError(''); }} disabled={busy}>{example}</button>)}</div>
      </div>
      <div className="flex gap-2">
        <Button type="submit" busy={busy} disabled={!symptoms.trim()} className="flex-1">{!busy && <ScanLine size={18}/>} {busy ? 'Analyzing symptoms' : 'Analyze symptoms'} {!busy && <ArrowRight size={16} className="ml-auto"/>}</Button>
        <Button type="button" variant="secondary" onClick={reset} aria-label="Clear symptoms"><RotateCcw size={16}/><span className="hidden sm:inline">Clear</span></Button>
      </div>
    </form>
    {error && <ErrorNotice message={error}/>}
    <div className="section-divider"/>
    <div className="flex items-center justify-between gap-2"><h3 className="section-title">Model results</h3>{result && <span className="result-tag">Top 3 matches</span>}</div>
    <div aria-live="polite" className="mt-4">
      {busy ? <div className="flex flex-col gap-3" role="status" aria-label="Analyzing symptoms">{[0, 1, 2].map(i => <div key={i} className="skeleton h-[72px]"/>)}</div> : result ? <>
        <div className="flex flex-col gap-2.5">{result.top_3_diseases.map((item, index) => <div className="prediction-row" key={index}>
          <div className="rank">{String(index + 1).padStart(2, '0')}</div><div className="min-w-0 flex-1"><div className="flex items-start justify-between gap-2"><h4 className="font-semibold text-sm break-words">{item.disease.trim()}</h4><span className="text-sm font-semibold tabular-nums accent shrink-0">{item.confidence}</span></div><div className="score-track mt-2.5" role="meter" aria-label={`${item.disease} model score`} aria-valuemin={0} aria-valuemax={100} aria-valuenow={item.score * 100}><div className="score-fill" style={{width:`${item.score * 100}%`}}/></div></div>
        </div>)}</div>
        <div className="notice mt-3"><ShieldAlert size={17} className="shrink-0"/><p>{result.limited_input ? 'The model did not recognize these words. Results are unreliable. ' : ''}{result.truncated ? 'Some input was truncated. ' : ''}These scores are not clinical probabilities. The model has not been clinically validated and may be incorrect.</p></div>
      </> : <div className="empty-results"><div className="empty-icon"><ClipboardList size={26}/></div><p className="font-semibold text-sm">No results yet</p><p className="muted text-sm mt-1 max-w-[250px]">Enter symptoms above to see the three highest-scoring model labels.</p></div>}
    </div>
  </Panel>;
}
