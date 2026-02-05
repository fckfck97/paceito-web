export default function Footer() {
  return (
          <footer className="px-4 sm:px-6 lg:px-8 py-12 border-t border-border">
        <div className="max-w-7xl mx-auto">
          <div className="grid md:grid-cols-4 gap-8 mb-8">
            <div>
              <p className="font-bold mb-4">Paceíto</p>
              <p className="text-sm text-muted-foreground">Rutas por Colombia, fácil y rápido.</p>
            </div>
            <div>
              <p className="font-semibold text-sm mb-4">App</p>
              <ul className="space-y-2 text-sm text-muted-foreground">
                <li><a href="#" className="hover:text-foreground">Descargar</a></li>
                <li><a href="#" className="hover:text-foreground">Ayuda</a></li>
              </ul>
            </div>
            <div>
              <p className="font-semibold text-sm mb-4">Legal</p>
              <ul className="space-y-2 text-sm text-muted-foreground">
                <li><a href="/terminos-condiciones" className="hover:text-foreground">Términos</a></li>
                <li><a href="/politicas-privacidad" className="hover:text-foreground">Privacidad</a></li>
                <li><a href="/eliminar-cuenta" className="hover:text-foreground">Eliminar cuenta</a></li>
              </ul>
            </div>
            <div>
              <p className="font-semibold text-sm mb-4">Contacto</p>
              <ul className="space-y-2 text-sm text-muted-foreground">
                <li><a href="mailto:contact@paceito.com.co">contact@paceito.com.co</a></li>
              </ul>
            </div>
          </div>
          <div className="border-t border-border pt-8 text-center text-sm text-muted-foreground">
            <p>&copy; 2026 Paceíto. Todos los derechos reservados.</p>
          </div>
        </div>
      </footer>
  );
}