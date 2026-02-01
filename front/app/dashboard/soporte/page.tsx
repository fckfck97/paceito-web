'use client'

import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { Card } from '@/components/ui/card'
import { LifeBuoy } from 'lucide-react'

export default function DashboardSoportePage() {
  return (
    <section className="space-y-4">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-lg font-semibold">Soporte tecnico</h2>
          <p className="text-sm text-muted-foreground">Canales para incidencias y ayuda</p>
        </div>
        <Badge variant="outline" className="flex items-center gap-1">
          <LifeBuoy size={12} />
          Activo
        </Badge>
      </div>

      <Card className="p-6">
        <div className="grid gap-4 md:grid-cols-3">
          <div>
            <p className="text-xs text-muted-foreground">Contacto</p>
            <p className="text-sm font-semibold">soporte@paceito.com</p>
          </div>
          <div>
            <p className="text-xs text-muted-foreground">Horario</p>
            <p className="text-sm font-semibold">Lun a Sab, 8:00 - 18:00</p>
          </div>
          <div>
            <p className="text-xs text-muted-foreground">SLA</p>
            <p className="text-sm font-semibold">Respuesta </p>
          </div>
        </div>
        <Button className="mt-6" variant="outline">
          Abrir ticket de soporte
        </Button>
      </Card>
    </section>
  )
}
