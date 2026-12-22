import type { DataStatus, RoleDefinition, WorkMetricDefinition } from '../types/domain'

/**
 * Preview-phase constants derived directly from product documentation
 * (PRODUCT_REQUIREMENTS.md and USER_ROLES.md).
 *
 * No fabricated company records, employee names, task counts, or mock API
 * responses are stored here.
 */

export const BACKEND_DATA_STATUS: DataStatus = {
  isLive: false,
  source: 'disconnected',
  lastSyncedAt: null,
}

export const OVERVIEW_METRIC_SLOTS: readonly WorkMetricDefinition[] = [
  {
    id: 'active-tasks',
    label: 'Assigned Tasks',
    value: null,
    caption: 'Awaiting task records',
    iconName: 'clipboard',
  },
  {
    id: 'daily-reports',
    label: 'Daily Reports',
    value: null,
    caption: 'No submissions yet',
    iconName: 'file-text',
  },
  {
    id: 'active-projects',
    label: 'Active Projects',
    value: null,
    caption: 'Projects not loaded yet',
    iconName: 'folder',
  },
  {
    id: 'pending-approvals',
    label: 'Pending Approvals',
    value: null,
    caption: 'Approval queue offline',
    iconName: 'shield-check',
  },
]

export const ROLE_DEFINITIONS: readonly RoleDefinition[] = [
  {
    id: 'owner',
    name: 'Owner',
    summary: 'Primary owner of the organization workspace and governance settings.',
    scope: 'Organization-wide',
    permissions: [
      'Organization settings & AI policies',
      'Assign and revoke administrative roles',
      'Organization-wide reports & analytics',
      'Security & audit log review',
    ],
  },
  {
    id: 'admin',
    name: 'Admin',
    summary: 'Manages daily organizational configuration, teams, and user invitations.',
    scope: 'Authorized organization scope',
    permissions: [
      'Invite and manage users & memberships',
      'Create departments and teams',
      'Configure projects',
      'Review authorized audit records',
    ],
  },
  {
    id: 'manager',
    name: 'Manager',
    summary: 'Oversees projects, work planning, daily reports, and recommendation approvals.',
    scope: 'Authorized teams & projects',
    permissions: [
      'Review team daily reports',
      'Request manual AI work analysis',
      'Approve or reject AI task recommendations',
      'Individual and bulk approvals',
    ],
  },
  {
    id: 'team_leader',
    name: 'Team Leader',
    summary: 'Coordinates day-to-day execution and escalates blockers within an assigned team.',
    scope: 'Assigned team',
    permissions: [
      'Monitor team task progress',
      'Identify and escalate blockers',
      'Review authorized team insights',
      'Submit operational updates',
    ],
  },
  {
    id: 'employee',
    name: 'Employee',
    summary: 'Executes assigned work, tracks task status, and submits daily progress reports.',
    scope: 'Own tasks & reports',
    permissions: [
      'Submit structured or AI chat daily reports',
      'View and update assigned tasks',
      'Report blockers and risks',
      'View own report history',
    ],
  },
]
