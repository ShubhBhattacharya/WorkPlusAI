import { useState } from 'react'
import { BarChart3, FolderKanban, Play, ShieldAlert, Sparkles, User, Users } from 'lucide-react'
import type { LucideIcon } from 'lucide-react'
import { Badge } from '../components/ui/Badge'
import { Button } from '../components/ui/Button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '../components/ui/Card'
import { EmptyState } from '../components/ui/EmptyState'
import { PageHeader } from '../components/ui/PageHeader'
import { useDocumentTitle } from '../hooks/useDocumentTitle'
import type { AnalysisScope } from '../types/domain'

const SCOPE_OPTIONS: readonly {
  id: AnalysisScope
  label: string
  icon: LucideIcon
  description: string
}[] = [
  {
    id: 'individual',
    label: 'Individual',
    icon: User,
    description:
      'Summarizes completed work, pending tasks, blockers, and risks from an individual employee’s authorized reports.',
  },
  {
    id: 'team',
    label: 'Team',
    icon: Users,
    description:
      'Surfaces shared blockers, pending workload, and coordination bottlenecks across authorized team reports.',
  },
  {
    id: 'project',
    label: 'Project',
    icon: FolderKanban,
    description:
      'Consolidates progress summaries, outstanding deliverables, and reported risks at the project level.',
  },
]

export function AiInsightsPage() {
  useDocumentTitle('AI Insights')
  const [scope, setScope] = useState<AnalysisScope>('individual')

  const activeScope = SCOPE_OPTIONS.find((item) => item.id === scope) ?? SCOPE_OPTIONS[0]

  return (
    <div className="space-y-6">
      <PageHeader
        title="AI Insights"
        description="Structured automatic and on-demand work analysis backed by verified daily report evidence."
        badgeLabel="AI Gateway Pending"
        actions={
          <Button variant="primary" disabled title="AI analysis requires backend AI Gateway">
            <Play className="h-3.5 w-3.5" aria-hidden="true" />
            Run Analysis
          </Button>
        }
      />

      <Card>
        <CardHeader className="pb-0">
          <div className="flex w-full flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
            <div role="tablist" aria-label="Analysis scope" className="flex flex-wrap gap-1">
              {SCOPE_OPTIONS.map((option) => {
                const Icon = option.icon
                const isSelected = scope === option.id
                return (
                  <button
                    key={option.id}
                    type="button"
                    role="tab"
                    aria-selected={isSelected}
                    onClick={() => setScope(option.id)}
                    className={`inline-flex items-center gap-1.5 border-b-2 px-3 py-2.5 text-xs font-medium transition-colors cursor-pointer ${
                      isSelected
                        ? 'border-brand text-brand'
                        : 'border-transparent text-ink-secondary hover:text-ink-primary'
                    }`}
                  >
                    <Icon className="h-3.5 w-3.5" aria-hidden="true" />
                    {option.label}
                  </button>
                )
              })}
            </div>
            <div className="pb-3 sm:pb-2">
              <Badge variant="brand">Provider-independent AI Gateway</Badge>
            </div>
          </div>
        </CardHeader>

        <CardContent className="space-y-5">
          <p className="text-xs text-ink-secondary">{activeScope.description}</p>

          <div className="grid grid-cols-1 gap-5 lg:grid-cols-2">
            <div className="rounded-lg border border-dashed border-border bg-canvas/60">
              <EmptyState
                icon={Sparkles}
                title={`No ${activeScope.label.toLowerCase()} analysis available`}
                description="Structured AI summaries, blocker detections, and evidence references will appear here once daily reports and the backend AI Gateway are integrated."
              />
            </div>

            <div className="rounded-lg border border-dashed border-border bg-canvas/60">
              <EmptyState
                icon={BarChart3}
                title="Analytics chart area"
                description="Operational trend visualizations (powered by Recharts) will render strictly from deterministic backend calculations — no fabricated preview charts are displayed."
              />
            </div>
          </div>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <div>
            <div className="flex items-center gap-2">
              <CardTitle>AI Responsibilities &amp; Safeguards</CardTitle>
              <Badge variant="info">
                <ShieldAlert className="h-3 w-3" aria-hidden="true" />
                PRD Policy
              </Badge>
            </div>
            <CardDescription>
              Guardrails governing how AI analysis operates inside WorkPlus AI.
            </CardDescription>
          </div>
        </CardHeader>
        <CardContent className="grid grid-cols-1 gap-4 text-xs text-ink-secondary md:grid-cols-2">
          <div className="rounded-lg border border-border bg-canvas p-4">
            <p className="font-semibold text-ink-primary">AI Assists With</p>
            <ul className="mt-2 space-y-1.5">
              <li>• Summarizing authorized daily work reports</li>
              <li>• Identifying potential blockers, risks, and pending work</li>
              <li>• Generating explainable next-task recommendations</li>
              <li>• Flagging low-confidence or incomplete information</li>
            </ul>
          </div>
          <div className="rounded-lg border border-border bg-canvas p-4">
            <p className="font-semibold text-ink-primary">AI Must Never</p>
            <ul className="mt-2 space-y-1.5">
              <li>• Invent employee activity or unsupported performance claims</li>
              <li>• Make hiring, firing, salary, or disciplinary decisions</li>
              <li>• Bypass required human approval for task assignments</li>
              <li>• Present unverified output as deterministic fact</li>
            </ul>
          </div>
        </CardContent>
      </Card>
    </div>
  )
}
