'use client'

import { DashboardProvider } from './_components/dashboard-provider'
import DashboardShell from './_components/dashboard-shell'

export default function DashboardLayout({ children }: { children: React.ReactNode }) {
  return (
    <DashboardProvider>
      <DashboardShell>{children}</DashboardShell>
    </DashboardProvider>
  )
}
