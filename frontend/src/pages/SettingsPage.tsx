import { useState } from 'react'
import { Bell, Building2, Lock, Sparkles, User } from 'lucide-react'
import type { LucideIcon } from 'lucide-react'
import { Badge } from '../components/ui/Badge'
import { EmptyState } from '../components/ui/EmptyState'
import { PageHeader } from '../components/ui/PageHeader'
import { useDocumentTitle } from '../hooks/useDocumentTitle'
import { SettingsSectionCard } from '../features/settings/components/SettingsSectionCard'

type SettingsTab = 'organization' | 'profile' | 'notifications' | 'ai-policy' | 'security'

const SETTINGS_TABS: readonly { id: SettingsTab; label: string; icon: LucideIcon }[] = [
  { id: 'organization', label: 'Organization', icon: Building2 },
  { id: 'profile', label: 'Profile', icon: User },
  { id: 'notifications', label: 'Notifications', icon: Bell },
  { id: 'ai-policy', label: 'AI Policy', icon: Sparkles },
  { id: 'security', label: 'Security & Audit', icon: Lock },
]

export function SettingsPage() {
  useDocumentTitle('Settings')
  const [activeTab, setActiveTab] = useState<SettingsTab>('organization')

  return (
    <div className="space-y-6">
      <PageHeader
        title="Settings"
        description="Workspace, profile, notification, AI governance, and security configuration."
        badgeLabel="Read-Only Preview"
      />

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-4">
        {/* Settings sub-navigation */}
        <nav aria-label="Settings sections" className="lg:col-span-1">
          <ul className="flex flex-row gap-1 overflow-x-auto rounded-xl border border-border bg-surface p-2 lg:flex-col">
            {SETTINGS_TABS.map((tab) => {
              const Icon = tab.icon
              const isSelected = activeTab === tab.id
              return (
                <li key={tab.id} className="shrink-0">
                  <button
                    type="button"
                    onClick={() => setActiveTab(tab.id)}
                    aria-current={isSelected ? 'true' : undefined}
                    className={`flex w-full items-center gap-2.5 rounded-lg px-3 py-2 text-left text-xs font-medium whitespace-nowrap transition-colors cursor-pointer ${
                      isSelected
                        ? 'bg-brand-soft text-brand'
                        : 'text-ink-secondary hover:bg-surface-subtle hover:text-ink-primary'
                    }`}
                  >
                    <Icon className="h-4 w-4 shrink-0" aria-hidden="true" />
                    {tab.label}
                  </button>
                </li>
              )
            })}
          </ul>
        </nav>

        {/* Active settings content */}
        <div className="lg:col-span-3">
          {activeTab === 'organization' ? (
            <SettingsSectionCard
              title="Organization Workspace"
              description="Identity, tenant isolation, and administrative defaults for your company."
              badge={<Badge variant="neutral">Not connected</Badge>}
            >
              <div className="rounded-lg border border-dashed border-border bg-canvas/60">
                <EmptyState
                  icon={Building2}
                  title="No organization workspace connected"
                  description="Organization registration, unique workspace identifiers, and Owner/Admin settings will be editable once backend authentication and organization management APIs are available."
                />
              </div>
            </SettingsSectionCard>
          ) : null}

          {activeTab === 'profile' ? (
            <SettingsSectionCard
              title="User Profile"
              description="Personal account information, membership role, and password management."
              badge={<Badge variant="preview">Unauthenticated</Badge>}
            >
              <div className="rounded-lg border border-dashed border-border bg-canvas/60">
                <EmptyState
                  icon={User}
                  title="Guest preview session"
                  description="Profile editing, assigned role display, and password recovery will become available after login and session management are implemented."
                />
              </div>
            </SettingsSectionCard>
          ) : null}

          {activeTab === 'notifications' ? (
            <SettingsSectionCard
              title="Notification Preferences"
              description="Planned reminders for daily reports, task updates, and pending approvals."
              badge={<Badge variant="neutral">Planned P1</Badge>}
            >
              <div className="rounded-lg border border-dashed border-border bg-canvas/60">
                <EmptyState
                  icon={Bell}
                  title="Notifications not configured"
                  description="In-app notification rules, daily report submission reminders, and approval alerts will be configured here in a subsequent phase."
                />
              </div>
            </SettingsSectionCard>
          ) : null}

          {activeTab === 'ai-policy' ? (
            <SettingsSectionCard
              title="AI Policy & Analysis Schedule"
              description="Organization-level rules for automatic daily analysis, AI Gateway providers, and approval requirements."
              badge={<Badge variant="brand">Human Approval Required</Badge>}
            >
              <div className="space-y-4">
                <div className="grid grid-cols-1 gap-3 text-xs sm:grid-cols-2">
                  <div className="rounded-lg border border-border bg-canvas p-3.5">
                    <p className="font-semibold text-ink-primary">Automatic Daily Analysis</p>
                    <p className="mt-1 text-ink-muted">Schedule configuration pending backend</p>
                  </div>
                  <div className="rounded-lg border border-border bg-canvas p-3.5">
                    <p className="font-semibold text-ink-primary">AI Gateway Provider</p>
                    <p className="mt-1 text-ink-muted">No provider or API keys configured</p>
                  </div>
                </div>
                <div className="rounded-lg border border-dashed border-border bg-canvas/60">
                  <EmptyState
                    compact
                    icon={Sparkles}
                    title="Policy controls locked in preview"
                    description="Only authorized Owners can adjust organization AI policies once backend RBAC and audit logging are active."
                  />
                </div>
              </div>
            </SettingsSectionCard>
          ) : null}

          {activeTab === 'security' ? (
            <SettingsSectionCard
              title="Security & Audit Logs"
              description="Tenant isolation status, access control verification, and immutable audit history."
              badge={<Badge variant="neutral">Backend Enforced</Badge>}
            >
              <div className="rounded-lg border border-dashed border-border bg-canvas/60">
                <EmptyState
                  icon={Lock}
                  title="Audit logs unavailable offline"
                  description="Sensitive operations, role changes, and approval records will be captured and surfaced here once the FastAPI backend and PostgreSQL database are connected."
                />
              </div>
            </SettingsSectionCard>
          ) : null}
        </div>
      </div>
    </div>
  )
}
