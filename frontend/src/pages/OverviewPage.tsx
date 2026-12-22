import { Link } from 'react-router-dom'
import { FileText, ShieldCheck } from 'lucide-react'
import { PageHeader } from '../components/ui/PageHeader'
import { useDocumentTitle } from '../hooks/useDocumentTitle'
import { OverviewMetricsGrid } from '../features/overview/components/OverviewMetricsGrid'
import { TodaysWorkSummary } from '../features/overview/components/TodaysWorkSummary'
import { ProjectOverviewPanel } from '../features/overview/components/ProjectOverviewPanel'
import { AiInsightsPanel } from '../features/overview/components/AiInsightsPanel'
import { PendingApprovalsPanel } from '../features/overview/components/PendingApprovalsPanel'
import { RecentActivityPanel } from '../features/overview/components/RecentActivityPanel'

export function OverviewPage() {
  useDocumentTitle('Overview')

  return (
    <div className="space-y-6">
      <PageHeader
        title="Workspace Overview"
        description="Operational visibility into daily work, project progress, AI analysis, and human approvals."
        badgeLabel="Phase 1 Foundation"
        actions={
          <>
            <Link
              to="/daily-reports"
              className="inline-flex h-9 items-center gap-2 rounded-lg border border-border bg-surface px-3.5 text-sm font-medium text-ink-primary transition-colors hover:bg-surface-subtle"
            >
              <FileText className="h-4 w-4 text-ink-secondary" aria-hidden="true" />
              Daily Reports
            </Link>
            <Link
              to="/approvals"
              className="inline-flex h-9 items-center gap-2 rounded-lg bg-brand px-3.5 text-sm font-medium text-white transition-colors hover:bg-brand-hover"
            >
              <ShieldCheck className="h-4 w-4" aria-hidden="true" />
              Approvals Queue
            </Link>
          </>
        }
      />

      <OverviewMetricsGrid />

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-3">
        <div className="space-y-6 lg:col-span-2">
          <TodaysWorkSummary />
          <ProjectOverviewPanel />
        </div>

        <div className="space-y-6">
          <AiInsightsPanel />
          <PendingApprovalsPanel />
        </div>
      </div>

      <RecentActivityPanel />
    </div>
  )
}
