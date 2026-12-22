import { useForm } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { z } from 'zod'
import { Lock, RotateCcw } from 'lucide-react'
import { Badge } from '../../../components/ui/Badge'
import { Button } from '../../../components/ui/Button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '../../../components/ui/Card'

const dailyReportSchema = z.object({
  reportDate: z.string().min(1, 'Select a report date.'),
  completedWork: z
    .string()
    .trim()
    .min(10, 'Describe completed work in at least 10 characters.'),
  pendingWork: z.string().trim().min(5, 'List pending items or enter "None".'),
  blockers: z.string().trim().optional(),
})

type DailyReportFormValues = z.infer<typeof dailyReportSchema>

function getTodayIso(): string {
  return new Date().toISOString().slice(0, 10)
}

export function DailyReportPreviewForm() {
  const {
    register,
    reset,
    formState: { errors, isDirty, isValid },
  } = useForm<DailyReportFormValues>({
    resolver: zodResolver(dailyReportSchema),
    mode: 'onChange',
    defaultValues: {
      reportDate: getTodayIso(),
      completedWork: '',
      pendingWork: '',
      blockers: '',
    },
  })

  return (
    <Card>
      <CardHeader>
        <div>
          <div className="flex flex-wrap items-center gap-2">
            <CardTitle>Structured Daily Report</CardTitle>
            <Badge variant="preview">Draft schema preview</Badge>
          </div>
          <CardDescription>
            Required sections aligned with WorkPlus AI reporting rules (completed work, pending
            work, and blockers).
          </CardDescription>
        </div>
        {isDirty ? (
          <Badge variant={isValid ? 'success' : 'neutral'}>
            {isValid ? 'Schema valid (local only)' : 'Validation incomplete'}
          </Badge>
        ) : null}
      </CardHeader>

      <CardContent>
        <form
          onSubmit={(event) => event.preventDefault()}
          className="space-y-4"
          noValidate
        >
          <div>
            <label
              htmlFor="reportDate"
              className="block text-xs font-medium text-ink-primary"
            >
              Report Date <span className="text-red-600">*</span>
            </label>
            <input
              id="reportDate"
              type="date"
              {...register('reportDate')}
              aria-invalid={Boolean(errors.reportDate)}
              className="mt-1.5 block w-full max-w-xs rounded-lg border border-border bg-surface px-3 py-2 text-sm text-ink-primary transition-colors focus:border-brand focus:outline-none focus:ring-2 focus:ring-brand/15"
            />
            {errors.reportDate ? (
              <p className="mt-1 text-xs text-red-600">{errors.reportDate.message}</p>
            ) : null}
          </div>

          <div>
            <label
              htmlFor="completedWork"
              className="block text-xs font-medium text-ink-primary"
            >
              Completed Work <span className="text-red-600">*</span>
            </label>
            <textarea
              id="completedWork"
              rows={3}
              placeholder="Outline key tasks completed today, linked outcomes, or milestones reached..."
              {...register('completedWork')}
              aria-invalid={Boolean(errors.completedWork)}
              className="mt-1.5 block w-full rounded-lg border border-border bg-surface px-3 py-2 text-sm text-ink-primary placeholder:text-ink-muted/80 transition-colors focus:border-brand focus:outline-none focus:ring-2 focus:ring-brand/15"
            />
            {errors.completedWork ? (
              <p className="mt-1 text-xs text-red-600">{errors.completedWork.message}</p>
            ) : null}
          </div>

          <div>
            <label
              htmlFor="pendingWork"
              className="block text-xs font-medium text-ink-primary"
            >
              Pending Work <span className="text-red-600">*</span>
            </label>
            <textarea
              id="pendingWork"
              rows={2}
              placeholder="List tasks remaining in progress or queued for the next workday..."
              {...register('pendingWork')}
              aria-invalid={Boolean(errors.pendingWork)}
              className="mt-1.5 block w-full rounded-lg border border-border bg-surface px-3 py-2 text-sm text-ink-primary placeholder:text-ink-muted/80 transition-colors focus:border-brand focus:outline-none focus:ring-2 focus:ring-brand/15"
            />
            {errors.pendingWork ? (
              <p className="mt-1 text-xs text-red-600">{errors.pendingWork.message}</p>
            ) : null}
          </div>

          <div>
            <label
              htmlFor="blockers"
              className="block text-xs font-medium text-ink-primary"
            >
              Blockers &amp; Risks <span className="text-ink-muted font-normal">(optional)</span>
            </label>
            <textarea
              id="blockers"
              rows={2}
              placeholder="Note dependencies, missing approvals, or technical risks requiring attention..."
              {...register('blockers')}
              className="mt-1.5 block w-full rounded-lg border border-border bg-surface px-3 py-2 text-sm text-ink-primary placeholder:text-ink-muted/80 transition-colors focus:border-brand focus:outline-none focus:ring-2 focus:ring-brand/15"
            />
          </div>

          <div className="flex flex-col gap-3 border-t border-border pt-4 sm:flex-row sm:items-center sm:justify-between">
            <p className="flex items-center gap-1.5 text-xs text-ink-muted">
              <Lock className="h-3.5 w-3.5 shrink-0" aria-hidden="true" />
              Submission is disabled until authentication and the backend API are connected.
            </p>
            <div className="flex shrink-0 items-center gap-2">
              <Button
                variant="outline"
                size="sm"
                onClick={() =>
                  reset({
                    reportDate: getTodayIso(),
                    completedWork: '',
                    pendingWork: '',
                    blockers: '',
                  })
                }
              >
                <RotateCcw className="h-3.5 w-3.5" aria-hidden="true" />
                Reset
              </Button>
              <Button variant="primary" size="sm" disabled>
                Submit Report
              </Button>
            </div>
          </div>
        </form>
      </CardContent>
    </Card>
  )
}
