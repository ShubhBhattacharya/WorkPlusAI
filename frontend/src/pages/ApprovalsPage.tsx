import { useState } from 'react'
import { CheckCheck, History, ShieldCheck, XCircle } from 'lucide-react'
import { Badge } from '../components/ui/Badge'
import { Button } from '../components/ui/Button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '../components/ui/Card'
import { EmptyState } from '../components/ui/EmptyState'
import { PageHeader } from '../components/ui/PageHeader'
import { useDocumentTitle } from '../hooks/useDocumentTitle'

type ApprovalTab = 'pending' | 'approved' | 'rejected'

const APPROVAL_TABS: readonly { id: ApprovalTab; label: string }[] = [
  { id: 'pending', label: 'Pending Review' },
  { id: 'approved', label: 'Approved' },
  { id: 'rejected', label: 'Rejected' },
]

export function ApprovalsPage() {
  useDocumentTitle('Approvals')
  const [activeTab, setActiveTab] = useState<ApprovalTab>('pending')

  return (
    <div className="space-y-6">
      <PageHeader
        title="Approvals"
        description="Human-in-the-loop review queue for AI-generated task recommendations with individual and bulk actions."
        badgeLabel="Backend Pending"
        actions={
          <>
            <Button variant="outline" disabled title="No items available in preview mode">
              <XCircle className="h-4 w-4" aria-hidden="true" />
              Reject Selected
            </Button>
            <Button variant="primary" disabled title="Bulk approval requires backend authorization">
              <CheckCheck className="h-4 w-4" aria-hidden="true" />
              Approve Selected
            </Button>
          </>
        }
      />

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-3">
        <Card className="lg:col-span-2">
          <CardHeader className="pb-0">
            <div className="flex w-full flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
              <div role="tablist" aria-label="Approval queue filter" className="flex flex-wrap gap-1">
                {APPROVAL_TABS.map((tab) => {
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
              <div className="pb-3 sm:pb-2">
                <Badge variant="neutral">Bulk review supported</Badge>
              </div>
            </div>
          </CardHeader>

          <CardContent>
            <div className="rounded-lg border border-dashed border-border bg-canvas/60">
              <EmptyState
                icon={ShieldCheck}
                title={`No ${activeTab} recommendations`}
                description="AI task recommendations clearly show their reasoning and supporting report evidence before approval. Individual and bulk decisions will require authorized manager permissions on the backend."
              />
            </div>
          </CardContent>
        </Card>

        <Card className="h-fit">
          <CardHeader>
            <div>
              <CardTitle>Approval Rules &amp; Audit</CardTitle>
              <CardDescription>
                Control safeguards enforced for recommendation reviews.
              </CardDescription>
            </div>
          </CardHeader>
          <CardContent className="space-y-3 text-xs text-ink-secondary">
            <div className="rounded-lg border border-border bg-canvas p-3">
              <p className="font-semibold text-ink-primary">Clear Distinction</p>
              <p className="mt-1 leading-relaxed">
                Suggested AI tasks are never mixed with approved assignments until a manager
                approves them.
              </p>
            </div>
            <div className="rounded-lg border border-border bg-canvas p-3">
              <p className="font-semibold text-ink-primary">Validated Bulk Approval</p>
              <p className="mt-1 leading-relaxed">
                Every item in a bulk selection is individually validated and logged; unauthorized
                items are never silently approved.
              </p>
            </div>
            <div className="flex items-start gap-2 rounded-lg border border-border bg-canvas p-3">
              <History className="mt-0.5 h-3.5 w-3.5 shrink-0 text-ink-muted" aria-hidden="true" />
              <p className="leading-relaxed">
                Decision history (approver, timestamp, outcome) will be stored in the audit log.
              </p>
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  )
}
