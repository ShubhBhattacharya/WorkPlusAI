import { Link } from 'react-router-dom'
import { ArrowRight, ShieldCheck } from 'lucide-react'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '../../../components/ui/Card'
import { EmptyState } from '../../../components/ui/EmptyState'

export function PendingApprovalsPanel() {
  return (
    <Card>
      <CardHeader>
        <div>
          <CardTitle>Pending Approvals</CardTitle>
          <CardDescription>
            Human review required before AI recommendations become assigned tasks.
          </CardDescription>
        </div>
      </CardHeader>
      <CardContent>
        <div className="rounded-lg border border-dashed border-border bg-canvas/60">
          <EmptyState
            compact
            icon={ShieldCheck}
            title="Approval queue is empty"
            description="Individual and bulk manager approvals for AI task recommendations will appear here once planning workflows are connected."
            action={
              <Link
                to="/approvals"
                className="inline-flex h-8 items-center gap-1.5 rounded-lg border border-border bg-surface px-3 text-xs font-medium text-ink-primary transition-colors hover:bg-surface-subtle"
              >
                Open Approvals
                <ArrowRight className="h-3.5 w-3.5" aria-hidden="true" />
              </Link>
            }
          />
        </div>
      </CardContent>
    </Card>
  )
}
