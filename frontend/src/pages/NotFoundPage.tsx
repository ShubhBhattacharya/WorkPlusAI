import { Link } from 'react-router-dom'
import { ArrowLeft, Compass } from 'lucide-react'
import { Card, CardContent } from '../components/ui/Card'
import { useDocumentTitle } from '../hooks/useDocumentTitle'

export function NotFoundPage() {
  useDocumentTitle('Page Not Found')

  return (
    <Card>
      <CardContent className="flex flex-col items-center justify-center px-6 py-16 text-center">
        <div
          className="mb-4 flex h-12 w-12 items-center justify-center rounded-xl border border-border bg-surface-subtle text-ink-muted"
          aria-hidden="true"
        >
          <Compass className="h-5 w-5" strokeWidth={1.75} />
        </div>
        <h1 className="text-xl font-semibold tracking-tight text-ink-primary">Page not found</h1>
        <p className="mt-1.5 max-w-md text-sm leading-relaxed text-ink-secondary">
          The requested route does not exist in the WorkPlus AI preview workspace. Return to the
          Overview dashboard to continue navigating.
        </p>
        <Link
          to="/"
          className="mt-5 inline-flex h-9 shrink-0 items-center gap-2 rounded-lg bg-brand px-4 text-sm font-medium whitespace-nowrap text-white transition-colors hover:bg-brand-hover"
        >
          <ArrowLeft className="h-4 w-4" aria-hidden="true" />
          Back to Overview
        </Link>
      </CardContent>
    </Card>
  )
}
