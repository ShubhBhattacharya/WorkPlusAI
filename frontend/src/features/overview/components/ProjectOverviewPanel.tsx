import { Link } from 'react-router-dom'
import { ArrowRight, FolderKanban } from 'lucide-react'
import { Badge } from '../../../components/ui/Badge'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '../../../components/ui/Card'
import { EmptyState } from '../../../components/ui/EmptyState'

export function ProjectOverviewPanel() {
  return (
    <Card>
      <CardHeader>
        <div>
          <CardTitle>Project Overview</CardTitle>
          <CardDescription>
            Status, milestones, and team allocation across authorized organization projects.
          </CardDescription>
        </div>
        <Link
          to="/projects"
          className="inline-flex items-center gap-1 text-xs font-medium text-brand transition-colors hover:text-brand-hover"
        >
          View Projects
          <ArrowRight className="h-3.5 w-3.5" aria-hidden="true" />
        </Link>
      </CardHeader>
      <CardContent>
        <div className="rounded-lg border border-dashed border-border bg-canvas/60">
          <EmptyState
            compact
            icon={FolderKanban}
            title="No projects loaded"
            description="Project progress tracking requires backend API and organization-level authorization. Active projects and milestone health will appear here once configured."
            action={<Badge variant="neutral">API integration pending</Badge>}
          />
        </div>
      </CardContent>
    </Card>
  )
}
