import type { ButtonHTMLAttributes, ReactNode } from 'react';
import { AlertCircle, LoaderCircle } from 'lucide-react';

type ButtonProps = ButtonHTMLAttributes<HTMLButtonElement> & { variant?: 'primary' | 'secondary' | 'ghost'; busy?: boolean };
export function Button({ variant = 'primary', busy, children, className = '', disabled, ...props }: ButtonProps) {
  return <button {...props} disabled={disabled || busy} className={`button button-${variant} ${className}`} aria-busy={busy || undefined}>
    {busy && <LoaderCircle size={17} className="animate-spin" aria-hidden="true" />}{children}
  </button>;
}

export function Panel({ icon, title, description, action, children, id }: { icon: ReactNode; title: string; description: string; action?: ReactNode; children: ReactNode; id?: string }) {
  return <section id={id} className="panel" aria-label={title}>
    <div className="panel-heading"><div className="panel-icon">{icon}</div><div className="min-w-0 flex-1"><h2>{title}</h2><p>{description}</p></div>{action}</div>
    {children}
  </section>;
}

export function ErrorNotice({ message }: { message: string }) {
  return <div className="error-notice" role="alert"><AlertCircle size={17} className="shrink-0"/><p>{message}</p></div>;
}
