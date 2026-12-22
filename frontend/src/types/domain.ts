export type UserRoleId = 'owner' | 'admin' | 'manager' | 'team_leader' | 'employee'

export interface RoleDefinition {
  readonly id: UserRoleId
  readonly name: string
  readonly summary: string
  readonly scope: string
  readonly permissions: readonly string[]
}

export type AnalysisScope = 'individual' | 'team' | 'project'

export interface WorkMetricDefinition {
  readonly id: string
  readonly label: string
  readonly value: string | null
  readonly caption: string
  readonly iconName: 'clipboard' | 'file-text' | 'folder' | 'shield-check'
}

export interface OverviewSectionItem {
  readonly id: string
  readonly title: string
  readonly description: string
}

export interface DataStatus {
  readonly isLive: false
  readonly source: 'disconnected'
  readonly lastSyncedAt: null
}
