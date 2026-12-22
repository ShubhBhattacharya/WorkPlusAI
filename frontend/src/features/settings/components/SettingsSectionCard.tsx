import type { ReactNode } from 'react'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '../../../components/ui/Card'

interface SettingsSectionCardProps {
  title: string
  description: string
  badge?: ReactNode
  children: ReactNode
}

export function SettingsSectionCard({
  title,
  description,
  badge,
  children,
}: SettingsSectionCardProps) {
  return (
    <Card>
      <CardHeader>
        <div>
          <CardTitle>{title}</CardTitle>
          <CardDescription>{description}</CardDescription>
        </div>
        {badge}
      </CardHeader>
      <CardContent>{children}</CardContent>
    </Card>
  )
}
