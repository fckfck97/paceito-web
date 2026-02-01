'use client'

import { Badge } from '@/components/ui/badge'
import { Card } from '@/components/ui/card'
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Line,
  LineChart,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'
import { BarChart3, Building2, Clock, Route } from 'lucide-react'
import { useDashboard } from '../_components/dashboard-provider'

const CHART_COLORS = ['#0bb35e', '#0f6a43', '#94a3b8', '#f59e0b', '#ef4444', '#3b82f6']

export default function DashboardGraficasPage() {
  const {
    orders,
    ordersByCity,
    ordersByStatus,
    ordersByDay,
    ordersByHour,
    ordersByRoute,
    topHours,
  } = useDashboard()

  return (
    <section className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-lg font-semibold">Graficas por municipio y tiempo</h2>
          <p className="text-sm text-muted-foreground">Resumen de comportamiento de compras</p>
        </div>
        <Badge variant="outline" className="flex items-center gap-1">
          <Route size={12} />
          {orders.length} pedidos
        </Badge>
      </div>

      <div className="grid gap-6 lg:grid-cols-3">
        <Card className="p-4 lg:col-span-2">
          <div className="flex items-center justify-between mb-4">
            <div>
              <p className="text-sm font-semibold">Compras por municipio</p>
              <p className="text-xs text-muted-foreground">Donde se concentra la demanda</p>
            </div>
            <Building2 size={18} className="text-muted-foreground" />
          </div>
          <div className="h-64">
            {ordersByCity.length ? (
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={ordersByCity} margin={{ left: -16 }}>
                  <CartesianGrid strokeDasharray="3 3" vertical={false} />
                  <XAxis dataKey="name" tickLine={false} axisLine={false} />
                  <YAxis tickLine={false} axisLine={false} allowDecimals={false} />
                  <Tooltip cursor={{ fill: 'rgba(15, 23, 42, 0.04)' }} />
                  <Bar dataKey="value" fill="#0bb35e" radius={[6, 6, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            ) : (
              <div className="h-full flex items-center justify-center text-sm text-muted-foreground">
                Sin datos para municipios
              </div>
            )}
          </div>
        </Card>

        <Card className="p-4">
          <div className="flex items-center justify-between mb-4">
            <div>
              <p className="text-sm font-semibold">Estado de compras</p>
              <p className="text-xs text-muted-foreground">Pendiente vs completado</p>
            </div>
            <BarChart3 size={18} className="text-muted-foreground" />
          </div>
          <div className="h-64">
            {ordersByStatus.length ? (
              <ResponsiveContainer width="100%" height="100%">
                <PieChart>
                  <Pie data={ordersByStatus} dataKey="value" nameKey="name" innerRadius={40} outerRadius={80}>
                    {ordersByStatus.map((entry, index) => (
                      <Cell key={entry.name} fill={CHART_COLORS[index % CHART_COLORS.length]} />
                    ))}
                  </Pie>
                  <Tooltip />
                </PieChart>
              </ResponsiveContainer>
            ) : (
              <div className="h-full flex items-center justify-center text-sm text-muted-foreground">
                Sin datos de estado
              </div>
            )}
          </div>
        </Card>

        <Card className="p-4 lg:col-span-2">
          <div className="flex items-center justify-between mb-4">
            <div>
              <p className="text-sm font-semibold">Compras por dia</p>
              <p className="text-xs text-muted-foreground">Ultimos 7 dias</p>
            </div>
            <Clock size={18} className="text-muted-foreground" />
          </div>
          <div className="h-52">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={ordersByDay} margin={{ left: -16 }}>
                <CartesianGrid strokeDasharray="3 3" vertical={false} />
                <XAxis dataKey="label" tickLine={false} axisLine={false} />
                <YAxis tickLine={false} axisLine={false} allowDecimals={false} />
                <Tooltip />
                <Line type="monotone" dataKey="value" stroke="#0bb35e" strokeWidth={2} dot={false} />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </Card>

        <Card className="p-4">
          <div className="flex items-center justify-between mb-4">
            <div>
              <p className="text-sm font-semibold">Horas mas tomadas</p>
              <p className="text-xs text-muted-foreground">Top 5 horarios</p>
            </div>
            <Clock size={18} className="text-muted-foreground" />
          </div>
          <div className="space-y-3">
            {topHours.length ? (
              topHours.map((hour, index) => (
                <div key={hour.label} className="flex items-center justify-between text-sm">
                  <span className="flex items-center gap-2">
                    <span className="h-2 w-2 rounded-full" style={{ background: CHART_COLORS[index % CHART_COLORS.length] }} />
                    {hour.label}
                  </span>
                  <span className="font-semibold">{hour.value}</span>
                </div>
              ))
            ) : (
              <p className="text-sm text-muted-foreground">Sin datos de horarios</p>
            )}
          </div>
        </Card>

        <Card className="p-4 lg:col-span-3">
          <div className="flex items-center justify-between mb-4">
            <div>
              <p className="text-sm font-semibold">Rutas mas tomadas</p>
              <p className="text-xs text-muted-foreground">Top paseos por demanda</p>
            </div>
            <Route size={18} className="text-muted-foreground" />
          </div>
          <div className="h-52">
            {ordersByRoute.length ? (
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={ordersByRoute} layout="vertical" margin={{ left: 16 }}>
                  <CartesianGrid strokeDasharray="3 3" horizontal={false} />
                  <XAxis type="number" allowDecimals={false} />
                  <YAxis dataKey="name" type="category" width={140} tickLine={false} axisLine={false} />
                  <Tooltip />
                  <Bar dataKey="value" fill="#0bb35e" radius={[0, 6, 6, 0]} />
                </BarChart>
              </ResponsiveContainer>
            ) : (
              <div className="h-full flex items-center justify-center text-sm text-muted-foreground">
                Sin datos de rutas
              </div>
            )}
          </div>
        </Card>

        <Card className="p-4 lg:col-span-3">
          <div className="flex items-center justify-between mb-4">
            <div>
              <p className="text-sm font-semibold">Distribucion por hora</p>
              <p className="text-xs text-muted-foreground">Todas las compras con hora</p>
            </div>
            <Clock size={18} className="text-muted-foreground" />
          </div>
          <div className="h-48">
            {ordersByHour.length ? (
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={ordersByHour} margin={{ left: -16 }}>
                  <CartesianGrid strokeDasharray="3 3" vertical={false} />
                  <XAxis dataKey="label" tickLine={false} axisLine={false} />
                  <YAxis tickLine={false} axisLine={false} allowDecimals={false} />
                  <Tooltip />
                  <Bar dataKey="value" fill="#0bb35e" radius={[6, 6, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            ) : (
              <div className="h-full flex items-center justify-center text-sm text-muted-foreground">
                Sin datos para horarios
              </div>
            )}
          </div>
        </Card>
      </div>
    </section>
  )
}
