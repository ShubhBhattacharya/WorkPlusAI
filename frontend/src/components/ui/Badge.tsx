import type { ReactNode } from 'react'

export type BadgeVariant = 'neutral' | 'brand' | 'preview' | 'success' | 'info'

interface BadgeProps {
  children: ReactNode
  variant?: BadgeVariant
  className?: string
}

const VARIANT_STYLES: Record<BadgeVariant, string> = {
  neutral: 'bg-surface-subtle text-ink-secondary border-border',
  brand: 'bg-brand-soft text-brand border-brand-border',
  preview: 'bg-preview-bg text-preview-text border-preview-border',
  success: 'bg-success-bg text-success-text border-success-border',
  info: 'bg-info-bg text-info-text border-info-border',
}

export function Badge({ children, variant = 'neutral', className = '' }: BadgeProps) {
  return (
    <span
      className={`inline-flex items-center gap-1.5 rounded-full border px-2.5 py-0.5 text-xs font-medium whitespace-nowrap ${VARIANT_STYLES[variant]} ${className}`}
    >
      {children}
    </span>
  )
}
