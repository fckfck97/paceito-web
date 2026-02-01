'use client'

import { Badge } from '@/components/ui/badge'
import { Card } from '@/components/ui/card'
import { Building2, MapPin, Route, Sparkles, Star, Timer } from 'lucide-react'
import { useDashboard } from './_components/dashboard-provider'
import { formatCurrency } from './_lib/dashboard-data'

export default function DashboardOverviewPage() {
  const { summary, topHours, recentOrders, reviewItems } = useDashboard()

  const getStatusBadge = (status: string) => {
    switch (status) {
      case 'pending':
        return { text: 'Pendiente', className: 'bg-yellow-100 text-yellow-800 border-yellow-200' }
      case 'in_progress':
        return { text: 'En progreso', className: 'bg-blue-100 text-blue-800 border-blue-200' }
      case 'completed':
        return { text: 'Completado', className: 'bg-green-100 text-green-800 border-green-200' }
      case 'cancelled':
        return { text: 'Cancelado', className: 'bg-red-100 text-red-800 border-red-200' }
      default:
        return { text: status || 'Sin estado', className: 'bg-gray-100 text-gray-800 border-gray-200' }
    }
  }

  return (
    <section className="space-y-6">
      <div className="grid gap-4 md:grid-cols-4">
        <Card className="p-4">
          <p className="text-xs text-muted-foreground">Compras totales</p>
          <p className="text-2xl font-semibold">{summary.totalOrders}</p>
          <p className="text-xs text-muted-foreground">Ultimos registros</p>
        </Card>
        <Card className="p-4">
          <p className="text-xs text-muted-foreground">Ingresos</p>
          <p className="text-2xl font-semibold">{formatCurrency(summary.totalRevenue)}</p>
          <p className="text-xs text-muted-foreground">Promedio {formatCurrency(summary.averageTicket)}</p>
        </Card>
        <Card className="p-4">
          <p className="text-xs text-muted-foreground">Ruta mas tomada</p>
          <p className="text-lg font-semibold truncate">{summary.topRoute}</p>
          <p className="text-xs text-muted-foreground">Top municipio {summary.topCity}</p>
        </Card>
        <Card className="p-4">
          <p className="text-xs text-muted-foreground">Mejor hora</p>
          <p className="text-2xl font-semibold">{summary.topHour}</p>
          <p className="text-xs text-muted-foreground">Basado en compras</p>
        </Card>
      </div>

      <div className="grid gap-4 lg:grid-cols-3">
        <Card className="p-4 lg:col-span-2">
          <div className="flex items-center justify-between mb-4">
            <div>
              <p className="text-sm font-semibold">Insights rapidos</p>
              <p className="text-xs text-muted-foreground">Puntos clave del rendimiento</p>
            </div>
            <Sparkles size={18} className="text-muted-foreground" />
          </div>
          <div className="grid gap-4 md:grid-cols-3 text-sm">
            <div className="flex items-start gap-3">
              <div className="flex h-8 w-8 items-center justify-center rounded-md bg-emerald-500/10 text-emerald-600">
                <MapPin size={16} />
              </div>
              <div>
                <p className="text-xs text-muted-foreground">Municipio top</p>
                <p className="font-semibold">{summary.topCity}</p>
              </div>
            </div>
            <div className="flex items-start gap-3">
              <div className="flex h-8 w-8 items-center justify-center rounded-md bg-blue-500/10 text-blue-600">
                <Route size={16} />
              </div>
              <div>
                <p className="text-xs text-muted-foreground">Ruta preferida</p>
                <p className="font-semibold">{summary.topRoute}</p>
              </div>
            </div>
            <div className="flex items-start gap-3">
              <div className="flex h-8 w-8 items-center justify-center rounded-md bg-amber-500/10 text-amber-600">
                <Timer size={16} />
              </div>
              <div>
                <p className="text-xs text-muted-foreground">Hora mas demandada</p>
                <p className="font-semibold">{summary.topHour}</p>
              </div>
            </div>
            <div className="flex items-start gap-3">
              <div className="flex h-8 w-8 items-center justify-center rounded-md bg-slate-500/10 text-slate-600">
                <Building2 size={16} />
              </div>
              <div>
                <p className="text-xs text-muted-foreground">Municipios activos</p>
                <p className="font-semibold">{summary.cityMap.size}</p>
              </div>
            </div>
            <div className="flex items-start gap-3">
              <div className="flex h-8 w-8 items-center justify-center rounded-md bg-rose-500/10 text-rose-600">
                <Star size={16} />
              </div>
              <div>
                <p className="text-xs text-muted-foreground">Reviews marcados</p>
                <p className="font-semibold">{reviewItems.length}</p>
              </div>
            </div>
          </div>
        </Card>

        <Card className="p-4">
          <div className="flex items-center justify-between mb-4">
            <div>
              <p className="text-sm font-semibold">Horas mas tomadas</p>
              <p className="text-xs text-muted-foreground">Top 5 horarios</p>
            </div>
            <Timer size={18} className="text-muted-foreground" />
          </div>
          <div className="space-y-3">
            {topHours.length ? (
              topHours.map((hour) => (
                <div key={hour.label} className="flex items-center justify-between text-sm">
                  <span>{hour.label}</span>
                  <Badge variant="secondary">{hour.value}</Badge>
                </div>
              ))
            ) : (
              <p className="text-sm text-muted-foreground">Sin datos de horarios</p>
            )}
          </div>
        </Card>
      </div>

      <Card className="p-0 overflow-hidden">
        <div className="flex items-center justify-between p-4 border-b border-border">
          <div>
            <p className="text-sm font-semibold">Ultimas compras</p>
            <p className="text-xs text-muted-foreground">Actividad reciente</p>
          </div>
          <Badge variant="outline">{recentOrders.length} registros</Badge>
        </div>
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead className="bg-muted/40 text-xs text-muted-foreground">
              <tr>
                <th className="px-4 py-3 text-left">Ruta</th>
                <th className="px-4 py-3 text-left">Municipio</th>
                <th className="px-4 py-3 text-left">Hora</th>
                <th className="px-4 py-3 text-left">Estado</th>
                <th className="px-4 py-3 text-right">Total</th>
              </tr>
            </thead>
            <tbody>
              {recentOrders.length ? (
                recentOrders.slice(0, 6).map((order) => (
                  <tr key={order.transaction_id} className="border-t border-border">
                    <td className="px-4 py-3 font-medium">{order.shipping_name || 'Sin ruta'}</td>
                    <td className="px-4 py-3 text-muted-foreground">{order.city || 'Sin municipio'}</td>
                    <td className="px-4 py-3 text-muted-foreground">{order.shipping_time || '-'}</td>
                    <td className="px-4 py-3">
                      <Badge variant="outline" className={getStatusBadge(order.status).className ?? ''}>
                        {getStatusBadge(order.status).text}
                      </Badge>
                    </td>
                    <td className="px-4 py-3 text-right font-semibold">
                      {formatCurrency(Number(order.amount) || 0)}
                    </td>
                  </tr>
                ))
              ) : (
                <tr>
                  <td className="px-4 py-6 text-center text-muted-foreground" colSpan={5}>
                    Sin compras registradas
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      </Card>
    </section>
  )
}
