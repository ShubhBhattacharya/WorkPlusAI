import type { LucideIcon } from 'lucide-react'
import { Card } from './Card'

interface MetricCardProps {
  label: string
  value: string | null
  caption: string
  icon: LucideIcon
}

export function MetricCard({ label, value, caption, icon: Icon }: MetricCardProps) {
  return (
    <Card as="article" className="p-5 transition-colors duration-150 hover:border-border-strong">
      <div className="flex items-start justify-between gap-3">
        <div className="min-w-0">
          <p className="text-xs font-medium text-ink-muted">{label}</p>
          <p
            className="mt-2 text-2xl font-semibold tracking-tight text-ink-primary tabular-nums"
            aria-label={value === null ? `${label}: awaiting data` : `${label}: ${value}`}
          >
            {value ?? '—'}
          </p>
        </div>
        <div
          className="flex h-9 w-9 shrink-0 items-center justify-center rounded-lg border border-border bg-surface-subtle text-ink-secondary"
          aria-hidden="true"
        >
          <Icon className="h-4 w-4" strokeWidth={1.75} />
        </div>
      </div>
      <div className="mt-3 flex items-center gap-1.5 border-t border-border/70 pt-2.5">
        <span
          className="h-1.5 w-1.5 shrink-0 rounded-full bg-border-strong"
          aria-hidden="true"
        />
        <p className="truncate text-xs text-ink-muted">{caption}</p>
      </div>
    </Card>
  )
}
