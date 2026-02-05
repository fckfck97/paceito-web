'use client'

import { useState } from 'react'
import Link from 'next/link'
import { Button } from '@/components/ui/button'
import { Menu, X } from 'lucide-react'

export default function Navbar() {
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false)
  return (
          <nav className="sticky top-0 z-50 border-b border-border bg-background/95 backdrop-blur supports-[backdrop-filter]:bg-background/60">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center h-16">
            <Link href="/" className="text-2xl font-bold">
              <span className="bg-gradient-to-r from-black to-gray-600 dark:from-white dark:to-gray-300 bg-clip-text text-transparent">Paceíto</span>
            </Link>

            <div className="hidden md:flex items-center gap-8">
              <a href="#beneficios" className="text-sm font-medium hover:text-muted-foreground transition-colors">
                Beneficios
              </a>
              <a href="#como-funciona" className="text-sm font-medium hover:text-muted-foreground transition-colors">
                Cómo funciona
              </a>
              <a href="#cobertura" className="text-sm font-medium hover:text-muted-foreground transition-colors">
                Cobertura
              </a>
              <a href="#testimonios" className="text-sm font-medium hover:text-muted-foreground transition-colors">
                Testimonios
              </a>
              <a href="#faq" className="text-sm font-medium hover:text-muted-foreground transition-colors">
                FAQ
              </a>
              <a href="#descargar" className="text-sm font-medium hover:text-muted-foreground transition-colors">
                Descargar
              </a>
            </div>

            <div className="flex items-center gap-4">


              <Link href="#descargar">
                <Button size="sm">
                  Descargar app
                </Button>
              </Link>

              <button
                onClick={() => setMobileMenuOpen(!mobileMenuOpen)}
                className="md:hidden p-2"
              >
                {mobileMenuOpen ? <X size={20} /> : <Menu size={20} />}
              </button>
            </div>
          </div>

          {mobileMenuOpen && (
            <div className="md:hidden pb-4 space-y-2">
              <a href="#beneficios" className="block text-sm py-2 hover:text-muted-foreground">
                Beneficios
              </a>
              <a href="#como-funciona" className="block text-sm py-2 hover:text-muted-foreground">
                Cómo funciona
              </a>
              <a href="#cobertura" className="block text-sm py-2 hover:text-muted-foreground">
                Cobertura
              </a>
              <a href="#testimonios" className="block text-sm py-2 hover:text-muted-foreground">
                Testimonios
              </a>
              <a href="#faq" className="block text-sm py-2 hover:text-muted-foreground">
                FAQ
              </a>
              <a href="#descargar" className="block text-sm py-2 hover:text-muted-foreground">
                Descargar
              </a>
            </div>
          )}
        </div>
      </nav>
  );
}
