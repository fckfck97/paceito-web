'use client'

import React from 'react'
import { useDashboardData } from '../_lib/dashboard-data'

type DashboardContextValue = ReturnType<typeof useDashboardData>

const DashboardContext = React.createContext<DashboardContextValue | null>(null)

export function DashboardProvider({ children }: { children: React.ReactNode }) {
  const data = useDashboardData()
  return <DashboardContext.Provider value={data}>{children}</DashboardContext.Provider>
}

export function useDashboard() {
  const context = React.useContext(DashboardContext)
  if (!context) {
    throw new Error('useDashboard must be used within DashboardProvider')
  }
  return context
}
