import type { LucideIcon } from 'lucide-react'

export interface NavItem {
  readonly label: string
  readonly path: string
  readonly icon: LucideIcon
  readonly description: string
  readonly badge?: string
}

export interface NavGroup {
  readonly heading: string
  readonly items: readonly NavItem[]
}

export interface WorkspaceMetadata {
  readonly name: string
  readonly environmentLabel: string
  readonly isConnected: boolean
  readonly authStatus: 'unauthenticated-preview'
}
