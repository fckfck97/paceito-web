import Footer from '@/components/navigation/footer'
import Navbar from '@/components/navigation/navbar'
import { Metadata } from 'next'

export const metadata: Metadata = {
  title: 'Política de Privacidad - Paceito',
  description: 'Política de privacidad y tratamiento de datos personales de Paceito.',
}

const recopilamosCuenta = [
  'Nombre, correo electrónico, número de teléfono.',
  'Foto de perfil y preferencias.',
  'Dirección de entrega para reservas.',
]

const recopilamosReservas = [
  'Detalles de rutas reservadas, horarios y participantes.',
  'Mensajes o chats con guías o soporte.',
  'Reservas, pagos y confirmaciones de asistencia.',
  'Pagos (no almacenamos números completos de tarjeta).',
]

const recopilamosTecnicos = [
  'IP, dispositivo o navegador, sistema operativo, identificadores de app.',
  'Métricas de rendimiento, eventos, fallos y seguridad.',
]

const recopilamosUbicacion = [
  'Ubicación aproximada para rutas disponibles (con tu consentimiento).',
  'Dirección de entrega o punto de encuentro para reservas.',
]

const finalidadesPrincipales = [
  'Crear o administrar tu cuenta.',
  'Descubrir y gestionar reservas de rutas turísticas.',
  'Procesar pagos de forma segura y confirmar asistencia.',
  'Brindar soporte, resolver incidencias y moderar contenidos.',
  'Prevenir fraude y seguridad de la plataforma.',
]

const finalidadesAdicionales = [
  'Recomendaciones personalizadas (rutas, destinos, intereses).',
  'Análisis de uso para mejorar experiencia y rendimiento.',
  'Marketing con tu consentimiento (opt-in) y posibilidad de retiro (opt-out).',
]

const basesLegales = [
  'Ejecución de contrato: reservas y pagos.',
  'Consentimiento: ubicación, marketing, cookies no esenciales.',
  'Interés legítimo: seguridad, antifraude, mejoras del servicio.',
  'Obligación legal: contable, fiscal y atención de autoridades.',
]

const cookies = [
  'Usamos cookies esenciales, de rendimiento y de preferencias.',
  'Las de marketing solo con tu consentimiento.',
  'Puedes gestionarlas en tu navegador y, cuando aplique, en nuestro banner.',
]

const comparticion = [
  'Pagos y logística: cobros y coordinación de rutas.',
  'Nube, analítica, mensajería: hosting, métricas, notificaciones.',
  'Autoridades: cumplimiento legal y protección de derechos.',
]

const seguridad = [
  'TLS en tránsito; buenas prácticas de almacenamiento.',
  'Controles de acceso, minimización y auditoría.',
  'Monitoreo y pruebas periódicas.',
]

const retencion = [
  'Cuenta: mientras esté activa o hasta su eliminación.',
  'Reservas/facturación: hasta 7 años (obligaciones legales).',
  'Registros técnicos: hasta 12 meses.',
  'Marketing: hasta revocar consentimiento.',
]

const controlComunicaciones = [
  'Desactiva emails promocionales desde el enlace del mensaje.',
  'Gestiona notificaciones push en el dispositivo y la app.',
  'Los avisos transaccionales pueden continuar enviándose.',
]

export default function PoliticaPrivacidadGreenClosetPage() {
  const ultimaActualizacion = '5 de febrero de 2026'

  return (
    <div className="min-h-screen bg-background text-foreground">
      <Navbar />

      <main className="space-y-14">
        <section className="px-4 sm:px-6 lg:px-8 py-16">
          <div className="max-w-5xl mx-auto">
            <h1 className="text-4xl md:text-5xl font-bold mb-4">Política de Privacidad — Paceito</h1>
            <p className="text-lg text-muted-foreground">Tu privacidad es esencial para nosotros.</p>
            <p className="text-sm text-muted-foreground mt-4">Última actualización: {ultimaActualizacion}</p>
          </div>
        </section>

        <section className="px-4 sm:px-6 lg:px-8 py-12 bg-muted/50">
          <div className="max-w-5xl mx-auto space-y-4">
            <h2 className="text-2xl md:text-3xl font-semibold">Intro</h2>
            <p>
              <strong>Paceito</strong> es una plataforma para reservar rutas turísticas dentro de municipios en Colombia, inicialmente en
              Barranquilla. Esta Política explica cómo recopilamos, usamos, compartimos, almacenamos y protegemos tus datos.
            </p>
            <p>
              Operamos inicialmente en Colombia y cumplimos la <strong>Ley 1581 de 2012</strong> y el régimen de <strong>Habeas Data</strong>.
              Cuando corresponda, aplicamos principios del <strong>GDPR</strong> (UE) y <strong>CCPA</strong> (California).
            </p>
          </div>
        </section>

        <section className="px-4 sm:px-6 lg:px-8 py-12">
          <div className="max-w-5xl mx-auto space-y-4">
            <h2 className="text-2xl md:text-3xl font-semibold">1. Responsable del Tratamiento</h2>
            <div className="space-y-2">
              <p>
                <strong>Ovalcampus / Paceito</strong>
                <br />
                <span className="text-muted-foreground">1129 N Saint Lucas St, Allentown, PA 18104, Estados Unidos</span>
              </p>
              <p>
                <strong>Contacto:</strong>{' '}
                <a href="mailto:contact@paceito.com.co" className="underline">
                  contact@paceito.com.co
                </a>
              </p>
            </div>
          </div>
        </section>

        <section className="px-4 sm:px-6 lg:px-8 py-12 bg-muted/50">
          <div className="max-w-5xl mx-auto space-y-8">
            <h2 className="text-2xl md:text-3xl font-semibold">2. Información que Recopilamos</h2>
            <div className="grid md:grid-cols-2 gap-6">
              <div className="rounded-lg border border-border p-6 bg-background">
                <h3 className="text-lg font-semibold mb-3">2.1 Cuenta y perfil</h3>
                <ul className="list-disc pl-5 space-y-2">
                  {recopilamosCuenta.map((item) => (
                    <li key={item}>{item}</li>
                  ))}
                </ul>
              </div>
              <div className="rounded-lg border border-border p-6 bg-background">
                <h3 className="text-lg font-semibold mb-3">2.2 Reservas y transacciones</h3>
                <ul className="list-disc pl-5 space-y-2">
                  {recopilamosReservas.map((item) => (
                    <li key={item}>{item}</li>
                  ))}
                </ul>
              </div>
              <div className="rounded-lg border border-border p-6 bg-background">
                <h3 className="text-lg font-semibold mb-3">2.3 Datos técnicos y de uso</h3>
                <ul className="list-disc pl-5 space-y-2">
                  {recopilamosTecnicos.map((item) => (
                    <li key={item}>{item}</li>
                  ))}
                </ul>
              </div>
              <div className="rounded-lg border border-border p-6 bg-background">
                <h3 className="text-lg font-semibold mb-3">2.4 Ubicación</h3>
                <ul className="list-disc pl-5 space-y-2">
                  {recopilamosUbicacion.map((item) => (
                    <li key={item}>{item}</li>
                  ))}
                </ul>
              </div>
              <div className="md:col-span-2 rounded-lg border border-border p-6 bg-background">
                <h3 className="text-lg font-semibold mb-2">2.5 Moderación y confianza</h3>
                <p className="text-muted-foreground">
                  Verificación de rutas, evaluación de reportes y reglas automatizadas o manuales para prevenir fraude en reservas.
                </p>
              </div>
            </div>
          </div>
        </section>

        <section className="px-4 sm:px-6 lg:px-8 py-12">
          <div className="max-w-5xl mx-auto space-y-8">
            <h2 className="text-2xl md:text-3xl font-semibold">3. Finalidades del Tratamiento</h2>
            <div className="grid md:grid-cols-2 gap-6">
              <div className="rounded-lg border border-border p-6 bg-background">
                <h3 className="text-lg font-semibold mb-3">3.1 Principales</h3>
                <ul className="list-disc pl-5 space-y-2">
                  {finalidadesPrincipales.map((item) => (
                    <li key={item}>{item}</li>
                  ))}
                </ul>
              </div>
              <div className="rounded-lg border border-border p-6 bg-background">
                <h3 className="text-lg font-semibold mb-3">3.2 Adicionales</h3>
                <ul className="list-disc pl-5 space-y-2">
                  {finalidadesAdicionales.map((item) => (
                    <li key={item}>{item}</li>
                  ))}
                </ul>
              </div>
            </div>
          </div>
        </section>

        <section className="px-4 sm:px-6 lg:px-8 py-12 bg-muted/50">
          <div className="max-w-5xl mx-auto space-y-4">
            <h2 className="text-2xl md:text-3xl font-semibold">4. Bases Legales / Fundamentos</h2>
            <ul className="list-disc pl-5 space-y-2">
              {basesLegales.map((item) => (
                <li key={item}>{item}</li>
              ))}
            </ul>
          </div>
        </section>

        <section className="px-4 sm:px-6 lg:px-8 py-12">
          <div className="max-w-5xl mx-auto space-y-4">
            <h2 className="text-2xl md:text-3xl font-semibold">5. Cookies y Tecnologías Similares</h2>
            <ul className="list-disc pl-5 space-y-2">
              {cookies.map((item) => (
                <li key={item}>{item}</li>
              ))}
            </ul>
          </div>
        </section>

        <section className="px-4 sm:px-6 lg:px-8 py-12 bg-muted/50">
          <div className="max-w-5xl mx-auto space-y-4">
            <h2 className="text-2xl md:text-3xl font-semibold">6. Compartición de Información</h2>
            <ul className="list-disc pl-5 space-y-2">
              {comparticion.map((item) => (
                <li key={item}>{item}</li>
              ))}
            </ul>
          </div>
        </section>

        <section className="px-4 sm:px-6 lg:px-8 py-12">
          <div className="max-w-5xl mx-auto space-y-4">
            <h2 className="text-2xl md:text-3xl font-semibold">7. Seguridad de la Información</h2>
            <ul className="list-disc pl-5 space-y-2">
              {seguridad.map((item) => (
                <li key={item}>{item}</li>
              ))}
            </ul>
          </div>
        </section>

        <section className="px-4 sm:px-6 lg:px-8 py-12 bg-muted/50">
          <div className="max-w-5xl mx-auto space-y-4">
            <h2 className="text-2xl md:text-3xl font-semibold">8. Retención de Datos</h2>
            <ul className="list-disc pl-5 space-y-2">
              {retencion.map((item) => (
                <li key={item}>{item}</li>
              ))}
            </ul>
          </div>
        </section>

        <section className="px-4 sm:px-6 lg:px-8 py-12">
          <div className="max-w-5xl mx-auto space-y-4">
            <h2 className="text-2xl md:text-3xl font-semibold">9. Transferencias Internacionales</h2>
            <p>
              Posibles transferencias a otros países (p. ej., EE. UU.) con salvaguardas adecuadas (SCC u otras medidas).
            </p>
          </div>
        </section>

        <section className="px-4 sm:px-6 lg:px-8 py-12 bg-muted/50">
          <div className="max-w-5xl mx-auto space-y-4">
            <h2 className="text-2xl md:text-3xl font-semibold">10. Menores de Edad</h2>
            <p>
              No dirigida a menores de 18 años. Eliminaremos datos y cerraremos cuentas asociadas si se detectan.
            </p>
          </div>
        </section>

        <section className="px-4 sm:px-6 lg:px-8 py-12">
          <div className="max-w-5xl mx-auto space-y-4">
            <h2 className="text-2xl md:text-3xl font-semibold">11. Tus Derechos</h2>
            <p>
              Acceso, actualización, rectificación, supresión; oposición o limitación; portabilidad; retiro del consentimiento.
            </p>
            <p>
              Escríbenos a{' '}
              <a href="mailto:contact@paceito.com.co" className="underline">
                contact@paceito.com.co
              </a>
              . Responderemos dentro de los plazos legales aplicables.
            </p>
          </div>
        </section>

        <section className="px-4 sm:px-6 lg:px-8 py-12 bg-muted/50">
          <div className="max-w-5xl mx-auto space-y-4">
            <h2 className="text-2xl md:text-3xl font-semibold">12. Control de Comunicaciones</h2>
            <ul className="list-disc pl-5 space-y-2">
              {controlComunicaciones.map((item) => (
                <li key={item}>{item}</li>
              ))}
            </ul>
          </div>
        </section>

        <section className="px-4 sm:px-6 lg:px-8 py-12">
          <div className="max-w-5xl mx-auto space-y-4">
            <h2 className="text-2xl md:text-3xl font-semibold">13. Cambios a Esta Política</h2>
            <p>
              Avisaremos cambios significativos en la app o por correo. Revisa la fecha de “Última actualización”.
            </p>
          </div>
        </section>

        <section className="px-4 sm:px-6 lg:px-8 py-16 bg-muted/50">
          <div className="max-w-5xl mx-auto space-y-4">
            <p>
              Al usar Paceito confirmas que leíste y aceptas esta Política de Privacidad. Para ver Términos y Condiciones,
              visita su sección.
            </p>
            <p className="text-sm text-muted-foreground">
              Usuarios Apple: revisa también los{' '}
              <a
                href="https://www.apple.com/legal/internet-services/itunes/dev/stdeula/"
                target="_blank"
                rel="noopener noreferrer"
                className="underline"
              >
                Términos de Servicio de Apple
              </a>
              .
            </p>
          </div>
        </section>
      </main>

      <Footer />
    </div>
  )
}
