import type { PropsWithChildren, ReactNode } from 'react'

interface PanelProps extends PropsWithChildren {
  title: string
  id?: string
  action?: ReactNode
  className?: string
}

export function Panel({ title, id, action, className = '', children }: PanelProps) {
  return (
    <section className={`panel ${className}`} id={id} aria-labelledby={`${id ?? title}-heading`}>
      <header className="panel__header">
        <h2 id={`${id ?? title}-heading`}>{title}</h2>
        {action}
      </header>
      <div className="panel__body">{children}</div>
    </section>
  )
}

