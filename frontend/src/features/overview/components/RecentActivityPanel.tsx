import { Activity } from 'lucide-react'
import { Badge } from '../../../components/ui/Badge'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '../../../components/ui/Card'
import { EmptyState } from '../../../components/ui/EmptyState'

export function RecentActivityPanel() {
  return (
    <Card>
      <CardHeader>
        <div>
          <CardTitle>Recent Activity</CardTitle>
          <CardDescription>
            Auditable workspace events including reports, task updates, and approvals.
          </CardDescription>
        </div>
        <Badge variant="neutral">Audit log offline</Badge>
      </CardHeader>
      <CardContent>
        <div className="rounded-lg border border-dashed border-border bg-canvas/60">
          <EmptyState
            compact
            icon={Activity}
            title="No recent workspace activity"
            description="Activity events are recorded by the backend audit log with actor, action, timestamp, and resource details. Events will populate after backend integration."
          />
        </div>
      </CardContent>
    </Card>
  )
}
