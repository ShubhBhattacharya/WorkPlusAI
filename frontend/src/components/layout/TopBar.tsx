import { useEffect, useRef, useState } from 'react'
import { useLocation } from 'react-router-dom'
import { Bell, ChevronDown, Menu, ShieldAlert, User } from 'lucide-react'
import { ROUTE_TITLES, WORKSPACE_METADATA } from '../../services/navigation'
import { Badge } from '../ui/Badge'

interface TopBarProps {
  onOpenMobileMenu: () => void
  isMobileMenuOpen: boolean
}

type OpenPopover = 'notifications' | 'profile' | null

export function TopBar({ onOpenMobileMenu, isMobileMenuOpen }: TopBarProps) {
  const { pathname } = useLocation()
  const [openPopover, setOpenPopover] = useState<OpenPopover>(null)
  const actionsRef = useRef<HTMLDivElement>(null)

  const pageLabel = ROUTE_TITLES[pathname] ?? 'Workspace'

  useEffect(() => {
    if (!openPopover) return

    const handleClickOutside = (event: MouseEvent) => {
      if (actionsRef.current && !actionsRef.current.contains(event.target as Node)) {
        setOpenPopover(null)
      }
    }

    const handleKeyDown = (event: KeyboardEvent) => {
      if (event.key === 'Escape') {
        setOpenPopover(null)
      }
    }

    document.addEventListener('mousedown', handleClickOutside)
    window.addEventListener('keydown', handleKeyDown)
    return () => {
      document.removeEventListener('mousedown', handleClickOutside)
      window.removeEventListener('keydown', handleKeyDown)
    }
  }, [openPopover])

  const togglePopover = (target: Exclude<OpenPopover, null>) => {
    setOpenPopover((current) => (current === target ? null : target))
  }

  return (
    <header className="sticky top-0 z-30 flex h-14 shrink-0 items-center justify-between gap-4 border-b border-border bg-surface/95 px-4 backdrop-blur-xs sm:px-6 lg:px-8">
      {/* Left: Mobile drawer button + breadcrumb context */}
      <div className="flex min-w-0 items-center gap-3">
        <button
          type="button"
          onClick={onOpenMobileMenu}
          aria-label="Open navigation menu"
          aria-expanded={isMobileMenuOpen}
          aria-controls="mobile-navigation-drawer"
          className="inline-flex h-9 w-9 shrink-0 items-center justify-center rounded-lg border border-border bg-surface text-ink-secondary transition-colors hover:bg-surface-subtle hover:text-ink-primary lg:hidden cursor-pointer"
        >
          <Menu className="h-4.5 w-4.5" />
        </button>

        <div className="flex min-w-0 items-center gap-2 text-sm">
          <span className="hidden text-ink-muted sm:inline">{WORKSPACE_METADATA.name}</span>
          <span className="hidden text-border-strong sm:inline" aria-hidden="true">
            /
          </span>
          <span className="truncate font-semibold text-ink-primary">{pageLabel}</span>
        </div>
      </div>

      {/* Right: Preview status badge, notifications, user profile placeholder */}
      <div ref={actionsRef} className="relative flex shrink-0 items-center gap-2 sm:gap-2.5">
        <Badge variant="preview" className="hidden sm:inline-flex">
          <span className="h-1.5 w-1.5 rounded-full bg-amber-500" aria-hidden="true" />
          Preview Mode
        </Badge>

        {/* Notifications button */}
        <div className="relative">
          <button
            type="button"
            onClick={() => togglePopover('notifications')}
            aria-label="Notifications"
            aria-expanded={openPopover === 'notifications'}
            aria-haspopup="dialog"
            className="inline-flex h-9 w-9 items-center justify-center rounded-lg border border-transparent text-ink-secondary transition-colors hover:border-border hover:bg-surface-subtle hover:text-ink-primary cursor-pointer"
          >
            <Bell className="h-4 w-4" strokeWidth={1.75} />
          </button>

          {openPopover === 'notifications' ? (
            <div
              role="dialog"
              aria-label="Notifications panel"
              className="absolute right-0 mt-2 w-72 rounded-xl border border-border bg-surface p-4 shadow-[var(--shadow-popover)] sm:w-80"
            >
              <div className="flex items-center justify-between border-b border-border pb-2.5">
                <p className="text-xs font-semibold text-ink-primary">Notifications</p>
                <span className="text-[11px] text-ink-muted">Preview</span>
              </div>
              <div className="py-6 text-center">
                <div
                  className="mx-auto mb-2.5 flex h-9 w-9 items-center justify-center rounded-lg border border-border bg-surface-subtle text-ink-muted"
                  aria-hidden="true"
                >
                  <Bell className="h-4 w-4" />
                </div>
                <p className="text-xs font-medium text-ink-primary">No notifications yet</p>
                <p className="mt-1 text-[11px] leading-relaxed text-ink-muted">
                  Report reminders, task updates, and approval alerts will appear once backend
                  integration is active.
                </p>
              </div>
            </div>
          ) : null}
        </div>

        <div className="hidden h-5 w-px bg-border sm:block" aria-hidden="true" />

        {/* User profile placeholder */}
        <div className="relative">
          <button
            type="button"
            onClick={() => togglePopover('profile')}
            aria-label="Account preview"
            aria-expanded={openPopover === 'profile'}
            aria-haspopup="dialog"
            className="inline-flex items-center gap-2 rounded-lg border border-transparent py-1 pl-1 pr-2 text-left transition-colors hover:border-border hover:bg-surface-subtle cursor-pointer"
          >
            <div
              className="flex h-7 w-7 shrink-0 items-center justify-center rounded-full border border-border bg-surface-subtle text-ink-secondary"
              aria-hidden="true"
            >
              <User className="h-3.5 w-3.5" strokeWidth={1.75} />
            </div>
            <div className="hidden leading-tight md:block">
              <p className="text-xs font-medium text-ink-primary">Guest Preview</p>
              <p className="text-[11px] text-ink-muted">Not signed in</p>
            </div>
            <ChevronDown className="hidden h-3.5 w-3.5 text-ink-muted md:block" />
          </button>

          {openPopover === 'profile' ? (
            <div
              role="dialog"
              aria-label="Account preview panel"
              className="absolute right-0 mt-2 w-64 rounded-xl border border-border bg-surface p-3.5 shadow-[var(--shadow-popover)]"
            >
              <div className="flex items-center gap-2.5 border-b border-border pb-3">
                <div
                  className="flex h-9 w-9 shrink-0 items-center justify-center rounded-full border border-border bg-surface-subtle text-ink-secondary"
                  aria-hidden="true"
                >
                  <User className="h-4 w-4" />
                </div>
                <div className="min-w-0">
                  <p className="truncate text-xs font-semibold text-ink-primary">Guest Preview</p>
                  <p className="truncate text-[11px] text-ink-muted">Authentication pending</p>
                </div>
              </div>
              <div className="mt-3 space-y-2 text-[11px] text-ink-secondary">
                <div className="flex items-start gap-2 rounded-lg border border-border bg-canvas p-2.5">
                  <ShieldAlert className="mt-0.5 h-3.5 w-3.5 shrink-0 text-amber-600" />
                  <p className="leading-relaxed">
                    Role-based access (Owner, Admin, Manager, Team Leader, Employee) will be
                    enforced by the backend once authentication is implemented.
                  </p>
                </div>
              </div>
            </div>
          ) : null}
        </div>
      </div>
    </header>
  )
}
