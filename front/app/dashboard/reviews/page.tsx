'use client'

import { Badge } from '@/components/ui/badge'
import { Card } from '@/components/ui/card'
import { AlertCircle, Star } from 'lucide-react'
import { useDashboard } from '../_components/dashboard-provider'

export default function DashboardReviewsPage() {
  const { reviewItems } = useDashboard()

  return (
    <section className="space-y-4">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-lg font-semibold">Reviews</h2>
          <p className="text-sm text-muted-foreground">Reviews marcados en el backend</p>
        </div>
        <Badge variant="outline" className="flex items-center gap-1">
          <Star size={12} />
          {reviewItems.length} reviews
        </Badge>
      </div>

      <Card className="p-4 border-amber-200 bg-amber-50 text-amber-800">
        <div className="flex items-start gap-2">
          <AlertCircle size={16} className="mt-0.5" />
          <p className="text-sm">
            El backend solo expone el flag has_review. Para mostrar comentario, rating y autor,
            necesito el endpoint de reviews.
          </p>
        </div>
      </Card>

      <div className="grid gap-4 md:grid-cols-2">
        {reviewItems.length ? (
          reviewItems.map((item, index) => (
            <Card key={`${item.orderId}-${index}`} className="p-4">
              <div className="flex items-start justify-between">
                <div>
                  <p className="text-sm font-semibold">{item.name}</p>
                  <p className="text-xs text-muted-foreground">Orden {item.orderId}</p>
                  <p className="text-xs text-muted-foreground">Municipio: {item.city}</p>
                </div>
                <Badge variant="secondary">x{item.count}</Badge>
              </div>
              <p className="mt-3 text-xs text-muted-foreground">Detalle del review pendiente.</p>
            </Card>
          ))
        ) : (
          <Card className="p-4 text-sm text-muted-foreground">
            No hay reviews disponibles para mostrar.
          </Card>
        )}
      </div>
    </section>
  )
}
