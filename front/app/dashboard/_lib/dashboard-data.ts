'use client'

import { useEffect, useMemo, useState } from 'react'
import { useRouter } from 'next/navigation'
import {
  buildApiUrl,
  clearAuth,
  fetchWithAuth,
  loadAuth,
  loadUser,
  saveUser,
  UserData,
} from '@/lib/auth'

const API_BASE_URL = process.env.NEXT_PUBLIC_API_BASE_URL || 'http://localhost:8000/api'
const AUTH_BASE_URL = API_BASE_URL.replace(/\/api\/?$/, '')

const buildAuthUrl = (path: string): string => {
  if (!path) {
    return AUTH_BASE_URL
  }
  if (path.startsWith('http://') || path.startsWith('https://')) {
    return path
  }
  if (path.startsWith('/')) {
    return `${AUTH_BASE_URL}${path}`
  }
  return `${AUTH_BASE_URL}/${path}`
}

export const formatCurrency = (value: number) => {
  if (!Number.isFinite(value)) return '0'
  return new Intl.NumberFormat('es-CO', {
    style: 'currency',
    currency: 'COP',
    maximumFractionDigits: 0,
  }).format(value)
}

type OrderItemInfo = {
  name?: string
  count?: number
  has_review?: boolean
}

export type TicketInfo = {
  id?: string
  code?: string
  status?: string
  seat_count?: number
  seat_numbers?: string[]
  seat_passengers?: Record<string, any>
  validated_at?: string | null
  validated_by_id?: string | null
  validated_by_name?: string | null
  validated_by_email?: string | null
  generated_by_id?: string | null
  generated_by_name?: string | null
  generated_by_email?: string | null
}

export type OrderInfo = {
  transaction_id: string
  status?: string
  amount?: number
  shipping_price?: number
  shipping_time?: string
  shipping_name?: string
  city?: string
  date_issued?: string
  order_items?: OrderItemInfo[]
  tickets?: TicketInfo[]
}

export type DashboardSummary = {
  totalOrders: number
  totalRevenue: number
  totalTrips: number
  averageTicket: number
  topCity: string
  topRoute: string
  topHour: string
  cityMap: Map<string, number>
  routeMap: Map<string, number>
  hourMap: Map<number, number>
  statusMap: Map<string, number>
}

const parseHour = (value?: string) => {
  if (!value) return null
  const base = value.split('-')[0]?.trim() || value.trim()
  const match = base.match(/(\d{1,2})(?::(\d{2}))?\s*(AM|PM)?/i)
  if (!match) return null
  let hour = Number(match[1])
  const meridiem = match[3]?.toUpperCase()
  if (meridiem) {
    if (meridiem === 'PM' && hour < 12) hour += 12
    if (meridiem === 'AM' && hour === 12) hour = 0
  }
  if (Number.isNaN(hour)) return null
  return hour
}

const toDayKey = (value?: string) => {
  if (!value) return null
  const date = new Date(value)
  if (Number.isNaN(date.getTime())) return null
  return date.toISOString().slice(0, 10)
}

const computeSummary = (orders: OrderInfo[]): DashboardSummary => {
  const totalOrders = orders.length
  const totalRevenue = orders.reduce((acc, order) => acc + (Number(order.amount) || 0), 0)
  const totalTrips = orders.reduce((acc, order) => acc + (Number(order.shipping_price) || 0), 0)
  const averageTicket = totalOrders ? totalRevenue / totalOrders : 0

  const cityMap = new Map<string, number>()
  const routeMap = new Map<string, number>()
  const hourMap = new Map<number, number>()
  const statusMap = new Map<string, number>()

  orders.forEach((order) => {
    const city = order.city?.trim() || 'Sin municipio'
    cityMap.set(city, (cityMap.get(city) || 0) + 1)

    const route = order.shipping_name?.trim() || 'Sin ruta'
    routeMap.set(route, (routeMap.get(route) || 0) + 1)

    const hour = parseHour(order.shipping_time)
    if (hour !== null) {
      hourMap.set(hour, (hourMap.get(hour) || 0) + 1)
    }

    const status = order.status || 'sin_estado'
    statusMap.set(status, (statusMap.get(status) || 0) + 1)
  })

  const topCity = Array.from(cityMap.entries()).sort((a, b) => b[1] - a[1])[0]?.[0]
  const topRoute = Array.from(routeMap.entries()).sort((a, b) => b[1] - a[1])[0]?.[0]
  const topHour = Array.from(hourMap.entries()).sort((a, b) => b[1] - a[1])[0]?.[0]

  return {
    totalOrders,
    totalRevenue,
    totalTrips,
    averageTicket,
    topCity: topCity || '-',
    topRoute: topRoute || '-',
    topHour: topHour !== undefined ? `${String(topHour).padStart(2, '0')}:00` : '-',
    cityMap,
    routeMap,
    hourMap,
    statusMap,
  }
}

export const useDashboardData = () => {
  const router = useRouter()
  const [user, setUser] = useState<UserData | null>(() => loadUser())
  const [orders, setOrders] = useState<OrderInfo[]>([])
  const [loading, setLoading] = useState(true)
  const [userError, setUserError] = useState('')
  const [ordersError, setOrdersError] = useState('')
  const [lastUpdated, setLastUpdated] = useState<Date | null>(null)

  useEffect(() => {
    const auth = loadAuth()
    if (!auth?.access) {
      router.replace('/login')
      return
    }

    let active = true

    const loadData = async () => {
      setLoading(true)
      setUserError('')
      setOrdersError('')

      try {
        const userRes = await fetchWithAuth(buildAuthUrl('/authentication/users/me/'))
        const userData = await userRes.json().catch(() => null)

        if (userRes.status === 401) {
          clearAuth()
          router.replace('/login')
          return
        }

        if (!userRes.ok) {
          throw new Error(userData?.detail || 'No fue posible cargar el usuario.')
        }

        if (active) {
          setUser(userData)
          saveUser(userData)
        }
      } catch (err: any) {
        if (active) {
          setUserError(err?.message || 'Error cargando usuario.')
        }
      }

      try {
        const ordersRes = await fetchWithAuth(buildApiUrl('/orders/get-orders'))
        const ordersData = await ordersRes.json().catch(() => null)

        if (!ordersRes.ok) {
          throw new Error(ordersData?.error || 'No fue posible cargar las compras.')
        }

        const summaries = Array.isArray(ordersData?.orders) ? ordersData.orders : []

        if (!summaries.length) {
          if (active) {
            setOrders([])
          }
        } else {
          const detailedOrders = await Promise.all(
            summaries.map(async (summary: any) => {
              try {
                const [detailRes, ticketsRes] = await Promise.all([
                  fetchWithAuth(buildApiUrl(`/orders/get-order/${summary.transaction_id}`)),
                  fetchWithAuth(
                    buildApiUrl(`/orders/order/${summary.transaction_id}/tickets/`),
                  ),
                ])
                const detailData = await detailRes.json().catch(() => null)
                const ticketsData = await ticketsRes.json().catch(() => null)
                const order = detailData?.order
                const tickets = Array.isArray(ticketsData) ? ticketsData : []
                if (detailRes.ok && order) {
                  return {
                    transaction_id: order.transaction_id || summary.transaction_id,
                    status: order.status || summary.status,
                    amount: Number(order.amount ?? summary.amount ?? 0),
                    shipping_price: Number(order.shipping_price ?? summary.shipping_price ?? 0),
                    shipping_time: order.shipping_time || summary.shipping_time || '',
                    shipping_name: order.shipping_name || summary.shipping_name || '',
                    city: order.city || summary.city || '',
                    date_issued: order.date_issued || summary.date_issued || '',
                    order_items: Array.isArray(order.order_items) ? order.order_items : [],
                    tickets,
                  }
                }
              } catch (err) {
                // ignore detail error
              }

              return {
                transaction_id: summary.transaction_id,
                status: summary.status,
                amount: Number(summary.amount ?? 0),
                shipping_price: Number(summary.shipping_price ?? 0),
                city: summary.city || '',
                date_issued: summary.date_issued || '',
                shipping_time: summary.shipping_time || '',
                shipping_name: summary.shipping_name || '',
                order_items: [],
                tickets: [],
              }
            }),
          )

          if (active) {
            setOrders(detailedOrders)
          }
        }
      } catch (err: any) {
        if (active) {
          setOrdersError(err?.message || 'Error cargando compras.')
        }
      } finally {
        if (active) {
          setLoading(false)
          setLastUpdated(new Date())
        }
      }
    }

    loadData()

    return () => {
      active = false
    }
  }, [router])

  const summary = useMemo(() => computeSummary(orders), [orders])

  const ordersByCity = useMemo(
    () =>
      Array.from(summary.cityMap.entries()).map(([city, count]) => ({
        name: city,
        value: count,
      })),
    [summary.cityMap],
  )

  const ordersByRoute = useMemo(
    () =>
      Array.from(summary.routeMap.entries())
        .map(([route, count]) => ({ name: route, value: count }))
        .sort((a, b) => b.value - a.value)
        .slice(0, 6),
    [summary.routeMap],
  )

  const ordersByHour = useMemo(() => {
    const data = Array.from(summary.hourMap.entries())
      .map(([hour, count]) => ({
        hour,
        label: `${String(hour).padStart(2, '0')}:00`,
        value: count,
      }))
      .sort((a, b) => a.hour - b.hour)

    return data
  }, [summary.hourMap])

  const ordersByDay = useMemo(() => {
    const today = new Date()
    const days = Array.from({ length: 7 }).map((_, index) => {
      const date = new Date(today)
      date.setDate(today.getDate() - (6 - index))
      return date.toISOString().slice(0, 10)
    })

    const map = new Map<string, number>()
    orders.forEach((order) => {
      const key = toDayKey(order.date_issued)
      if (!key) return
      map.set(key, (map.get(key) || 0) + 1)
    })

    return days.map((day) => ({
      day,
      label: day.slice(5),
      value: map.get(day) || 0,
    }))
  }, [orders])

  const ordersByStatus = useMemo(
    () =>
      Array.from(summary.statusMap.entries()).map(([status, count]) => ({
        name: status,
        value: count,
      })),
    [summary.statusMap],
  )

  const topHours = useMemo(
    () =>
      Array.from(summary.hourMap.entries())
        .map(([hour, count]) => ({
          hour,
          label: `${String(hour).padStart(2, '0')}:00`,
          value: count,
        }))
        .sort((a, b) => b.value - a.value)
        .slice(0, 5),
    [summary.hourMap],
  )

  const recentOrders = useMemo(
    () =>
      [...orders]
        .sort((a, b) => {
          const aTime = new Date(a.date_issued || 0).getTime()
          const bTime = new Date(b.date_issued || 0).getTime()
          return bTime - aTime
        })
        .slice(0, 12),
    [orders],
  )

  const reviewItems = useMemo(() => {
    const items: Array<{
      orderId: string
      name: string
      count: number
      city: string
      route: string
    }> = []
    orders.forEach((order) => {
      order.order_items?.forEach((item) => {
        if (item.has_review) {
          items.push({
            orderId: order.transaction_id,
            name: item.name || order.shipping_name || 'Paseo',
            count: Number(item.count) || 1,
            city: order.city || '-',
            route: order.shipping_name || '-',
          })
        }
      })
    })
    return items
  }, [orders])

  return {
    user,
    orders,
    loading,
    userError,
    ordersError,
    lastUpdated,
    summary,
    ordersByCity,
    ordersByRoute,
    ordersByHour,
    ordersByDay,
    ordersByStatus,
    topHours,
    recentOrders,
    reviewItems,
  }
}
