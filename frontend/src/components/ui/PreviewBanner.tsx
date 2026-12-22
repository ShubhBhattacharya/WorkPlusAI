import { Info } from 'lucide-react'

interface PreviewBannerProps {
  className?: string
}

export function PreviewBanner({ className = '' }: PreviewBannerProps) {
  return (
    <div
      role="status"
      aria-live="polite"
      className={`flex items-start gap-2.5 rounded-lg border border-preview-border bg-preview-bg px-3.5 py-2.5 text-xs text-preview-text ${className}`}
    >
      <Info className="mt-0.5 h-3.5 w-3.5 shrink-0" aria-hidden="true" />
      <p className="leading-relaxed">
        <span className="font-semibold">Frontend Preview:</span> Authentication and the backend
        API are not yet connected. Metric slots and empty states represent the interface structure
        with no live organization data.
      </p>
    </div>
  )
}
