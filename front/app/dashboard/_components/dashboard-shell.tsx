'use client'

import Link from 'next/link'
import { usePathname, useRouter } from 'next/navigation'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { Card } from '@/components/ui/card'
import {
  Sidebar,
  SidebarContent,
  SidebarFooter,
  SidebarGroup,
  SidebarGroupContent,
  SidebarGroupLabel,
  SidebarHeader,
  SidebarInset,
  SidebarMenu,
  SidebarMenuButton,
  SidebarMenuItem,
  SidebarProvider,
  SidebarRail,
  SidebarSeparator,
  SidebarTrigger,
} from '@/components/ui/sidebar'
import {
  AlertCircle,
  BarChart3,
  ClipboardList,
  Clock,
  LifeBuoy,
  LogOut,
  MapPin,
  Sparkles,
  Star,
  User,
} from 'lucide-react'
import { clearAuth } from '@/lib/auth'
import { useDashboard } from './dashboard-provider'

const navItems = [
  { href: '/dashboard', label: 'Resumen', icon: Sparkles },
  { href: '/dashboard/graficas', label: 'Graficas', icon: BarChart3 },
  { href: '/dashboard/compras', label: 'Compras', icon: ClipboardList },
  { href: '/dashboard/reviews', label: 'Reviews', icon: Star },
  { href: '/dashboard/soporte', label: 'Soporte tecnico', icon: LifeBuoy },
]

const headerMap: Record<string, { title: string; subtitle: string }> = {
  '/dashboard': {
    title: 'Resumen general',
    subtitle: 'Indicadores clave y estado actual de las rutas',
  },
  '/dashboard/graficas': {
    title: 'Graficas',
    subtitle: 'Analisis por municipio, hora y demanda',
  },
  '/dashboard/compras': {
    title: 'Compras',
    subtitle: 'Detalle de compras por ruta y municipio',
  },
  '/dashboard/reviews': {
    title: 'Reviews',
    subtitle: 'Opiniones registradas por paseo',
  },
  '/dashboard/soporte': {
    title: 'Soporte tecnico',
    subtitle: 'Canales y prioridades de atencion',
  },
}

export default function DashboardShell({ children }: { children: React.ReactNode }) {
  const router = useRouter()
  const pathname = usePathname()
  const { user, loading, userError, ordersError, lastUpdated, summary } = useDashboard()

  const header = headerMap[pathname] || {
    title: 'Dashboard',
    subtitle: 'Panel de control',
  }

  const handleLogout = () => {
    clearAuth()
    router.replace('/login')
  }

  if (loading) {
    return (
      <div className="min-h-screen bg-background flex items-center justify-center">
        <div className="flex items-center gap-2 text-muted-foreground">
          <span className="h-2 w-2 rounded-full bg-muted-foreground/50 animate-pulse" />
          <span className="text-sm">Cargando dashboard...</span>
        </div>
      </div>
    )
  }

  return (
    <SidebarProvider>
      <div className="flex min-h-screen w-full bg-background">
        <Sidebar collapsible="icon" variant="inset">
          <SidebarHeader>
            <div className="flex items-center gap-3">
              <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-emerald-500 text-white font-semibold">
                P
              </div>
              <div>
                <p className="text-sm font-semibold">Paceito</p>
                <p className="text-xs text-sidebar-foreground/70">Panel de control</p>
              </div>
            </div>
          </SidebarHeader>
          <SidebarSeparator />
          <SidebarContent>
            <SidebarGroup>
              <SidebarGroupLabel>General</SidebarGroupLabel>
              <SidebarGroupContent>
                <SidebarMenu>
                  {navItems.slice(0, 3).map((item) => {
                    const Icon = item.icon
                    const isActive = pathname === item.href
                    return (
                      <SidebarMenuItem key={item.href}>
                        <SidebarMenuButton asChild isActive={isActive} tooltip={item.label}>
                          <Link href={item.href} className="flex items-center gap-2">
                            <Icon size={16} />
                            {item.label}
                          </Link>
                        </SidebarMenuButton>
                      </SidebarMenuItem>
                    )
                  })}
                </SidebarMenu>
              </SidebarGroupContent>
            </SidebarGroup>
            <SidebarGroup>
              <SidebarGroupLabel>Comunidad</SidebarGroupLabel>
              <SidebarGroupContent>
                <SidebarMenu>
                  {navItems.slice(3).map((item) => {
                    const Icon = item.icon
                    const isActive = pathname === item.href
                    return (
                      <SidebarMenuItem key={item.href}>
                        <SidebarMenuButton asChild isActive={isActive} tooltip={item.label}>
                          <Link href={item.href} className="flex items-center gap-2">
                            <Icon size={16} />
                            {item.label}
                          </Link>
                        </SidebarMenuButton>
                      </SidebarMenuItem>
                    )
                  })}
                </SidebarMenu>
              </SidebarGroupContent>
            </SidebarGroup>
          </SidebarContent>
          <SidebarSeparator />
          <SidebarFooter>
            <div className="flex items-center justify-between gap-2 rounded-lg bg-sidebar-accent px-3 py-2">
              <div className="flex items-center gap-2">
                <div className="flex h-8 w-8 items-center justify-center rounded-full bg-emerald-500/10 text-emerald-600">
                  <User size={16} />
                </div>
                <div>
                  <p className="text-xs font-semibold text-sidebar-foreground">
                    {user?.first_name || user?.firstName || '-'}
                  </p>
                  <p className="text-[10px] text-sidebar-foreground/60">{user?.email || '-'}</p>
                </div>
              </div>
              <Button variant="ghost" size="icon" onClick={handleLogout}>
                <LogOut size={16} />
              </Button>
            </div>
          </SidebarFooter>
        </Sidebar>
        <SidebarRail />
        <SidebarInset>
          <header className="border-b border-border bg-background/80 backdrop-blur">
            <div className="flex flex-col gap-4 p-4 md:flex-row md:items-center md:justify-between">
              <div className="flex items-center gap-3">
                <SidebarTrigger className="md:hidden" />
                <div>
                  <p className="text-sm text-muted-foreground">Bienvenido</p>
                  <h1 className="text-2xl font-semibold">{header.title}</h1>
                  <p className="text-sm text-muted-foreground">{header.subtitle}</p>
                </div>
              </div>
              <div className="flex flex-wrap items-center gap-3 text-xs text-muted-foreground">
                <div className="flex items-center gap-1">
                  <Clock size={14} />
                  Actualizado: {lastUpdated ? lastUpdated.toLocaleString() : '-'}
                </div>
                <Badge variant="secondary" className="flex items-center gap-1">
                  <MapPin size={12} />
                  {summary.topCity}
                </Badge>
              </div>
            </div>
          </header>

          <div className="space-y-8 p-6">
            {(userError || ordersError) && (
              <Card className="border-red-200 bg-red-50 p-4 text-red-700">
                <div className="flex items-start gap-2">
                  <AlertCircle size={16} className="mt-0.5" />
                  <div className="text-sm space-y-1">
                    {userError && <p>{userError}</p>}
                    {ordersError && <p>{ordersError}</p>}
                  </div>
                </div>
              </Card>
            )}

            {children}
          </div>
        </SidebarInset>
      </div>
    </SidebarProvider>
  )
}
