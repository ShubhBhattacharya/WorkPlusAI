import type { ReactNode } from 'react'
import type { LucideIcon } from 'lucide-react'

interface EmptyStateProps {
  icon: LucideIcon
  title: string
  description: string
  action?: ReactNode
  compact?: boolean
  className?: string
}

export function EmptyState({
  icon: Icon,
  title,
  description,
  action,
  compact = false,
  className = '',
}: EmptyStateProps) {
  return (
    <div
      className={`flex flex-col items-center justify-center text-center ${
        compact ? 'px-4 py-7' : 'px-6 py-12'
      } ${className}`}
    >
      <div
        className={`mb-3 flex items-center justify-center rounded-xl border border-border bg-surface-subtle text-ink-muted ${
          compact ? 'h-10 w-10' : 'h-12 w-12'
        }`}
        aria-hidden="true"
      >
        <Icon className={compact ? 'h-4.5 w-4.5' : 'h-5 w-5'} strokeWidth={1.75} />
      </div>
      <h3 className="text-sm font-semibold text-ink-primary">{title}</h3>
      <p className="mt-1 max-w-md text-xs leading-relaxed text-ink-muted">{description}</p>
      {action ? <div className="mt-4">{action}</div> : null}
    </div>
  )
}
