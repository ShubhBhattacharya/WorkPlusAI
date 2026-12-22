import {
  LayoutDashboard,
  CheckSquare,
  FileText,
  FolderKanban,
  Users,
  Sparkles,
  ShieldCheck,
  Settings,
} from 'lucide-react'
import type { NavGroup, WorkspaceMetadata } from '../types/navigation'

export const WORKSPACE_METADATA: WorkspaceMetadata = {
  name: 'WorkPlus AI',
  environmentLabel: 'Frontend Preview',
  isConnected: false,
  authStatus: 'unauthenticated-preview',
}

export const NAVIGATION_GROUPS: readonly NavGroup[] = [
  {
    heading: 'Workspace',
    items: [
      {
        label: 'Overview',
        path: '/',
        icon: LayoutDashboard,
        description: 'Organization workspace overview',
      },
      {
        label: 'My Work',
        path: '/my-work',
        icon: CheckSquare,
        description: 'Assigned tasks and priorities',
      },
      {
        label: 'Daily Reports',
        path: '/daily-reports',
        icon: FileText,
        description: 'Structured and AI-assisted daily reporting',
      },
      {
        label: 'Projects',
        path: '/projects',
        icon: FolderKanban,
        description: 'Projects, milestones, and progress tracking',
      },
    ],
  },
  {
    heading: 'Orchestration',
    items: [
      {
        label: 'Team',
        path: '/team',
        icon: Users,
        description: 'Teams, departments, and role-based access',
      },
      {
        label: 'AI Insights',
        path: '/ai-insights',
        icon: Sparkles,
        description: 'Individual, team, and project work analysis',
      },
      {
        label: 'Approvals',
        path: '/approvals',
        icon: ShieldCheck,
        description: 'Human review queue for AI task recommendations',
      },
    ],
  },
  {
    heading: 'Administration',
    items: [
      {
        label: 'Settings',
        path: '/settings',
        icon: Settings,
        description: 'Workspace, profile, and AI policy configuration',
      },
    ],
  },
]

export const ROUTE_TITLES: Record<string, string> = {
  '/': 'Overview',
  '/my-work': 'My Work',
  '/daily-reports': 'Daily Reports',
  '/projects': 'Projects',
  '/team': 'Team',
  '/ai-insights': 'AI Insights',
  '/approvals': 'Approvals',
  '/settings': 'Settings',
}
