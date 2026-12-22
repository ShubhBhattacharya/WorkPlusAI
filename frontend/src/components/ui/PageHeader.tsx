import type { ReactNode } from 'react'
import { Badge } from './Badge'

interface PageHeaderProps {
  title: string
  description: string
  badgeLabel?: string
  actions?: ReactNode
}

export function PageHeader({ title, description, badgeLabel, actions }: PageHeaderProps) {
  return (
    <div className="flex flex-col gap-3 sm:flex-row sm:items-end sm:justify-between">
      <div className="min-w-0">
        <div className="flex flex-wrap items-center gap-2.5">
          <h1 className="text-2xl font-semibold tracking-tight text-ink-primary">{title}</h1>
          {badgeLabel ? <Badge variant="neutral">{badgeLabel}</Badge> : null}
        </div>
        <p className="mt-1 max-w-2xl text-sm text-ink-secondary">{description}</p>
      </div>
      {actions ? <div className="flex shrink-0 flex-wrap items-center gap-2">{actions}</div> : null}
    </div>
  )
}
