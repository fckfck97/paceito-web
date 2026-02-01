'use client'

import React from "react"

import { useState, useRef, useEffect } from 'react'
import Link from 'next/link'
import Image from 'next/image'
import { useTheme } from '@/components/theme-provider'
import { ChevronRight, Sun, Moon, MapPin, Filter, BarChart3, Share2, Bell, HelpCircle, Download, Star, ArrowRight, Menu, X, ChevronLeft } from 'lucide-react'
import { Button } from '@/components/ui/button'
import { Card } from '@/components/ui/card'
import { Input } from '@/components/ui/input'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select'
import { Accordion, AccordionContent, AccordionItem, AccordionTrigger } from '@/components/ui/accordion'
import Navbar from '@/components/navigation/navbar'
import Footer from '@/components/navigation/footer'

const testimonios = [
  {
    autor: 'Carlos M.',
    cargo: 'Conductor de bus turístico',
    texto: 'Excelente para gestionar mis tours. Los pasajeros aman las rutas personalizadas.',
  },
  {
    autor: 'María López',
    cargo: 'Agencia de turismo',
    texto: 'Los tours por zonas turísticas son completos. Cliente muy feliz con Paceíto.',
  },
  {
    autor: 'Juan Pérez',
    cargo: 'Turista local',
    texto: 'Descubrí paseos increíbles en mi municipio. Súper recomendado.',
  },
]

const faqs = [
  {
    pregunta: '¿Qué son los paseos en Paceíto?',
    respuesta: 'Son rutas de bus turísticas personalizadas dentro de municipios. Recorren zonas turísticas, puntos de interés y atractivos locales.',
  },
  {
    pregunta: '¿Dónde se ofrecen estos paseos?',
    respuesta: 'Disponibles en municipios de todos los departamentos de Colombia. Cada municipio tiene sus propias rutas con atractivos únicos.',
  },
  {
    pregunta: '¿Puedo guardar mis paseos favoritos?',
    respuesta: 'Sí. Inicia sesión y guarda los paseos que te interesen para acceder después fácilmente.',
  },
  {
    pregunta: '¿Cómo funciona el sistema de filtros?',
    respuesta: 'Selecciona tu municipio y filtra por tipo de zona turística, duración y nivel de actividad física.',
  },
]

export default function Page() {
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false)
  const [email, setEmail] = useState('')
  const [emailSent, setEmailSent] = useState(false)
  const [currentSlide, setCurrentSlide] = useState(0)

  const appScreens = [
    { id: 1, title: 'Busca rutas', image: '/app-screen-1.jpg' },
    { id: 2, title: 'Gestiona favoritas', image: '/app-screen-2.jpg' },
    { id: 3, title: 'Explora detalles', image: '/app-screen-3.jpg' },
  ]

  const nextSlide = () => {
    setCurrentSlide((prev) => (prev + 1) % appScreens.length)
  }

  const prevSlide = () => {
    setCurrentSlide((prev) => (prev - 1 + appScreens.length) % appScreens.length)
  }

  const handleNewsletterSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    if (email) {
      setEmailSent(true)
      setTimeout(() => {
        setEmail('')
        setEmailSent(false)
      }, 3000)
    }
  }

  return (
    <div className="min-h-screen bg-background text-foreground">
      <Navbar />


      <section className="px-4 sm:px-6 lg:px-8 py-20 max-w-7xl mx-auto">
        <div className="grid md:grid-cols-2 gap-12 items-center">
          <div>
            <h1 className="text-5xl md:text-6xl font-bold mb-6 text-balance">
              Paseos turísticos en tu municipio
            </h1>
            <p className="text-xl text-muted-foreground mb-8">
              Descubre y disfruta rutas de bus por zonas turísticas de tu municipio. Haz turismo local de forma fácil y organizada.
            </p>
            <div className="flex flex-col sm:flex-row gap-4 mb-8">
              <Link href="#descargar">
                <Button size="sm">
                  Descargar app
                </Button>
              </Link>
            </div>
            <div className="flex items-center gap-6 text-sm">
              <div>
                <p className="font-semibold">32</p>
                <p className="text-muted-foreground">Departamentos</p>
              </div>
              <div>
                <p className="font-semibold">800+</p>
                <p className="text-muted-foreground">Municipios</p>
              </div>
              <div>
                <p className="font-semibold">2000+</p>
                <p className="text-muted-foreground">Paseos turísticos</p>
              </div>
            </div>
          </div>
          <div className="bg-muted rounded-lg h-80 flex items-center justify-center">
            <MapPin size={48} className="text-muted-foreground" />
          </div>
        </div>
      </section>

      <section id="beneficios" className="px-4 sm:px-6 lg:px-8 py-20 bg-muted">
        <div className="max-w-7xl mx-auto">
          <h2 className="text-4xl font-bold mb-12 text-center">Por qué Paceíto</h2>
          <div className="grid md:grid-cols-3 gap-8">
            <Card className="p-6">
              <Filter size={32} className="mb-4" />
              <h3 className="text-xl font-semibold mb-2">Filtros por zona turística</h3>
              <p className="text-muted-foreground">Busca paseos según tipo de zona: plazas, museos, naturaleza, gastronomía y más.</p>
            </Card>
            <Card className="p-6">
              <BarChart3 size={32} className="mb-4" />
              <h3 className="text-xl font-semibold mb-2">Detalles completos</h3>
              <p className="text-muted-foreground">Duración, horarios, puntos de parada, nivel de actividad. Todo transparente.</p>
            </Card>
            <Card className="p-6">
              <Share2 size={32} className="mb-4" />
              <h3 className="text-xl font-semibold mb-2">Planifica y guarda</h3>
              <p className="text-muted-foreground">Guarda tus paseos favoritos y comparte con familia y amigos al instante.</p>
            </Card>
          </div>
        </div>
      </section>

      <section id="como-funciona" className="px-4 sm:px-6 lg:px-8 py-20">
        <div className="max-w-7xl mx-auto">
          <h2 className="text-4xl font-bold mb-12 text-center">Cómo funciona</h2>
          <div className="grid md:grid-cols-3 gap-8">
            {[
              { paso: 1, titulo: 'Elige municipio', desc: 'Selecciona tu municipio o el que quieras visitar' },
              { paso: 2, titulo: 'Filtra paseos', desc: 'Busca por zona turística, duración y horario' },
              { paso: 3, titulo: 'Disfruta', desc: 'Reserva y disfruta tu paseo turístico' },
            ].map((item) => (
              <div key={item.paso} className="text-center">
                <div className="w-12 h-12 rounded-full bg-accent text-background flex items-center justify-center text-lg font-bold mx-auto mb-4">
                  {item.paso}
                </div>
                <h3 className="text-xl font-semibold mb-2">{item.titulo}</h3>
                <p className="text-muted-foreground">{item.desc}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      <section id="cobertura" className="px-4 sm:px-6 lg:px-8 py-20 bg-muted">
        <div className="max-w-7xl mx-auto">
          <h2 className="text-4xl font-bold mb-12 text-center">Paseos en tu municipio</h2>
          <Card className="p-8 mb-8">
            <div className="grid md:grid-cols-2 gap-8">
              <div>
                <h3 className="font-semibold text-lg mb-4">Zonas turísticas cercanas</h3>
                <p className="text-muted-foreground mb-6">Explora paseos organizados en municipios de toda Colombia. Cada municipio ofrece rutas únicas por sus zonas turísticas más atractivas y puntos de interés.</p>
                <div className="space-y-3">
                  <div className="flex items-center gap-2">
                    <span className="text-sm font-semibold">800+</span>
                    <span className="text-sm text-muted-foreground">Municipios con paseos</span>
                  </div>
                  <div className="flex items-center gap-2">
                    <span className="text-sm font-semibold">2000+</span>
                    <span className="text-sm text-muted-foreground">Rutas turísticas activas</span>
                  </div>
                </div>
              </div>
              <div className="bg-background rounded-lg p-6">
                <label className="block text-sm font-semibold mb-4">Demo: Busca un paseo</label>
                <div className="space-y-4">
                  <Select>
                    <SelectTrigger>
                      <SelectValue placeholder="Selecciona municipio" />
                    </SelectTrigger>
                    <SelectContent>
                      <SelectItem value="medellin">Medellín - Antioquia</SelectItem>
                      <SelectItem value="bogota">Bogotá - Cundinamarca</SelectItem>
                      <SelectItem value="cartagena">Cartagena - Bolívar</SelectItem>
                      <SelectItem value="santamarta">Santa Marta - Magdalena</SelectItem>
                    </SelectContent>
                  </Select>
                  <Select>
                    <SelectTrigger>
                      <SelectValue placeholder="Tipo de zona turística" />
                    </SelectTrigger>
                    <SelectContent>
                      <SelectItem value="cultural">Cultural e histórica</SelectItem>
                      <SelectItem value="naturaleza">Naturaleza</SelectItem>
                      <SelectItem value="gastronomia">Gastronomía local</SelectItem>
                      <SelectItem value="playas">Playas y costas</SelectItem>
                    </SelectContent>
                  </Select>
                  <Button className="w-full">Buscar paseos</Button>
                </div>
                <p className="text-xs text-muted-foreground mt-4">6 paseos encontrados en Medellín</p>
              </div>
            </div>
          </Card>
        </div>
      </section>

      <section className="px-4 sm:px-6 lg:px-8 py-20">
        <div className="max-w-7xl mx-auto">
          <h2 className="text-4xl font-bold mb-12 text-center">Paseos destacados</h2>
          <div className="grid md:grid-cols-3 gap-6">
            {['Ruta cultural e histórica', 'Paseo por naturaleza', 'Tour gastronómico', 'Visita a playas', 'Sendero aventurero', 'Recorrido artístico'].map((paseo, i) => (
              <div key={i} className="bg-muted rounded-lg overflow-hidden hover:shadow-lg transition-shadow">
                <div className="h-40 bg-gradient-to-br from-gray-300 to-gray-400 dark:from-gray-700 dark:to-gray-800 flex items-center justify-center">
                  <MapPin size={32} className="text-muted-foreground" />
                </div>
                <div className="p-4">
                  <p className="font-semibold text-sm">{paseo}</p>
                  <p className="text-xs text-muted-foreground mt-1">Paseo popular</p>
                </div>
              </div>
            ))}
          </div>
        </div>
      </section>

      <section id="testimonios" className="px-4 sm:px-6 lg:px-8 py-20 bg-muted">
        <div className="max-w-7xl mx-auto">
          <h2 className="text-4xl font-bold mb-12 text-center">Lo que dicen</h2>
          <div className="grid md:grid-cols-3 gap-8">
            {testimonios.map((t, i) => (
              <Card key={i} className="p-6">
                <div className="flex items-center gap-3 mb-4">
                  <div className="w-10 h-10 rounded-full bg-accent flex items-center justify-center text-background font-semibold">
                    {t.autor[0]}
                  </div>
                  <div>
                    <p className="font-semibold text-sm">{t.autor}</p>
                    <p className="text-xs text-muted-foreground">{t.cargo}</p>
                  </div>
                </div>
                <p className="text-muted-foreground italic">"{t.texto}"</p>
                <div className="flex gap-1 mt-4">
                  {[...Array(5)].map((_, i) => (
                    <Star key={i} size={16} fill="currentColor" />
                  ))}
                </div>
              </Card>
            ))}
          </div>
        </div>
      </section>

      <section id="faq" className="px-4 sm:px-6 lg:px-8 py-20">
        <div className="max-w-4xl mx-auto">
          <h2 className="text-4xl font-bold mb-12 text-center">Preguntas frecuentes</h2>
          <Accordion type="single" collapsible>
            {faqs.map((faq, i) => (
              <AccordionItem key={i} value={`item-${i}`}>
                <AccordionTrigger>{faq.pregunta}</AccordionTrigger>
                <AccordionContent>{faq.respuesta}</AccordionContent>
              </AccordionItem>
            ))}
          </Accordion>
        </div>
      </section>

      <section id="descargar" className="px-4 sm:px-6 lg:px-8 py-20 bg-muted">
        <div className="max-w-7xl mx-auto">
          <h2 className="text-4xl font-bold mb-4 text-center">Descarga la app</h2>
          <p className="text-center text-muted-foreground mb-12 text-lg">Disponible en iOS y Android</p>

          <div className="grid md:grid-cols-2 gap-12 items-center mb-12">
            <div>
              <div className="space-y-4 mb-8">
                <div className="flex gap-3">
                  <Button size="lg" className="flex-1 gap-2">
                    <svg className="w-5 h-5" viewBox="0 0 24 24" fill="currentColor">
                      <path d="M17.05 13.5c-.91 0-1.64.75-1.64 1.67.02.92.73 1.67 1.64 1.67.9 0 1.64-.75 1.64-1.67-.01-.92-.74-1.67-1.64-1.67zm3.56-7.46c-.29-.3-.68-.46-1.1-.46-.41 0-.82.16-1.1.46l-.91.91c-.29.29-.29.77 0 1.06l.91.91c.29.3.68.46 1.1.46.41 0 .82-.16 1.1-.46l.91-.91c.29-.29.29-.77 0-1.06l-.91-.91zM12 4c-4.42 0-8 3.58-8 8s3.58 8 8 8 8-3.58 8-8-3.58-8-8-8zm5.64 13.67c-.92.92-2.19 1.43-3.51 1.43-1.33 0-2.59-.51-3.51-1.43-.92-.92-1.43-2.19-1.43-3.51 0-1.33.51-2.59 1.43-3.51.92-.92 2.19-1.43 3.51-1.43 1.33 0 2.59.51 3.51 1.43.92.92 1.43 2.19 1.43 3.51 0 1.33-.51 2.59-1.43 3.51z" />
                    </svg>
                    Descargar en App Store
                  </Button>
                </div>
                <div className="flex gap-3">
                  <Button size="lg" variant="outline" className="flex-1 gap-2 bg-transparent">
                    <svg className="w-5 h-5" viewBox="0 0 24 24" fill="currentColor">
                      <path d="M3 6.5C3 4.57 4.57 3 6.5 3h11C19.43 3 21 4.57 21 6.5v11c0 1.93-1.57 3.5-3.5 3.5h-11C4.57 21 3 19.43 3 17.5v-11zm9-2c-3.31 0-6 2.69-6 6s2.69 6 6 6 6-2.69 6-6-2.69-6-6-6zm0 10c-2.21 0-4-1.79-4-4s1.79-4 4-4 4 1.79 4 4-1.79 4-4 4z" />
                    </svg>
                    Descargar en Google Play
                  </Button>
                </div>
              </div>

              <div className="space-y-3 text-sm">
                <div className="flex gap-2 items-start">
                  <div className="w-5 h-5 rounded-full bg-accent flex items-center justify-center text-background text-xs font-bold flex-shrink-0 mt-0.5">✓</div>
                  <div>
                    <p className="font-semibold">Paseos guiados</p>
                    <p className="text-muted-foreground">Tours completos por zonas turísticas</p>
                  </div>
                </div>
                <div className="flex gap-2 items-start">
                  <div className="w-5 h-5 rounded-full bg-accent flex items-center justify-center text-background text-xs font-bold flex-shrink-0 mt-0.5">✓</div>
                  <div>
                    <p className="font-semibold">Información local</p>
                    <p className="text-muted-foreground">Horarios, precios y puntos de parada</p>
                  </div>
                </div>
                <div className="flex gap-2 items-start">
                  <div className="w-5 h-5 rounded-full bg-accent flex items-center justify-center text-background text-xs font-bold flex-shrink-0 mt-0.5">✓</div>
                  <div>
                    <p className="font-semibold">Reserva fácil</p>
                    <p className="text-muted-foreground">Guarda y reserva directamente</p>
                  </div>
                </div>
              </div>
            </div>

            <div className="flex items-center justify-center relative h-96">
              <div className="relative w-64 h-96 flex items-center justify-center">
                {appScreens.map((screen, idx) => (
                  <div
                    key={screen.id}
                    className={`absolute transition-all duration-500 transform ${
                      idx === currentSlide ? 'opacity-100 scale-100 z-10' : 'opacity-0 scale-95 z-0'
                    }`}
                  >
                    <div className="relative rounded-3xl overflow-hidden shadow-2xl border-8 border-black bg-black">
                      <Image
                        src={screen.image || "/placeholder.svg"}
                        alt={screen.title}
                        width={280}
                        height={560}
                        className="w-full h-full object-cover"
                        priority={idx === currentSlide}
                      />
                    </div>
                  </div>
                ))}

                <button
                  onClick={prevSlide}
                  className="absolute -left-16 top-1/2 -translate-y-1/2 p-2 rounded-full bg-background border border-border hover:bg-muted transition-colors z-20"
                  aria-label="Slide anterior"
                >
                  <ChevronLeft size={20} />
                </button>

                <button
                  onClick={nextSlide}
                  className="absolute -right-16 top-1/2 -translate-y-1/2 p-2 rounded-full bg-background border border-border hover:bg-muted transition-colors z-20"
                  aria-label="Slide siguiente"
                >
                  <ChevronRight size={20} />
                </button>
              </div>

              <div className="absolute bottom-0 flex gap-2">
                {appScreens.map((_, idx) => (
                  <button
                    key={idx}
                    onClick={() => setCurrentSlide(idx)}
                    className={`w-2 h-2 rounded-full transition-all ${
                      idx === currentSlide ? 'bg-accent w-8' : 'bg-border hover:bg-muted-foreground'
                    }`}
                    aria-label={`Ir a slide ${idx + 1}`}
                  />
                ))}
              </div>
            </div>
          </div>

          <div className="bg-background rounded-lg p-8 text-center border border-border">
            <p className="text-sm text-muted-foreground mb-4">O accede directo desde la web</p>
            <Link href="/login">
              <Button size="lg" variant="outline">
                Inicia sesión ahora
                <ArrowRight size={18} className="ml-2" />
              </Button>
            </Link>
          </div>
        </div>
      </section>

      <section className="px-4 sm:px-6 lg:px-8 py-20 bg-muted">
        <div className="max-w-2xl mx-auto text-center">
          <h2 className="text-3xl font-bold mb-4">Recibe novedades</h2>
          <p className="text-muted-foreground mb-8">Entérate primero de nuevas rutas y mejoras.</p>
          <form onSubmit={handleNewsletterSubmit} className="flex gap-2">
            <Input
              type="email"
              placeholder="tu@correo.com"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              required
              className="flex-1"
            />
            <Button type="submit">
              {emailSent ? 'Listo' : 'Suscribirse'}
            </Button>
          </form>
        </div>
      </section>

      <Footer />
    </div>
  )
}
