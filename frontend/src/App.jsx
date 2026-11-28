import { useState } from 'react';

const API = import.meta.env.VITE_API_URL || 'http://localhost:8000';

const QUESTIONS = [
  { key: 'upfront_fee', q: 'Do you have to pay anything to join or start?', hint: 'Registration, activation, training or subscription fees all count.' },
  { key: 'withdrawal_fee', q: 'Are you asked to pay before you can withdraw money you earned?', hint: 'Release, clearance, tax or account-upgrade fees.' },
  { key: 'deposit_tiers', q: 'Do you need to pay more to unlock higher earnings?', hint: 'VIP levels, upgrade packages or top-ups.' },
  { key: 'high_withdrawal_threshold', q: 'Is the minimum withdrawal very high compared with what you pay or earn?', hint: 'For example, USD 100 minimum after a USD 2 sign-up.' },
  { key: 'recruitment_required', q: 'Do you earn mainly by bringing in other people?', hint: 'Referral commissions that matter more than the work itself.' },
  { key: 'guaranteed_earnings', q: 'Are high or guaranteed earnings promised for simple work?', hint: 'Watching videos, liking posts, rating products.' },
  { key: 'withdrawal_terms_unclear', q: 'Are the payment dates or withdrawal rules unclear?', hint: 'No clear pay date, fee list or minimum.' },
  { key: 'organisation_verifiable', q: 'Have you confirmed who runs this using a source you found yourself?', hint: 'Not links or contacts from the message.' },
  { key: 'asks_for_credentials', q: 'Are they asking for your password, PIN or OTP?', hint: 'No genuine employer needs these.' },
];
const CHOICES = [['yes', 'Yes'], ['no', 'No'], ['unknown', 'Not sure']];
const safeUrl = (u) => (/^https?:\/\//i.test(u || '') ? u : null);

function Start({ form, setForm, onStart }) {
  return (
    <section>
      <h1>Check an online job or earning offer before you pay.</h1>
      <p className="lead">Paste the message or advert, then answer a few short questions. You get a clear result and what to do next.</p>
      <label htmlFor="offer">The offer <span className="optional">(optional)</span></label>
      <textarea id="offer" rows="6" maxLength="5000" value={form.description} onChange={(e) => setForm({ ...form, description: e.target.value })}
        placeholder="Paste the message or advert here. Phone numbers and emails are removed before anything is analysed." />
      <label htmlFor="org">Company or platform name <span className="optional">(optional)</span></label>
      <input id="org" maxLength="120" value={form.organisation} onChange={(e) => setForm({ ...form, organisation: e.target.value })} />
      <button className="primary" onClick={onStart}>Start check</button>
    </section>
  );
}

function Question({ index, answers, onAnswer, onBack }) {
  const item = QUESTIONS[index];
  return (
    <section>
      <div className="progress" role="progressbar" aria-valuemin="1" aria-valuemax={QUESTIONS.length} aria-valuenow={index + 1} aria-label={`Question ${index + 1} of ${QUESTIONS.length}`}>
        <span style={{ width: `${((index + 1) / QUESTIONS.length) * 100}%` }} />
      </div>
      <p className="meta">Question {index + 1} of {QUESTIONS.length}</p>
      <h2>{item.q}</h2>
      <p className="hint">{item.hint}</p>
      <div className="choices">
        {CHOICES.map(([value, label]) => (
          <button key={value} className={answers[item.key] === value ? 'choice selected' : 'choice'} onClick={() => onAnswer(item.key, value)}>{label}</button>
        ))}
      </div>
      <button className="link" onClick={onBack}>Back</button>
    </section>
  );
}

function Result({ result, onReset }) {
  const tone = { stop_verify: 'stop', caution: 'caution', no_major_warning: 'calm' }[result.band];
  const links = (result.web_evidence || []).filter((s) => safeUrl(s.url));
  const checks = (result.knowledge_sources || []).filter((s) => safeUrl(s.url)).slice(0, 3);
  return (
    <section>
      <div className={`verdict ${tone}`}>
        <h1>{result.label}</h1>
        <p>{result.summary}</p>
      </div>
      {result.indicators.length > 0 && (<>
        <h2>Why</h2>
        <ul className="reasons">{result.indicators.map((i) => <li key={i.key}><strong>{i.title}</strong><span>{i.explanation}</span></li>)}</ul>
      </>)}
      <h2>What to do now</h2>
      <ol className="steps">{result.next_steps.slice(0, 3).map((s) => <li key={s}>{s}</li>)}</ol>
      {result.notes?.length > 0 && <><h2>Also found</h2><ul className="plain">{result.notes.map((n) => <li key={n}>{n}</li>)}</ul></>}
      {checks.length > 0 && <><h2>Check it yourself</h2><ul className="plain">{checks.map((s) => <li key={s.url}><a href={safeUrl(s.url)} target="_blank" rel="noreferrer noopener">{s.title}</a><span>{s.summary}</span></li>)}</ul></>}
      <details>
        <summary>More detail</summary>
        {result.ai_explanation && <><h3>AI explanation</h3><p>{result.ai_explanation}</p></>}
        {result.extracted_facts.length > 0 && <><h3>Found in the advert</h3><ul>{result.extracted_facts.map((f, i) => <li key={i}>{f}</li>)}</ul></>}
        {result.unknowns.length > 0 && <><h3>Still unknown</h3><ul>{result.unknowns.map((u) => <li key={u}>{u}</li>)}</ul></>}
        {links.length > 0 && <><h3>Sources to check yourself</h3><ul>{links.map((s, i) => <li key={i}><a href={safeUrl(s.url)} target="_blank" rel="noreferrer noopener">{s.title}</a></li>)}</ul></>}
      </details>
      <p className="note">{result.disclaimer}</p>
      <button className="primary" onClick={onReset}>Check another offer</button>
    </section>
  );
}

export default function App() {
  const empty = { description: '', organisation: '' };
  const [form, setForm] = useState(empty);
  const [answers, setAnswers] = useState({});
  const [step, setStep] = useState(-1);
  const [result, setResult] = useState(null);
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  async function submit(finalAnswers) {
    setLoading(true); setError('');
    try {
      const res = await fetch(`${API}/api/assess`, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ ...form, ...finalAnswers }) });
      const body = await res.json().catch(() => ({}));
      if (!res.ok) throw new Error(typeof body.detail === 'string' ? body.detail : 'The check could not run. Make sure the API is running, then try again.');
      setResult(body);
    } catch (e) {
      setError(e.message.includes('Failed to fetch') ? 'Cannot reach the KaziLens API. Start the backend, then try again.' : e.message);
    } finally { setLoading(false); }
  }
  const answer = (key, value) => {
    const next = { ...answers, [key]: value };
    setAnswers(next);
    step < QUESTIONS.length - 1 ? setStep(step + 1) : submit(next);
  };
  const reset = () => { setForm(empty); setAnswers({}); setStep(-1); setResult(null); setError(''); };

  return (
    <div className="page">
      <header><span className="wordmark">KaziLens</span></header>
      <main>
        {error && <p className="error" role="alert">{error}</p>}
        {loading ? <p className="status" role="status">Checking this offer…</p>
          : result ? <Result result={result} onReset={reset} />
          : step < 0 ? <Start form={form} setForm={setForm} onStart={() => setStep(0)} />
          : <Question index={step} answers={answers} onAnswer={answer} onBack={() => setStep(step - 1)} />}
      </main>
      <footer>KaziLens gives a preliminary check, not a verdict. Nothing you enter is saved.</footer>
    </div>
  );
}
