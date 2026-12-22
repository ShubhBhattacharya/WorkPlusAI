import { FolderKanban, Plus, Search } from 'lucide-react'
import { Button } from '../components/ui/Button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '../components/ui/Card'
import { EmptyState } from '../components/ui/EmptyState'
import { PageHeader } from '../components/ui/PageHeader'
import { useDocumentTitle } from '../hooks/useDocumentTitle'

export function ProjectsPage() {
  useDocumentTitle('Projects')

  return (
    <div className="space-y-6">
      <PageHeader
        title="Projects"
        description="Monitor organization projects, assigned teams, progress tracking, and project-level risks."
        badgeLabel="Backend Pending"
        actions={
          <Button variant="primary" disabled title="Project creation requires backend integration">
            <Plus className="h-4 w-4" aria-hidden="true" />
            Create Project
          </Button>
        }
      />

      <Card>
        <CardHeader>
          <div className="flex w-full flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
            <div>
              <CardTitle>Organization Projects</CardTitle>
              <CardDescription>
                Tenant-isolated directory of projects accessible to your role.
              </CardDescription>
            </div>
            <div className="relative w-full sm:w-64">
              <Search
                className="pointer-events-none absolute top-1/2 left-3 h-3.5 w-3.5 -translate-y-1/2 text-ink-muted"
                aria-hidden="true"
              />
              <input
                type="search"
                disabled
                aria-label="Search projects (disabled in preview)"
                placeholder="Search projects (offline)..."
                className="h-9 w-full rounded-lg border border-border bg-surface-subtle pl-8 pr-3 text-xs text-ink-secondary placeholder:text-ink-muted disabled:cursor-not-allowed"
              />
            </div>
          </div>
        </CardHeader>
        <CardContent>
          <div className="rounded-lg border border-dashed border-border bg-canvas/60">
            <EmptyState
              icon={FolderKanban}
              title="No projects available"
              description="Projects belong to isolated organization workspaces and require backend authorization. Once connected, you can track members, milestones, tasks, and AI project summaries here."
            />
          </div>
        </CardContent>
      </Card>

      <div className="grid grid-cols-1 gap-4 md:grid-cols-3">
        <Card className="p-4">
          <p className="text-xs font-semibold text-ink-primary">Project Membership</p>
          <p className="mt-1 text-xs leading-relaxed text-ink-secondary">
            Owners, Admins, and authorized Managers configure project access and team assignments.
          </p>
        </Card>
        <Card className="p-4">
          <p className="text-xs font-semibold text-ink-primary">Progress Tracking</p>
          <p className="mt-1 text-xs leading-relaxed text-ink-secondary">
            Deterministic calculations derive progress metrics directly from task records.
          </p>
        </Card>
        <Card className="p-4">
          <p className="text-xs font-semibold text-ink-primary">Risk &amp; Blocker Analysis</p>
          <p className="mt-1 text-xs leading-relaxed text-ink-secondary">
            AI highlights recurring project blockers backed by linked employee reports.
          </p>
        </Card>
      </div>
    </div>
  )
}
