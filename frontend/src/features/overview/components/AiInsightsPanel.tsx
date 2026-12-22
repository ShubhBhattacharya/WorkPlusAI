import { Link } from 'react-router-dom'
import { ArrowRight, Info, Sparkles } from 'lucide-react'
import { Badge } from '../../../components/ui/Badge'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '../../../components/ui/Card'
import { EmptyState } from '../../../components/ui/EmptyState'

export function AiInsightsPanel() {
  return (
    <Card className="border-brand-border/80">
      <CardHeader className="bg-brand-soft/40">
        <div>
          <div className="flex items-center gap-2">
            <CardTitle>AI Insights</CardTitle>
            <Badge variant="brand">AI Analyst</Badge>
          </div>
          <CardDescription>
            Evidence-linked insights across individual, team, and project reports.
          </CardDescription>
        </div>
      </CardHeader>
      <CardContent className="space-y-4">
        <div className="rounded-lg border border-dashed border-border bg-canvas/60">
          <EmptyState
            compact
            icon={Sparkles}
            title="No AI analysis generated yet"
            description="Automatic daily and manual on-demand analysis will run once daily reports and the provider-independent AI Gateway are connected."
            action={
              <Link
                to="/ai-insights"
                className="inline-flex h-8 items-center gap-1.5 rounded-lg border border-brand-border bg-brand-soft px-3 text-xs font-medium text-brand transition-colors hover:bg-brand-soft/80"
              >
                Explore AI Insights
                <ArrowRight className="h-3.5 w-3.5" aria-hidden="true" />
              </Link>
            }
          />
        </div>

        <div className="flex items-start gap-2 rounded-lg border border-border bg-canvas px-3 py-2.5 text-[11px] text-ink-secondary">
          <Info className="mt-0.5 h-3.5 w-3.5 shrink-0 text-ink-muted" aria-hidden="true" />
          <p className="leading-relaxed">
            AI recommends and highlights risks with supporting evidence. Low-confidence findings
            are flagged, and humans remain responsible for decisions.
          </p>
        </div>
      </CardContent>
    </Card>
  )
}
