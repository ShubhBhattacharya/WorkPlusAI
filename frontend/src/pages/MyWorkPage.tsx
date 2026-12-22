import { useState } from 'react'
import { CheckSquare, Clock, AlertCircle, Plus, ListFilter } from 'lucide-react'
import { Badge } from '../components/ui/Badge'
import { Button } from '../components/ui/Button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '../components/ui/Card'
import { EmptyState } from '../components/ui/EmptyState'
import { PageHeader } from '../components/ui/PageHeader'
import { useDocumentTitle } from '../hooks/useDocumentTitle'

type TaskTab = 'assigned' | 'in_progress' | 'blocked' | 'completed'

const TASK_TABS: readonly { id: TaskTab; label: string }[] = [
  { id: 'assigned', label: 'All Assigned' },
  { id: 'in_progress', label: 'In Progress' },
  { id: 'blocked', label: 'Blocked' },
  { id: 'completed', label: 'Completed' },
]

export function MyWorkPage() {
  useDocumentTitle('My Work')
  const [activeTab, setActiveTab] = useState<TaskTab>('assigned')

  const activeLabel = TASK_TABS.find((t) => t.id === activeTab)?.label ?? 'Tasks'

  return (
    <div className="space-y-6">
      <PageHeader
        title="My Work"
        description="Track assigned tasks, update statuses, manage deadlines, and escalate blockers."
        badgeLabel="Backend Pending"
        actions={
          <Button variant="primary" disabled title="Task creation requires backend integration">
            <Plus className="h-4 w-4" aria-hidden="true" />
            New Task
          </Button>
        }
      />

      {/* Summary slot row */}
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-3">
        <Card className="p-4">
          <div className="flex items-center gap-2 text-xs font-medium text-ink-muted">
            <CheckSquare className="h-4 w-4" aria-hidden="true" />
            Assigned to Me
          </div>
          <p className="mt-2 text-2xl font-semibold text-ink-primary tabular-nums">—</p>
          <p className="mt-1 text-xs text-ink-muted">Sign-in &amp; API required</p>
        </Card>
        <Card className="p-4">
          <div className="flex items-center gap-2 text-xs font-medium text-ink-muted">
            <Clock className="h-4 w-4" aria-hidden="true" />
            Due This Week
          </div>
          <p className="mt-2 text-2xl font-semibold text-ink-primary tabular-nums">—</p>
          <p className="mt-1 text-xs text-ink-muted">No task deadlines loaded</p>
        </Card>
        <Card className="p-4">
          <div className="flex items-center gap-2 text-xs font-medium text-ink-muted">
            <AlertCircle className="h-4 w-4" aria-hidden="true" />
            Blocked Items
          </div>
          <p className="mt-2 text-2xl font-semibold text-ink-primary tabular-nums">—</p>
          <p className="mt-1 text-xs text-ink-muted">No blocker records loaded</p>
        </Card>
      </div>

      <Card>
        <CardHeader className="pb-0">
          <div className="flex w-full flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
            <div role="tablist" aria-label="Task status filter" className="flex flex-wrap gap-1">
              {TASK_TABS.map((tab) => {
                const isSelected = activeTab === tab.id
                return (
                  <button
                    key={tab.id}
                    type="button"
                    role="tab"
                    aria-selected={isSelected}
                    onClick={() => setActiveTab(tab.id)}
                    className={`border-b-2 px-3 py-2.5 text-xs font-medium transition-colors cursor-pointer ${
                      isSelected
                        ? 'border-brand text-brand'
                        : 'border-transparent text-ink-secondary hover:text-ink-primary'
                    }`}
                  >
                    {tab.label}
                  </button>
                )
              })}
            </div>
            <div className="flex items-center gap-2 pb-3 sm:pb-2">
              <Badge variant="neutral">
                <ListFilter className="h-3 w-3" aria-hidden="true" />
                Filters offline
              </Badge>
            </div>
          </div>
        </CardHeader>
        <CardContent>
          <div className="rounded-lg border border-dashed border-border bg-canvas/60">
            <EmptyState
              icon={CheckSquare}
              title={`No ${activeLabel.toLowerCase()} tasks available`}
              description="Approved AI task recommendations and manually created tasks scoped to your user membership will appear here once authentication and backend task APIs are connected."
            />
          </div>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <div>
            <CardTitle>Task Lifecycle Expectations</CardTitle>
            <CardDescription>
              Defined workflow rules from the WorkPlus AI acceptance criteria.
            </CardDescription>
          </div>
        </CardHeader>
        <CardContent className="grid grid-cols-1 gap-4 text-xs text-ink-secondary md:grid-cols-3">
          <div className="rounded-lg border border-border bg-canvas p-3.5">
            <p className="font-semibold text-ink-primary">Structured Attributes</p>
            <p className="mt-1 leading-relaxed">
              Every task includes title, description, priority, status, optional deadline, and
              project reference.
            </p>
          </div>
          <div className="rounded-lg border border-border bg-canvas p-3.5">
            <p className="font-semibold text-ink-primary">Role-Scoped Visibility</p>
            <p className="mt-1 leading-relaxed">
              Users access only tasks authorized by their organization role and project membership.
            </p>
          </div>
          <div className="rounded-lg border border-border bg-canvas p-3.5">
            <p className="font-semibold text-ink-primary">Traceable Updates</p>
            <p className="mt-1 leading-relaxed">
              Status changes and approvals remain traceable in the backend audit log.
            </p>
          </div>
        </CardContent>
      </Card>
    </div>
  )
}
