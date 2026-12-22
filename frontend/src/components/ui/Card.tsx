import type { HTMLAttributes, ReactNode } from 'react'

interface CardProps extends HTMLAttributes<HTMLElement> {
  children: ReactNode
  className?: string
  as?: 'div' | 'section' | 'article'
}

export function Card({
  children,
  className = '',
  as: Component = 'section',
  ...props
}: CardProps) {
  return (
    <Component
      className={`rounded-xl border border-border bg-surface shadow-[var(--shadow-card)] ${className}`}
      {...props}
    >
      {children}
    </Component>
  )
}

interface CardHeaderProps {
  children: ReactNode
  className?: string
}

export function CardHeader({ children, className = '' }: CardHeaderProps) {
  return (
    <div
      className={`flex flex-wrap items-start justify-between gap-3 border-b border-border px-5 py-4 ${className}`}
    >
      {children}
    </div>
  )
}

interface CardTitleProps {
  children: ReactNode
  className?: string
  as?: 'h2' | 'h3'
}

export function CardTitle({ children, className = '', as: Component = 'h2' }: CardTitleProps) {
  return (
    <Component className={`text-sm font-semibold text-ink-primary ${className}`}>
      {children}
    </Component>
  )
}

interface CardDescriptionProps {
  children: ReactNode
  className?: string
}

export function CardDescription({ children, className = '' }: CardDescriptionProps) {
  return <p className={`mt-0.5 text-xs text-ink-muted ${className}`}>{children}</p>
}

interface CardContentProps {
  children: ReactNode
  className?: string
}

export function CardContent({ children, className = '' }: CardContentProps) {
  return <div className={`p-5 ${className}`}>{children}</div>
}
