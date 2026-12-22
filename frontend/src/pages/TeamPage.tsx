import { Shield, UserPlus, Users } from 'lucide-react'
import { Badge } from '../components/ui/Badge'
import { Button } from '../components/ui/Button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '../components/ui/Card'
import { EmptyState } from '../components/ui/EmptyState'
import { PageHeader } from '../components/ui/PageHeader'
import { useDocumentTitle } from '../hooks/useDocumentTitle'
import { ROLE_DEFINITIONS } from '../services/productMetadata'

export function TeamPage() {
  useDocumentTitle('Team')

  return (
    <div className="space-y-6">
      <PageHeader
        title="Team"
        description="Manage organization members, departments, teams, and role-based access scopes."
        badgeLabel="RBAC Reference"
        actions={
          <Button variant="primary" disabled title="Invitations require backend integration">
            <UserPlus className="h-4 w-4" aria-hidden="true" />
            Invite Member
          </Button>
        }
      />

      <Card>
        <CardHeader>
          <div>
            <CardTitle>Organization Directory</CardTitle>
            <CardDescription>
              Active members, departments, and team assignments in this workspace.
            </CardDescription>
          </div>
          <Badge variant="neutral">Directory offline</Badge>
        </CardHeader>
        <CardContent>
          <div className="rounded-lg border border-dashed border-border bg-canvas/60">
            <EmptyState
              icon={Users}
              title="No team members loaded"
              description="Organization memberships and user invitations require authentication and tenant-isolated backend APIs. No placeholder employees are shown here."
            />
          </div>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <div>
            <div className="flex items-center gap-2">
              <CardTitle>Planned Role Hierarchy</CardTitle>
              <Badge variant="info">
                <Shield className="h-3 w-3" aria-hidden="true" />
                From USER_ROLES.md
              </Badge>
            </div>
            <CardDescription>
              Permissions are enforced by the backend; the frontend never acts as a security
              boundary.
            </CardDescription>
          </div>
        </CardHeader>
        <CardContent className="p-0">
          <div className="overflow-x-auto">
            <table className="w-full min-w-[680px] border-collapse text-left text-xs">
              <thead>
                <tr className="border-b border-border bg-canvas text-[11px] font-semibold uppercase tracking-wider text-ink-muted">
                  <th scope="col" className="px-5 py-3">
                    Role
                  </th>
                  <th scope="col" className="px-5 py-3">
                    Access Scope
                  </th>
                  <th scope="col" className="px-5 py-3">
                    Description
                  </th>
                  <th scope="col" className="px-5 py-3">
                    Key Permissions
                  </th>
                </tr>
              </thead>
              <tbody className="divide-y divide-border">
                {ROLE_DEFINITIONS.map((role) => (
                  <tr key={role.id} className="transition-colors hover:bg-canvas/70">
                    <td className="px-5 py-3.5 align-top font-semibold whitespace-nowrap text-ink-primary">
                      {role.name}
                    </td>
                    <td className="px-5 py-3.5 align-top whitespace-nowrap">
                      <Badge variant="neutral">{role.scope}</Badge>
                    </td>
                    <td className="px-5 py-3.5 align-top text-ink-secondary">{role.summary}</td>
                    <td className="px-5 py-3.5 align-top text-ink-secondary">
                      <ul className="space-y-1">
                        {role.permissions.map((permission) => (
                          <li key={permission} className="flex items-start gap-1.5">
                            <span
                              className="mt-1.5 h-1 w-1 shrink-0 rounded-full bg-brand"
                              aria-hidden="true"
                            />
                            <span>{permission}</span>
                          </li>
                        ))}
                      </ul>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </CardContent>
      </Card>
    </div>
  )
}
