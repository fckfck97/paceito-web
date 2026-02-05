import Footer from '@/components/navigation/footer'
import Navbar from '@/components/navigation/navbar'
import { Metadata } from 'next'
import Link from 'next/link'

export const metadata: Metadata = {
  title: 'Términos y Condiciones - Paceito',
  description: 'Términos y condiciones de uso de la plataforma Paceito.',
}

const definiciones = [
  ['Usuario/Cliente', 'Persona que crea una cuenta o utiliza Paceito.'],
  ['Proveedor de Rutas', 'Establecimiento que ofrece y gestiona rutas turísticas vía Paceito.'],
  ['Reserva', 'Solicitud de participación en una ruta realizada por el Usuario al Proveedor de Rutas.'],
  ['Plataforma', 'Sitio web y app móvil de Paceito.'],
  ['Servicios', 'Funcionalidades provistas por Paceito (exploración de rutas, reservas, pagos, soporte, etc.).'],
]

const usoPermitido = [
  'Consultar rutas, disponibilidad y precios.',
  'Realizar reservas y pagos de forma segura.',
  'Recibir actualizaciones de la reserva y soporte.',
]

const usoProhibido = [
  'Reservas fraudulentas o que perturben la operación.',
  'Acceder/interferir con sistemas o datos no autorizados.',
  'Publicar contenido ilegal, ofensivo o infractor.',
]

const pagos = [
  'Los precios, disponibilidad y tiempos dependen del Proveedor de Rutas.',
  'La reserva se confirma al ser aceptada; tiempos estimados.',
  'Pagos con proveedores certificados; pueden aplicar impuestos/tasas.',
  'Comprobantes/facturas según normativa aplicable.',
]

const cancelaciones = [
  'Dependen del Proveedor de Rutas y de la ley aplicable.',
  'Si el proveedor cancela, reembolso conforme al flujo del proveedor de pago.',
  'Compras en App Store/Google Play se rigen por sus políticas.',
]

const calificaciones = [
  'El contenido debe ser veraz, lícito y respetuoso.',
  'Concedes a Paceito licencia no exclusiva para usar/reproducir el contenido en la plataforma.',
  'Podemos moderar o retirar contenido que incumpla estos términos.',
]

const dispositivos = [
  'La app puede solicitar permisos (ubicación, cámara, notificaciones).',
  'Integramos proveedores (pagos, mensajería, hosting, analítica) con sus propios términos.',
]

const garantias = [
  'Servicio “tal cual” y “según disponibilidad”.',
  'No respondemos por la calidad/disponibilidad/entrega de los Proveedores de Rutas.',
  'La responsabilidad se limita al importe pagado en la transacción de la reclamación.',
]

export default function TerminosCondicionesPage() {
  const ultimaActualizacion = '5 de febrero de 2026'

  return (
    <div className="min-h-screen bg-background text-foreground">
      <Navbar />

      <main className="space-y-14">
        <section className="px-4 sm:px-6 lg:px-8 py-16">
          <div className="max-w-5xl mx-auto">
            <h1 className="text-4xl md:text-5xl font-bold mb-4">Términos y Condiciones de Uso</h1>
            <p className="text-lg text-muted-foreground mb-2">Acuerdo de Licencia de Usuario Final (EULA)</p>
            <p className="text-sm text-muted-foreground">Última actualización: {ultimaActualizacion}</p>
          </div>
        </section>

        <section className="px-4 sm:px-6 lg:px-8 py-12 bg-muted/50">
          <div className="max-w-5xl mx-auto space-y-4">
            <h2 className="text-2xl md:text-3xl font-semibold">1. Introducción</h2>
            <p className="text-foreground">
              Bienvenido a <strong>Paceito</strong>, una plataforma de <strong>Ovalcampus</strong> para explorar rutas turísticas,
              realizar reservas y pagar de forma segura a proveedores asociados. Al usar nuestro sitio web o aplicación móvil,
              usted acepta estos Términos y Condiciones de Uso y el <strong>EULA</strong>. Si no está de acuerdo, no utilice Paceito.
            </p>
          </div>
        </section>

        <section className="px-4 sm:px-6 lg:px-8 py-12">
          <div className="max-w-5xl mx-auto space-y-6">
            <h2 className="text-2xl md:text-3xl font-semibold">2. Definiciones</h2>
            <ul className="list-disc pl-5 space-y-2">
              {definiciones.map(([term, desc]) => (
                <li key={term}>
                  <strong>{term}:</strong> {desc}
                </li>
              ))}
            </ul>
          </div>
        </section>

        <section className="px-4 sm:px-6 lg:px-8 py-12 bg-muted/50">
          <div className="max-w-5xl mx-auto space-y-4">
            <h2 className="text-2xl md:text-3xl font-semibold">3. Registro y Seguridad de la Cuenta</h2>
            <ul className="list-disc pl-5 space-y-2">
              <li>Debe proporcionar información veraz y mantenerla actualizada.</li>
              <li>Usted es responsable de sus credenciales y actividad.</li>
              <li>Mayor de 18 años o autorización parental conforme a la ley.</li>
              <li>Podemos suspender o cerrar cuentas por incumplimientos o fraude.</li>
            </ul>
          </div>
        </section>

        <section className="px-4 sm:px-6 lg:px-8 py-12">
          <div className="max-w-5xl mx-auto space-y-6">
            <h2 className="text-2xl md:text-3xl font-semibold">4. Uso de la Plataforma</h2>
            <div className="grid md:grid-cols-2 gap-6">
              <div className="rounded-lg border border-border p-6 bg-background">
                <h3 className="text-lg font-semibold mb-3">4.1 Uso permitido</h3>
                <ul className="list-disc pl-5 space-y-2">
                  {usoPermitido.map((item) => (
                    <li key={item}>{item}</li>
                  ))}
                </ul>
              </div>
              <div className="rounded-lg border border-border p-6 bg-background">
                <h3 className="text-lg font-semibold mb-3">4.2 Uso prohibido</h3>
                <ul className="list-disc pl-5 space-y-2">
                  {usoProhibido.map((item) => (
                    <li key={item}>{item}</li>
                  ))}
                </ul>
              </div>
            </div>
          </div>
        </section>

        <section className="px-4 sm:px-6 lg:px-8 py-12 bg-muted/50">
          <div className="max-w-5xl mx-auto space-y-4">
            <h2 className="text-2xl md:text-3xl font-semibold">5. Pedidos, Precios y Pagos</h2>
            <ul className="list-disc pl-5 space-y-2">
              {pagos.map((item) => (
                <li key={item}>{item}</li>
              ))}
            </ul>
          </div>
        </section>

        <section className="px-4 sm:px-6 lg:px-8 py-12">
          <div className="max-w-5xl mx-auto space-y-4">
            <h2 className="text-2xl md:text-3xl font-semibold">6. Cancelaciones y Reembolsos</h2>
            <ul className="list-disc pl-5 space-y-2">
              {cancelaciones.map((item) => (
                <li key={item}>{item}</li>
              ))}
            </ul>
          </div>
        </section>

        <section className="px-4 sm:px-6 lg:px-8 py-12 bg-muted/50">
          <div className="max-w-5xl mx-auto space-y-4">
            <h2 className="text-2xl md:text-3xl font-semibold">7. Suscripciones y Compras Dentro de la App (IAP)</h2>
            <div className="space-y-4">
              <p>
                Si Paceito ofrece suscripciones o IAP, verás precios, beneficios y períodos antes del pago. Las suscripciones pueden
                ser <strong>auto-renovables</strong> a menos que se cancelen con 24h de antelación al final del período.
              </p>
              <p>
                Gestión o cancelación desde la tienda correspondiente. <strong>Restaurar compras</strong> estará disponible cuando aplique.
              </p>
              <p>
                Para iOS, también aplica el{' '}
                <a
                  href="https://www.apple.com/legal/internet-services/itunes/dev/stdeula/"
                  target="_blank"
                  rel="noreferrer"
                  className="underline"
                >
                  Apple Standard EULA
                </a>
                .
              </p>
              <p>
                <strong>Apple y Google no son parte</strong> de este contrato entre usted y Ovalcampus respecto de Paceito; no son responsables
                del soporte o mantenimiento del servicio.
              </p>
            </div>
          </div>
        </section>

        <section className="px-4 sm:px-6 lg:px-8 py-12">
          <div className="max-w-5xl mx-auto space-y-4">
            <h2 className="text-2xl md:text-3xl font-semibold">8. Calificaciones, Reseñas y Contenido del Usuario</h2>
            <ul className="list-disc pl-5 space-y-2">
              {calificaciones.map((item) => (
                <li key={item}>{item}</li>
              ))}
            </ul>
          </div>
        </section>

        <section className="px-4 sm:px-6 lg:px-8 py-12 bg-muted/50">
          <div className="max-w-5xl mx-auto space-y-4">
            <h2 className="text-2xl md:text-3xl font-semibold">9. Propiedad Intelectual y Licencia</h2>
            <p>
              Paceito, su software, marcas, diseños y contenidos son propiedad de Ovalcampus o sus licenciantes. Recibes una licencia
              limitada, personal, no exclusiva e intransferible para usar la app con el único fin de interactuar con Proveedores de Rutas
              conforme a estos términos.
            </p>
          </div>
        </section>

        <section className="px-4 sm:px-6 lg:px-8 py-12">
          <div className="max-w-5xl mx-auto space-y-4">
            <h2 className="text-2xl md:text-3xl font-semibold">10. Dispositivos, Permisos y Servicios de Terceros</h2>
            <ul className="list-disc pl-5 space-y-2">
              {dispositivos.map((item) => (
                <li key={item}>{item}</li>
              ))}
            </ul>
          </div>
        </section>

        <section className="px-4 sm:px-6 lg:px-8 py-12 bg-muted/50">
          <div className="max-w-5xl mx-auto space-y-4">
            <h2 className="text-2xl md:text-3xl font-semibold">11. Garantías y Limitación de Responsabilidad</h2>
            <ul className="list-disc pl-5 space-y-2">
              {garantias.map((item) => (
                <li key={item}>{item}</li>
              ))}
            </ul>
          </div>
        </section>

        <section className="px-4 sm:px-6 lg:px-8 py-12">
          <div className="max-w-5xl mx-auto space-y-4">
            <h2 className="text-2xl md:text-3xl font-semibold">12. Indemnidad</h2>
            <p>
              Usted acepta mantener indemne a Ovalcampus/Paceito frente a reclamaciones de terceros derivadas del uso indebido de la
              plataforma, incumplimientos de estos términos o violaciones de derechos de terceros.
            </p>
          </div>
        </section>

        <section className="px-4 sm:px-6 lg:px-8 py-12 bg-muted/50">
          <div className="max-w-5xl mx-auto space-y-4">
            <h2 className="text-2xl md:text-3xl font-semibold">13. Suspensión y Terminación</h2>
            <p>
              Podemos suspender o terminar el acceso por incumplimientos graves, fraude, riesgos de seguridad o requerimientos legales.
              Usted puede dejar de usar el servicio en cualquier momento.
            </p>
          </div>
        </section>

        <section className="px-4 sm:px-6 lg:px-8 py-12">
          <div className="max-w-5xl mx-auto space-y-4">
            <h2 className="text-2xl md:text-3xl font-semibold">14. Ley Aplicable y Resolución de Disputas</h2>
            <p>
              Estos términos se rigen por las leyes de <strong>Colombia</strong>. Las disputas se resolverán preferentemente por
              negociación; en su defecto, ante la jurisdicción competente.
            </p>
          </div>
        </section>

        <section className="px-4 sm:px-6 lg:px-8 py-12 bg-muted/50">
          <div className="max-w-5xl mx-auto space-y-4">
            <h2 className="text-2xl md:text-3xl font-semibold">15. Cambios a estos Términos/EULA</h2>
            <p>
              Podemos actualizar estos Términos/EULA por cambios de servicio o exigencias legales. Notificaremos cambios sustanciales en
              la app o por correo. Revisa la fecha de “Última actualización”.
            </p>
          </div>
        </section>

        <section className="px-4 sm:px-6 lg:px-8 py-12">
          <div className="max-w-5xl mx-auto space-y-4">
            <h2 className="text-2xl md:text-3xl font-semibold">16. Privacidad y Documentos Relacionados</h2>
            <p>
              El uso de la plataforma también se rige por nuestra{' '}
              <Link href="/politica-privacidad" className="underline">
                Política de Privacidad
              </Link>
              .
            </p>
            <p>
              Para iOS, consulta el{' '}
              <a
                href="https://www.apple.com/legal/internet-services/itunes/dev/stdeula/"
                target="_blank"
                rel="noreferrer"
                className="underline"
              >
                Apple Standard EULA
              </a>
              .
            </p>
          </div>
        </section>

        <section className="px-4 sm:px-6 lg:px-8 py-16 bg-muted/50">
          <div className="max-w-5xl mx-auto space-y-4">
            <h2 className="text-2xl md:text-3xl font-semibold">17. Contacto</h2>
            <div className="grid md:grid-cols-2 gap-6">
              <div className="rounded-lg border border-border p-6 bg-background">
                <p className="font-semibold mb-2">Email Legal</p>
                <a href="mailto:legal@paceito.com.co" className="underline">
                  legal@paceito.com.co
                </a>
              </div>
              <div className="rounded-lg border border-border p-6 bg-background">
                <p className="font-semibold mb-2">Dirección (Ovalcampus USA)</p>
                <p className="text-muted-foreground">
                  1129 N Saint Lucas St
                  <br />
                  Allentown, PA 18104
                  <br />
                  Estados Unidos
                </p>
              </div>
            </div>
          </div>
        </section>
      </main>

      <Footer />
    </div>
  )
}
