import { useState } from 'react'
import { FileText, History, MessageSquareText } from 'lucide-react'
import { Badge } from '../components/ui/Badge'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '../components/ui/Card'
import { EmptyState } from '../components/ui/EmptyState'
import { PageHeader } from '../components/ui/PageHeader'
import { useDocumentTitle } from '../hooks/useDocumentTitle'
import { DailyReportPreviewForm } from '../features/reports/components/DailyReportPreviewForm'

type ReportingMode = 'structured' | 'ai-chat'

export function DailyReportsPage() {
  useDocumentTitle('Daily Reports')
  const [mode, setMode] = useState<ReportingMode>('structured')

  return (
    <div className="space-y-6">
      <PageHeader
        title="Daily Reports"
        description="Submit daily progress through a structured form or conversational AI reporting, and review submission history."
        badgeLabel="Preview Schema"
        actions={
          <div
            role="tablist"
            aria-label="Reporting mode"
            className="inline-flex rounded-lg border border-border bg-surface p-0.5"
          >
            <button
              type="button"
              role="tab"
              aria-selected={mode === 'structured'}
              onClick={() => setMode('structured')}
              className={`inline-flex h-8 items-center gap-1.5 rounded-md px-3 text-xs font-medium transition-colors cursor-pointer ${
                mode === 'structured'
                  ? 'bg-brand-soft text-brand'
                  : 'text-ink-secondary hover:text-ink-primary'
              }`}
            >
              <FileText className="h-3.5 w-3.5" aria-hidden="true" />
              Structured Form
            </button>
            <button
              type="button"
              role="tab"
              aria-selected={mode === 'ai-chat'}
              onClick={() => setMode('ai-chat')}
              className={`inline-flex h-8 items-center gap-1.5 rounded-md px-3 text-xs font-medium transition-colors cursor-pointer ${
                mode === 'ai-chat'
                  ? 'bg-brand-soft text-brand'
                  : 'text-ink-secondary hover:text-ink-primary'
              }`}
            >
              <MessageSquareText className="h-3.5 w-3.5" aria-hidden="true" />
              AI Chat Reporting
            </button>
          </div>
        }
      />

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-3">
        <div className="lg:col-span-2">
          {mode === 'structured' ? (
            <DailyReportPreviewForm />
          ) : (
            <Card>
              <CardHeader>
                <div>
                  <div className="flex items-center gap-2">
                    <CardTitle>AI Conversational Reporting</CardTitle>
                    <Badge variant="brand">Planned MVP</Badge>
                  </div>
                  <CardDescription>
                    Extract structured completed work, pending items, and blockers from a natural
                    conversation.
                  </CardDescription>
                </div>
              </CardHeader>
              <CardContent>
                <div className="rounded-lg border border-dashed border-border bg-canvas/60">
                  <EmptyState
                    icon={MessageSquareText}
                    title="AI chat reporting is not yet connected"
                    description="Once the provider-independent AI Gateway is implemented, employees will be able to draft reports conversationally, verify missing details, and review structured output before submitting. AI will not invent missing work details."
                  />
                </div>
              </CardContent>
            </Card>
          )}
        </div>

        <Card className="h-fit">
          <CardHeader>
            <div>
              <CardTitle>Report History</CardTitle>
              <CardDescription>
                Authorized past submissions and edit audit trail.
              </CardDescription>
            </div>
            <Badge variant="neutral">Offline</Badge>
          </CardHeader>
          <CardContent>
            <div className="rounded-lg border border-dashed border-border bg-canvas/60">
              <EmptyState
                compact
                icon={History}
                title="No reports submitted"
                description="Historical daily reports and audit timestamps will load from the backend once authentication and database integration are complete."
              />
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  )
}
