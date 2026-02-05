'use client'

import React, { useState } from 'react'
import { AlertTriangle, Mail } from 'lucide-react'
import Navbar from '@/components/navigation/navbar'
import Footer from '@/components/navigation/footer'
import { Button } from '@/components/ui/button'

export default function DeleteAccountPage() {
  const [showConfirmation, setShowConfirmation] = useState(false)
  const [status, setStatus] = useState<'success' | 'error' | null>(null)
  const [loading, setLoading] = useState(false)
  const [email, setEmail] = useState('')
  const [otp, setOtp] = useState('')
  const [reason, setReason] = useState('')

  const handleDeleteRequest = () => setShowConfirmation(true)

  const confirmDelete = async () => {
    try {
      setLoading(true)
      const res = await fetch('/api/account/delete', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ email, otp: otp || null, reason: reason || null }),
      })

      if (!res.ok) throw new Error('Request failed')
      setStatus('success')
      setShowConfirmation(false)
    } catch {
      setStatus('error')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="min-h-screen bg-background text-foreground">
      <Navbar />

      <main className="space-y-14">
        <section className="px-4 sm:px-6 lg:px-8 py-16">
          <div className="max-w-5xl mx-auto">
            <h1 className="text-4xl md:text-5xl font-bold mb-4">Eliminar tu cuenta</h1>
            <p className="text-lg text-muted-foreground">Elimina permanentemente tu cuenta de Paceito.</p>
            <p className="text-sm text-muted-foreground mt-4">Última actualización: 5 de febrero de 2026</p>
          </div>
        </section>

        <section className="px-4 sm:px-6 lg:px-8 py-12 bg-muted/50">
          <div className="max-w-5xl mx-auto space-y-4">
            <h2 className="text-2xl md:text-3xl font-semibold">1. ¿Qué significa eliminar tu cuenta?</h2>
            <p>
              Al eliminar tu cuenta, tus datos personales, historial de reservas y preferencias se eliminarán de nuestros sistemas,
              salvo ciertos datos mínimos que debamos conservar por motivos legales o de seguridad. Esta acción no se puede deshacer.
            </p>
          </div>
        </section>

        <section className="px-4 sm:px-6 lg:px-8 py-12">
          <div className="max-w-5xl mx-auto space-y-4">
            <h2 className="text-2xl md:text-3xl font-semibold">2. Advertencia</h2>
            <div className="rounded-lg border border-border p-5 bg-background flex gap-3">
              <AlertTriangle className="text-destructive" size={22} />
              <div>
                <p className="font-semibold">Esta acción es irreversible.</p>
                <p className="text-muted-foreground">
                  Una vez completado el proceso, tu cuenta y datos eliminables no podrán recuperarse.
                </p>
              </div>
            </div>
          </div>
        </section>

        <section className="px-4 sm:px-6 lg:px-8 py-12 bg-muted/50">
          <div className="max-w-5xl mx-auto space-y-6">
            <h2 className="text-2xl md:text-3xl font-semibold">3. Verificación rápida</h2>

            <div className="grid gap-4 md:grid-cols-2">
              <div className="col-span-2 md:col-span-1">
                <label className="block text-sm font-semibold mb-1">Correo de tu cuenta</label>
                <input
                  type="email"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  placeholder="tu-correo@paceito.com.co"
                  className="w-full rounded-md border border-border bg-background px-3 py-2 focus:outline-none focus:ring-2 focus:ring-ring"
                />
                <p className="text-xs text-muted-foreground mt-1">Debe coincidir con el correo registrado en Paceito.</p>
              </div>

              <div className="col-span-2 md:col-span-1">
                <label className="block text-sm font-semibold mb-1">Código OTP (si requerido)</label>
                <input
                  type="text"
                  inputMode="numeric"
                  value={otp}
                  onChange={(e) => setOtp(e.target.value)}
                  placeholder="Ingresa tu código de verificación"
                  className="w-full rounded-md border border-border bg-background px-3 py-2 focus:outline-none focus:ring-2 focus:ring-ring"
                />
                <p className="text-xs text-muted-foreground mt-1">Te lo enviamos por correo/SMS/WhatsApp si tu cuenta lo requiere.</p>
              </div>

              <div className="col-span-2">
                <label className="block text-sm font-semibold mb-1">Motivo (opcional)</label>
                <textarea
                  value={reason}
                  onChange={(e) => setReason(e.target.value)}
                  rows={3}
                  placeholder="Cuéntanos brevemente el motivo (opcional)"
                  className="w-full rounded-md border border-border bg-background px-3 py-2 focus:outline-none focus:ring-2 focus:ring-ring"
                />
              </div>
            </div>

            {!status && (
              <div>
                <Button onClick={handleDeleteRequest}>Eliminar mi cuenta</Button>
              </div>
            )}

            {status === 'success' && (
              <div className="rounded-md border border-border bg-background p-4 text-sm">
                Solicitud enviada correctamente. Revisaremos el proceso y te confirmaremos por correo.
              </div>
            )}

            {status === 'error' && (
              <div className="rounded-md border border-border bg-background p-4 text-sm text-destructive">
                Ocurrió un error. Intenta nuevamente o contáctanos.
              </div>
            )}

            {showConfirmation && (
              <div className="rounded-lg border border-border bg-background p-5 space-y-3">
                <p className="font-semibold">¿Confirmas la eliminación de tu cuenta?</p>
                <div className="flex flex-wrap gap-3">
                  <Button onClick={confirmDelete} disabled={loading}>
                    {loading ? 'Procesando...' : 'Confirmar'}
                  </Button>
                  <Button variant="outline" onClick={() => setShowConfirmation(false)} disabled={loading}>
                    Cancelar
                  </Button>
                </div>
              </div>
            )}
          </div>
        </section>

        <section className="px-4 sm:px-6 lg:px-8 py-12">
          <div className="max-w-5xl mx-auto space-y-4">
            <h2 className="text-2xl md:text-3xl font-semibold">4. Contáctanos</h2>
            <p>¿Dudas antes de eliminar tu cuenta? Escríbenos:</p>
            <a href="mailto:contact@paceito.com.co" className="underline inline-flex items-center gap-2">
              <Mail size={18} />
              contact@paceito.com.co
            </a>
          </div>
        </section>

        <section className="px-4 sm:px-6 lg:px-8 py-12 bg-muted/50">
          <div className="max-w-5xl mx-auto space-y-4">
            <h2 className="text-2xl md:text-3xl font-semibold">5. Qué se eliminará</h2>
            <ul className="list-disc pl-5 space-y-2">
              <li>Perfil e información personal (nombre, correo, teléfono).</li>
              <li>Historial de reservas, pagos y preferencias.</li>
              <li>Rutas favoritas y listas guardadas.</li>
              <li>Datos de reservas administrados por Paceito.</li>
              <li>Mensajes y comunicaciones vinculadas a tu cuenta dentro del servicio.</li>
            </ul>
          </div>
        </section>

        <section className="px-4 sm:px-6 lg:px-8 py-12">
          <div className="max-w-5xl mx-auto space-y-4">
            <h2 className="text-2xl md:text-3xl font-semibold">6. Pasos para eliminar</h2>
            <ol className="list-decimal pl-5 space-y-2">
              <li>Completa el formulario con tu correo y, si aplica, el OTP.</li>
              <li>Confirma la solicitud desde esta pantalla.</li>
              <li>Recibirás una notificación por correo con el estado del proceso.</li>
            </ol>
          </div>
        </section>
      </main>

      <Footer />
    </div>
  )
}
