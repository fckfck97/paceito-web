// components/DownloadApp.tsx
import Image from "next/image";
import { FaApple, FaGooglePlay } from "react-icons/fa";

export default function DownloadApp() {
  return (
    <section id="descargar-app" className="py-20 bg-background">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        {/* Título */}
        <div>
          <div className="bg-chart-5 border-4 border-border shadow-brutal-colored p-4 inline-block mb-12">
            <h2 className="text-4xl md:text-5xl font-bold text-main-foreground">
              DESCARGA LA APP
            </h2>
          </div>
        </div>

        {/* Fila superior: Descarga + Mockup (lado a lado) */}
        <div className="grid md:grid-cols-2 gap-8 items-start">
          {/* Texto + botones (compacto, sin estirar) */}
          <div className="lg:col-span-1">
            <div className="bg-black text-white border-4 border-border shadow-brutal-xl p-8">
              <div className="space-y-4">
                <h3 className="text-2xl font-bold">Compra y vende en Paceito</h3>
                <p className="text-white/90 font-medium">
                  Descubre moda de segunda mano, publica tus prendas y cobra con
                  seguridad. Todo desde tu celular.
                </p>
              </div>

              {/* Botones de tiendas (con íconos, manteniendo tus clases) */}
              <div className="mt-8 grid sm:grid-cols-2 gap-4">
                <a
                  href="https://play.google.com/store/apps/details?id=tu.paquete" // TODO: reemplaza
                  target="_blank"
                  rel="noreferrer"
                  className="group bg-white text-black border-4 border-border shadow-brutal hover:shadow-brutal-lg transition-all flex items-center justify-center gap-3 px-6 py-3 font-bold"
                  aria-label="Descargar en Google Play"
                >
                  <span className="shrink-0 leading-none text-2xl md:text-3xl">
                    <FaGooglePlay />
                  </span>
                  <span>Google Play</span>
                </a>

                <a
                  href="https://apps.apple.com/app/idXXXXXXXXX" // TODO: reemplaza
                  target="_blank"
                  rel="noreferrer"
                  className="group bg-white text-black border-4 border-border shadow-brutal hover:shadow-brutal-lg transition-all flex items-center justify-center gap-3 px-6 py-3 font-bold"
                  aria-label="Descargar en App Store"
                >
                  <span className="shrink-0 leading-none text-2xl md:text-3xl">
                    <FaApple />
                  </span>
                  <span>App Store</span>
                </a>
              </div>

              {/* Aviso pequeño */}
              <p className="mt-6 text-sm text-white/70">
                ¿No encuentras tu tienda? Próximamente en más regiones.
              </p>
            </div>
          </div>

          {/* Mockup (sin QR) */}
          <div className="bg-secondary-background border-4 border-border shadow-brutal-xl p-6 flex items-center justify-center">
            <Image
              src="/img/movil.png"
              alt="Vista previa de la app Paceito"
              width={260}
              height={520}
              className="border-2 border-border rounded-2xl"
            />
          </div>
        </div>

        {/* Fila inferior: beneficios (ocupan todo el ancho) */}
        <div className="mt-12 grid md:grid-cols-3 gap-6">
          {[
            { title: "Publica rápido", desc: "Sube fotos, pon precio y listo." },
            { title: "Compra segura", desc: "Chatea y paga con confianza." },
            { title: "Cobra al entregar", desc: "Confirmamos y liberamos tu pago." },
          ].map((b, i) => (
            <div key={i} className="bg-black text-white border-4 border-border shadow-brutal p-6">
              <h5 className="text-lg font-bold mb-2">{b.title}</h5>
              <p className="text-white/90 font-medium">{b.desc}</p>
            </div>
          ))}
        </div>
      </div>
    </section>
  );
}
