import { useEffect, useRef, useState } from 'react';
import { Bot, MessageCircle, Send, Sparkles, Trash2, UserRound } from 'lucide-react';
import { ask, type Message } from '../api';
import { Button, ErrorNotice, Panel } from './ui';

const prompts = ['How can I sleep better?', 'What is a balanced diet?', 'How can I manage everyday stress?'];

export function ChatPanel({ configured }: { configured: boolean | null }) {
  const [messages, setMessages] = useState<Message[]>([]);
  const [input, setInput] = useState('');
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const active = useRef<AbortController | null>(null);
  const messageEnd = useRef<HTMLDivElement | null>(null);
  useEffect(() => () => active.current?.abort(), []);
  useEffect(() => { if (messages.length || busy) messageEnd.current?.scrollIntoView({ block: 'nearest', behavior: 'smooth' }); }, [messages, busy]);

  function clear() { active.current?.abort(); active.current = null; setMessages([]); setInput(''); setBusy(false); setError(''); }
  async function send(event: React.FormEvent) {
    event.preventDefault();
    const message = input.trim(); if (!message || busy) return;
    setError(''); setInput(''); setBusy(true);
    const previous = messages;
    const user: Message = { role: 'user', content: message };
    setMessages([...previous, user]);
    const controller = new AbortController(); active.current = controller;
    // Limit sent context without persisting any health data outside this page.
    const history: Message[] = [];
    let size = 0;
    for (const item of previous.slice(-10).reverse()) {
      const trimmed = item.content.slice(0, 6000);
      if (size + trimmed.length > 20000) break;
      history.unshift({ role: item.role, content: trimmed }); size += trimmed.length;
    }
    try {
      const data = await ask(message, history, controller.signal);
      if (active.current === controller) setMessages([...previous, user, {role:'assistant',content:data.response}]);
    } catch (err) {
      if (!controller.signal.aborted && active.current === controller) { setMessages(previous); setInput(message); setError(err instanceof Error ? err.message : 'Chat failed.'); }
    } finally { if (active.current === controller) { active.current = null; setBusy(false); } }
  }

  return <Panel id="assistant" title="Health assistant" description="Ask general health and wellness questions." icon={<MessageCircle size={21}/>} action={<Button variant="ghost" type="button" onClick={clear} aria-label="Clear conversation" title="Clear conversation"><Trash2 size={17}/></Button>}>
    {configured === false && <div className="notice mb-3"><Sparkles size={16} className="shrink-0"/><span>Chat needs a server-side Groq API key. Symptom prediction works independently.</span></div>}
    <div className="chat-view" role="log" aria-label="Conversation" aria-live="polite">
      {!messages.length && !busy ? <div className="chat-empty"><div className="assistant-avatar"><Bot size={28} strokeWidth={1.7}/></div><h3 className="font-semibold text-base mt-4">How can I help today?</h3><p className="muted text-sm mt-1 max-w-[260px]">Ask about a health topic, or choose a suggestion to get started.</p><div className="mt-5 flex flex-wrap justify-center gap-2">{prompts.map(prompt => <button type="button" className="chip" key={prompt} onClick={() => { setInput(prompt); setError(''); }}>{prompt}</button>)}</div></div> : <div className="flex flex-col gap-4">{messages.map((message, index) => <div className={`message-row ${message.role === 'user' ? 'message-user' : ''}`} key={index}>
        <div aria-hidden="true" className="message-avatar">{message.role === 'user' ? <UserRound size={16}/> : <Bot size={17}/>}</div><div className="message-bubble"><span className="sr-only">{message.role === 'user' ? 'You' : 'Smart Heal'}: </span>{message.content}</div>
      </div>)}{busy && <div className="message-row"><div className="message-avatar"><Bot size={17}/></div><div className="message-bubble flex items-center gap-1.5" role="status"><span className="thinking-dot"/><span className="thinking-dot"/><span className="thinking-dot"/><span className="sr-only">Generating response</span></div></div>}<div ref={messageEnd}/></div>}
    </div>
    {error && <ErrorNotice message={error}/>}
    <form className="mt-auto" onSubmit={send}>
      <label htmlFor="chat-input" className="sr-only">Ask a health question</label>
      <div className="chat-composer"><textarea id="chat-input" rows={2} placeholder="Ask a health question..." maxLength={2000} value={input} onChange={e => setInput(e.target.value)} disabled={busy} onKeyDown={e => {if(e.key==='Enter' && !e.shiftKey && !e.nativeEvent.isComposing){e.preventDefault(); if(input.trim() && !busy && configured !== false) e.currentTarget.form?.requestSubmit();}}}/><Button type="submit" aria-label="Send message" busy={busy} disabled={!input.trim() || configured === false} className="send-button">{!busy && <Send size={18}/>}</Button></div>
      <p className="text-xs muted leading-relaxed mt-2">Messages are sent to Groq. Avoid sharing identifying information.</p>
    </form>
  </Panel>;
}
