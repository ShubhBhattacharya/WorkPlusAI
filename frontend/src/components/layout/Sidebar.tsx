import { NavLink } from 'react-router-dom'
import { Building2, Layers, X } from 'lucide-react'
import { NAVIGATION_GROUPS, WORKSPACE_METADATA } from '../../services/navigation'

interface SidebarProps {
  onNavigate?: () => void
  showCloseButton?: boolean
  onClose?: () => void
}

export function Sidebar({ onNavigate, showCloseButton = false, onClose }: SidebarProps) {
  return (
    <div className="flex h-full flex-col bg-surface">
      {/* Brand header */}
      <div className="flex h-14 shrink-0 items-center justify-between border-b border-border px-4">
        <NavLink
          to="/"
          onClick={onNavigate}
          className="flex items-center gap-2.5 rounded-md focus-visible:outline-2 focus-visible:outline-brand"
        >
          <div
            className="flex h-8 w-8 shrink-0 items-center justify-center rounded-lg bg-brand text-white"
            aria-hidden="true"
          >
            <Layers className="h-4.5 w-4.5" strokeWidth={2} />
          </div>
          <div className="min-w-0 leading-tight">
            <p className="truncate text-sm font-semibold tracking-tight text-ink-primary">
              {WORKSPACE_METADATA.name}
            </p>
            <p className="truncate text-[11px] text-ink-muted">Work Orchestration</p>
          </div>
        </NavLink>

        {showCloseButton && onClose ? (
          <button
            type="button"
            onClick={onClose}
            aria-label="Close navigation menu"
            className="flex h-8 w-8 items-center justify-center rounded-md text-ink-secondary transition-colors hover:bg-surface-subtle hover:text-ink-primary cursor-pointer"
          >
            <X className="h-4 w-4" />
          </button>
        ) : null}
      </div>

      {/* Workspace identity selector placeholder */}
      <div className="border-b border-border px-3 py-3">
        <div className="flex items-center gap-2.5 rounded-lg border border-border bg-canvas px-2.5 py-2">
          <div
            className="flex h-7 w-7 shrink-0 items-center justify-center rounded-md border border-border bg-surface text-ink-muted"
            aria-hidden="true"
          >
            <Building2 className="h-3.5 w-3.5" />
          </div>
          <div className="min-w-0 flex-1 leading-tight">
            <p className="truncate text-xs font-medium text-ink-primary">Organization Workspace</p>
            <p className="truncate text-[11px] text-ink-muted">Not connected</p>
          </div>
        </div>
      </div>

      {/* Primary Navigation */}
      <nav aria-label="Main navigation" className="flex-1 overflow-y-auto px-3 py-4">
        <div className="space-y-5">
          {NAVIGATION_GROUPS.map((group) => (
            <div key={group.heading}>
              <p className="mb-1.5 px-2.5 text-[11px] font-semibold uppercase tracking-wider text-ink-muted">
                {group.heading}
              </p>
              <ul className="space-y-0.5">
                {group.items.map((item) => {
                  const Icon = item.icon
                  return (
                    <li key={item.path}>
                      <NavLink
                        to={item.path}
                        end={item.path === '/'}
                        onClick={onNavigate}
                        className={({ isActive }) =>
                          `group flex items-center gap-2.5 rounded-lg px-2.5 py-2 text-sm font-medium transition-colors duration-150 ${
                            isActive
                              ? 'bg-brand-soft text-brand'
                              : 'text-ink-secondary hover:bg-surface-subtle hover:text-ink-primary'
                          }`
                        }
                      >
                        {({ isActive }) => (
                          <>
                            <Icon
                              className={`h-4 w-4 shrink-0 transition-colors ${
                                isActive
                                  ? 'text-brand'
                                  : 'text-ink-muted group-hover:text-ink-primary'
                              }`}
                              strokeWidth={isActive ? 2 : 1.75}
                              aria-hidden="true"
                            />
                            <span className="truncate">{item.label}</span>
                          </>
                        )}
                      </NavLink>
                    </li>
                  )
                })}
              </ul>
            </div>
          ))}
        </div>
      </nav>

      {/* Footer status indicator */}
      <div className="shrink-0 border-t border-border px-4 py-3">
        <div className="flex items-center justify-between gap-2">
          <div className="flex items-center gap-2 min-w-0">
            <span
              className="h-2 w-2 shrink-0 rounded-full bg-amber-500"
              aria-hidden="true"
            />
            <span className="truncate text-xs font-medium text-ink-secondary">
              {WORKSPACE_METADATA.environmentLabel}
            </span>
          </div>
          <span className="shrink-0 text-[11px] text-ink-muted">Offline</span>
        </div>
        <p className="mt-1 text-[11px] leading-snug text-ink-muted">
          Backend &amp; auth pending integration
        </p>
      </div>
    </div>
  )
}
