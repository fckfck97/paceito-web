'use client'

import { Badge } from '@/components/ui/badge'
import { Card } from '@/components/ui/card'
import { ClipboardList, MapPin, Ticket, UserCheck } from 'lucide-react'
import { useDashboard } from '../_components/dashboard-provider'
import { formatCurrency } from '../_lib/dashboard-data'

const formatDateTime = (value?: string) => {
  if (!value) return '-'
  const date = new Date(value)
  if (Number.isNaN(date.getTime())) return value
  return date.toLocaleString()
}

const formatSeatList = (values?: string[]) => {
  if (!values || values.length === 0) return '-'
  return values.join(', ')
}

export default function DashboardComprasPage() {
  const { orders } = useDashboard()
  const getStatusBadge = (status?: string) => {
    const value = status || 'sin_estado'
    switch (value) {
      case 'pending':
        return { text: 'Pendiente', className: 'bg-yellow-100 text-yellow-800 border-yellow-200' }
      case 'expired':
        return { text: 'Expirado', className: 'bg-gray-200 text-gray-800 border-gray-300' }
      case 'in_progress':
        return { text: 'En progreso', className: 'bg-blue-100 text-blue-800 border-blue-200' }
      case 'completed':
        return { text: 'Completado', className: 'bg-green-100 text-green-800 border-green-200' }
      case 'cancelled':
        return { text: 'Cancelado', className: 'bg-red-100 text-red-800 border-red-200' }
      default:
        return { text: value, className: 'bg-gray-100 text-gray-800 border-gray-200' }
    }
  }
  return (
    <section className="space-y-4">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-lg font-semibold">Compras recientes</h2>
          <p className="text-sm text-muted-foreground">Detalle por paseo, ruta y municipio</p>
        </div>
        <Badge variant="outline" className="flex items-center gap-1">
          <ClipboardList size={12} />
          {orders.length} registros
        </Badge>
      </div>

      {orders.length ? (
        <div className="space-y-4">
          {orders.map((order) => (
            <Card key={order.transaction_id} className="p-4 space-y-4">
              <div className="flex flex-col gap-3 md:flex-row md:items-center md:justify-between">
                <div>
                  <p className="text-sm font-semibold">{order.shipping_name || 'Sin ruta'}</p>
                  <p className="text-xs text-muted-foreground">Orden {order.transaction_id}</p>
                </div>
                <div className="flex flex-wrap items-center gap-2 text-xs">
                  <Badge variant="outline" className={getStatusBadge(order.status).className ?? ''}>
                    {getStatusBadge(order.status).text}
                  </Badge>
                  <Badge variant="outline">{formatCurrency(Number(order.amount) || 0)}</Badge>
                  <Badge variant="outline" className="flex items-center gap-1">
                    <MapPin size={12} />
                    {order.city || 'Sin municipio'}
                  </Badge>
                </div>
              </div>

              <div className="grid gap-3 text-sm md:grid-cols-3">
                <div>
                  <p className="text-xs text-muted-foreground">Hora de salida</p>
                  <p className="font-medium">{order.shipping_time || '-'}</p>
                </div>
                <div>
                  <p className="text-xs text-muted-foreground">Fecha de compra</p>
                  <p className="font-medium">{formatDateTime(order.date_issued)}</p>
                </div>
                <div>
                  <p className="text-xs text-muted-foreground">Valor del viaje</p>
                  <p className="font-medium">{formatCurrency(Number(order.shipping_price) || 0)}</p>
                </div>
              </div>

              <div className="grid gap-3 md:grid-cols-2">
                <Card className="border border-border p-3">
                  <p className="text-xs text-muted-foreground mb-2">Items comprados</p>
                  {order.order_items && order.order_items.length ? (
                    <div className="space-y-2">
                      {order.order_items.map((item, index) => (
                        <div key={`${order.transaction_id}-item-${index}`} className="text-sm">
                          <div className="flex items-center justify-between">
                            <span className="font-medium">{item.name || 'Paseo'}</span>
                            <Badge variant="secondary">x{item.count || 1}</Badge>
                          </div>
                        </div>
                      ))}
                    </div>
                  ) : (
                    <p className="text-sm text-muted-foreground">Sin items detallados.</p>
                  )}
                </Card>

                <Card className="border border-border p-3">
                  <p className="text-xs text-muted-foreground mb-2">Tickets y puestos</p>
                  {order.tickets && order.tickets.length ? (
                    <div className="space-y-3">
                      {order.tickets.map((ticket, index) => (
                        <div key={ticket.id || `${order.transaction_id}-ticket-${index}`} className="rounded-md border border-border p-3">
                          <div className="flex items-start justify-between">
                            <div>
                              <p className="text-sm font-semibold flex items-center gap-2">
                                <Ticket size={14} />
                                Codigo {ticket.code || '-'}
                              </p>
                              <p className="text-xs text-muted-foreground">
                                Estado: {getStatusBadge(ticket.status).text}
                              </p>
                            </div>
                            <Badge variant="secondary">Puestos {ticket.seat_count || 0}</Badge>
                          </div>
                          <div className="grid gap-2 mt-3 text-xs md:grid-cols-2">
                            <div>
                              <p className="text-muted-foreground">Puestos</p>
                              <p className="font-medium">{formatSeatList(ticket.seat_numbers)}</p>
                            </div>
                            <div>
                              <p className="text-muted-foreground">Pasajeros</p>
                              <p className="font-medium">
                                {ticket.seat_passengers && Object.keys(ticket.seat_passengers).length
                                  ? JSON.stringify(ticket.seat_passengers)
                                  : '-'}
                              </p>
                            </div>
                            <div>
                              <p className="text-muted-foreground">Redimido por</p>
                              <p className="font-medium flex items-center gap-1">
                                <UserCheck size={12} />
                                {ticket.validated_by_name || ticket.validated_by_email || 'Sin redimir'}
                              </p>
                            </div>
                            <div>
                              <p className="text-muted-foreground">Fecha redencion</p>
                              <p className="font-medium">{formatDateTime(ticket.validated_at || undefined)}</p>
                            </div>
                          </div>
                        </div>
                      ))}
                    </div>
                  ) : (
                    <p className="text-sm text-muted-foreground">Sin tickets emitidos.</p>
                  )}
                </Card>
              </div>
            </Card>
          ))}
        </div>
      ) : (
        <Card className="p-6 text-center text-sm text-muted-foreground">
          Sin compras registradas
        </Card>
      )}
    </section>
  )
}
