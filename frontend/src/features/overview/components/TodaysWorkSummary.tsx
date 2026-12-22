import { Link } from 'react-router-dom'
import { AlertCircle, ArrowRight, CheckCircle2, Clock } from 'lucide-react'
import { Badge } from '../../../components/ui/Badge'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '../../../components/ui/Card'
import { EmptyState } from '../../../components/ui/EmptyState'

const SUMMARY_CATEGORIES = [
  { id: 'completed', label: 'Completed Work', icon: CheckCircle2 },
  { id: 'pending', label: 'Pending Work', icon: Clock },
  { id: 'blockers', label: 'Reported Blockers', icon: AlertCircle },
] as const

export function TodaysWorkSummary() {
  return (
    <Card>
      <CardHeader>
        <div>
          <CardTitle>Today&apos;s Work Summary</CardTitle>
          <CardDescription>
            Aggregated view of daily progress, pending tasks, and reported blockers.
          </CardDescription>
        </div>
        <Badge variant="neutral">Awaiting data</Badge>
      </CardHeader>
      <CardContent className="space-y-4">
        <div className="grid grid-cols-1 gap-3 sm:grid-cols-3">
          {SUMMARY_CATEGORIES.map(({ id, label, icon: Icon }) => (
            <div
              key={id}
              className="rounded-lg border border-border bg-canvas px-3.5 py-3"
            >
              <div className="flex items-center gap-2 text-xs font-medium text-ink-secondary">
                <Icon className="h-3.5 w-3.5 text-ink-muted" aria-hidden="true" />
                <span>{label}</span>
              </div>
              <p className="mt-2 text-lg font-semibold text-ink-primary tabular-nums">—</p>
              <p className="text-[11px] text-ink-muted">No report entries yet</p>
            </div>
          ))}
        </div>

        <div className="rounded-lg border border-dashed border-border bg-canvas/60">
          <EmptyState
            compact
            icon={Clock}
            title="No daily work summary available"
            description="Once daily reports and task tracking are connected to the backend, today's completed items, pending work, and blockers will be summarized here."
            action={
              <Link
                to="/daily-reports"
                className="inline-flex h-8 items-center gap-1.5 rounded-lg border border-border bg-surface px-3 text-xs font-medium text-ink-primary transition-colors hover:bg-surface-subtle"
              >
                Preview Daily Reports layout
                <ArrowRight className="h-3.5 w-3.5" aria-hidden="true" />
              </Link>
            }
          />
        </div>
      </CardContent>
    </Card>
  )
}
