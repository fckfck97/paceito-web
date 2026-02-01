'use client'

import React from "react"

import { useState } from 'react'
import { useRouter } from 'next/navigation'
import Link from 'next/link'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { InputOTP, InputOTPGroup, InputOTPSlot } from '@/components/ui/input-otp'
import { Card } from '@/components/ui/card'
import { saveAuth, saveUser, loadAuth, buildApiUrl } from '@/lib/auth'
import { ENDPOINTS } from '@/lib/endpoints'
import { ArrowLeft, Mail, Lock, AlertCircle, Loader2 } from 'lucide-react'
import Navbar from '@/components/navigation/navbar'
import Footer from '@/components/navigation/footer'

export default function LoginPage() {
  const router = useRouter()
  const [step, setStep] = useState<'email' | 'otp' | 'success'>('email')
  const [email, setEmail] = useState('')
  const [otp, setOtp] = useState('')
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)
  const [timeLeft, setTimeLeft] = useState(0)

  const handleRequestOtp = async (e: React.FormEvent) => {
    e.preventDefault()
    setError('')
    setLoading(true)

    if (!email || !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) {
      setError('Correo válido requerido')
      setLoading(false)
      return
    }

    try {
      const res = await fetch(buildApiUrl(ENDPOINTS.LOGIN_OTP_REQUEST), {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ email }),
      })

      const data = await res.json().catch(() => ({}))

      if (!res.ok) {
        throw new Error(data?.detail || 'Error enviando código.')
      }

      setStep('otp')
      setTimeLeft(30)

      const interval = setInterval(() => {
        setTimeLeft((prev) => {
          if (prev <= 1) {
            clearInterval(interval)
            return 0
          }
          return prev - 1
        })
      }, 1000)
    } catch (err: any) {
      setError(err?.message || 'Error enviando código. Intenta de nuevo.')
    } finally {
      setLoading(false)
    }
  }

  const handleVerifyOtp = async (e: React.FormEvent) => {
    e.preventDefault()
    setError('')
    setLoading(true)

    if (otp.length !== 6) {
      setError('Código debe tener 6 dígitos')
      setLoading(false)
      return
    }

    try {
      const res = await fetch(buildApiUrl(ENDPOINTS.LOGIN_OTP_VERIFY), {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          identifier: email,
          otp: otp,
          source: 'web',
        }),
      })

      const data = await res.json().catch(() => ({}))

      if (!res.ok) {
        throw new Error(data?.detail || 'Código incorrecto.')
      }

      saveAuth(data)
      saveUser({
        username: email,
        role: 'Vendedor',
      })

      setStep('success')
      setTimeout(() => router.push('/dashboard'), 2000)
    } catch (err: any) {
      setError(err?.message || 'Código incorrecto')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="min-h-screen bg-background text-foreground">
      <Navbar />
      <div className="flex items-center justify-center p-4 min-h-[calc(100vh-64px)]">
        <div className="w-full max-w-md">
        <Link href="/" className="flex items-center gap-2 text-sm mb-8 text-muted-foreground hover:text-foreground">
          <ArrowLeft size={16} />
          Volver
        </Link>

        {step === 'email' && (
          <Card className="p-8">
            <div className="mb-8">
              <p className="text-2xl font-bold">Iniciar sesión</p>
              <p className="text-sm text-muted-foreground mt-1">Con correo y código OTP</p>
            </div>

            {error && (
              <div className="bg-red-50 dark:bg-red-950 border border-red-200 dark:border-red-800 rounded-lg p-3 mb-6 flex gap-2">
                <AlertCircle size={16} className="text-red-600 dark:text-red-400 mt-0.5 flex-shrink-0" />
                <p className="text-sm text-red-700 dark:text-red-300">{error}</p>
              </div>
            )}

            <form onSubmit={handleRequestOtp} className="space-y-4">
              <div>
                <label htmlFor="email" className="text-sm font-semibold block mb-2">
                  Correo electrónico
                </label>
                <div className="relative">
                  <Mail size={16} className="absolute left-3 top-3 text-muted-foreground" />
                  <Input
                    id="email"
                    type="email"
                    placeholder="tu@correo.com"
                    value={email}
                    onChange={(e) => setEmail(e.target.value)}
                    className="pl-10"
                    disabled={loading}
                  />
                </div>
              </div>

              <Button type="submit" className="w-full" disabled={loading}>
                {loading ? (
                  <>
                    <Loader2 size={16} className="animate-spin mr-2" />
                    Enviando...
                  </>
                ) : (
                  'Enviar código'
                )}
              </Button>
            </form>
          </Card>
        )}

        {step === 'otp' && (
          <Card className="p-8">
            <div className="mb-8">
              <p className="text-2xl font-bold">Confirma tu identidad</p>
              <p className="text-sm text-muted-foreground mt-1">Código enviado a {email}</p>
            </div>

            {error && (
              <div className="bg-red-50 dark:bg-red-950 border border-red-200 dark:border-red-800 rounded-lg p-3 mb-6 flex gap-2">
                <AlertCircle size={16} className="text-red-600 dark:text-red-400 mt-0.5 flex-shrink-0" />
                <p className="text-sm text-red-700 dark:text-red-300">{error}</p>
              </div>
            )}

            <form onSubmit={handleVerifyOtp} className="space-y-4">
              <div>
                <label htmlFor="otp" className="text-sm font-semibold block mb-2">
                  Código OTP (6 dígitos)
                </label>
                <div className="flex items-center gap-3">
                  <div className="h-10 w-10 rounded-md bg-muted flex items-center justify-center">
                    <Lock size={16} className="text-muted-foreground" />
                  </div>
                  <InputOTP
                    maxLength={6}
                    value={otp}
                    onChange={(value) => setOtp(value.replace(/\D/g, ''))}
                    inputMode="numeric"
                    pattern="[0-9]*"
                    disabled={loading}
                  >
                    <InputOTPGroup className="gap-2">
                      {Array.from({ length: 6 }).map((_, index) => (
                        <InputOTPSlot
                          key={index}
                          index={index}
                          className="h-11 w-11 text-base"
                        />
                      ))}
                    </InputOTPGroup>
                  </InputOTP>
                </div>
              </div>

              <div className="text-center text-xs text-muted-foreground">
                {timeLeft > 0 ? (
                  <p>Código vence en {timeLeft}s</p>
                ) : (
                  <p className="text-red-600 dark:text-red-400">Código expirado</p>
                )}
              </div>

              <Button type="submit" className="w-full" disabled={loading || timeLeft === 0}>
                {loading ? (
                  <>
                    <Loader2 size={16} className="animate-spin mr-2" />
                    Verificando...
                  </>
                ) : (
                  'Confirmar'
                )}
              </Button>

              <div className="grid grid-cols-2 gap-2">
                <Button
                  type="button"
                  variant="outline"
                  size="sm"
                  onClick={() => {
                    setStep('email')
                    setOtp('')
                    setError('')
                  }}
                  disabled={loading}
                >
                  Cambiar correo
                </Button>
                <Button
                  type="button"
                  variant="outline"
                  size="sm"
                  onClick={handleRequestOtp}
                  disabled={loading || timeLeft > 0}
                >
                  Reenviar
                </Button>
              </div>
            </form>
          </Card>
        )}

        {step === 'success' && (
          <Card className="p-8 text-center">
            <div className="mb-4">
              <div className="w-12 h-12 rounded-full bg-green-100 dark:bg-green-950 flex items-center justify-center mx-auto mb-4">
                <span className="text-2xl">✓</span>
              </div>
              <p className="text-2xl font-bold">¡Listo!</p>
              <p className="text-sm text-muted-foreground mt-2">Redirigiendo al dashboard...</p>
            </div>
          </Card>
        )}
      </div>
      <Footer />
    </div>
    </div>
  )
}
