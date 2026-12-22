import { ClipboardList, FileText, FolderKanban, ShieldCheck } from 'lucide-react'
import type { LucideIcon } from 'lucide-react'
import { MetricCard } from '../../../components/ui/MetricCard'
import { OVERVIEW_METRIC_SLOTS } from '../../../services/productMetadata'
import type { WorkMetricDefinition } from '../../../types/domain'

const METRIC_ICONS: Record<WorkMetricDefinition['iconName'], LucideIcon> = {
  clipboard: ClipboardList,
  'file-text': FileText,
  folder: FolderKanban,
  'shield-check': ShieldCheck,
}

export function OverviewMetricsGrid() {
  return (
    <section aria-label="Key operational metrics">
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
        {OVERVIEW_METRIC_SLOTS.map((metric) => (
          <MetricCard
            key={metric.id}
            label={metric.label}
            value={metric.value}
            caption={metric.caption}
            icon={METRIC_ICONS[metric.iconName]}
          />
        ))}
      </div>
    </section>
  )
}
