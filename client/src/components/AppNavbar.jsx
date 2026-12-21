import { useState } from 'react'
import Button from 'react-bootstrap/Button'
import Container from 'react-bootstrap/Container'
import Nav from 'react-bootstrap/Nav'
import Navbar from 'react-bootstrap/Navbar'
import { Link, NavLink } from 'react-router-dom'
import { useAuth } from '../context/useAuth'
import { ROLE_ADMIN, ROLE_AUTHOR, ROLE_FISHER } from '../utils/roles'

// Linkovi sa leve strane. Bez roles ih vide svi, sa roles samo te uloge.
const LINKS = [
  { to: '/locations', label: 'Lokacije', end: true },
  { to: '/locations/new', label: 'Nova lokacija', roles: [ROLE_AUTHOR] },
  { to: '/my-catches', label: 'Moji ulovi', roles: [ROLE_FISHER, ROLE_AUTHOR] },
  { to: '/admin', label: 'Administracija', roles: [ROLE_ADMIN] },
]

function AppNavbar() {
  const { user, loading, logout } = useAuth()

  // Na uskom ekranu je meni sklopljen; zatvara se kad se izabere link
  const [expanded, setExpanded] = useState(false)
  const close = () => setExpanded(false)

  const links = LINKS.filter((link) => !link.roles || link.roles.includes(user?.role))

  // as={NavLink}: izgled daje Bootstrap, a prelazak na stranicu React Router
  // (bez ponovnog učitavanja). NavLink sam označava link otvorene stranice.
  return (
    <Navbar bg="dark" data-bs-theme="dark" expand="md" expanded={expanded} onToggle={setExpanded}>
      <Container>
        <Navbar.Brand as={Link} to="/locations" onClick={close}>
          Ribolovne lokacije
        </Navbar.Brand>
        <Navbar.Toggle aria-controls="glavni-meni" />
        <Navbar.Collapse id="glavni-meni">
          <Nav className="me-auto" onClick={close}>
            {links.map(({ to, label, end }) => (
              // end: link je označen samo na tačno toj adresi, a ne i na podstranicama
              <Nav.Link key={to} as={NavLink} to={to} end={end}>
                {label}
              </Nav.Link>
            ))}
          </Nav>

          {/* Dok se token proverava ne znamo šta da prikažemo, pa je desna strana prazna */}
          {!loading && (
            <Nav className="align-items-md-center" onClick={close}>
              {user ? (
                <>
                  <Nav.Link as={NavLink} to="/profile">
                    {user.first_name} {user.last_name}
                  </Nav.Link>
                  <Button variant="outline-light" size="sm" onClick={logout}>
                    Odjava
                  </Button>
                </>
              ) : (
                <>
                  <Nav.Link as={NavLink} to="/login">
                    Prijava
                  </Nav.Link>
                  <Nav.Link as={NavLink} to="/register">
                    Registracija
                  </Nav.Link>
                </>
              )}
            </Nav>
          )}
        </Navbar.Collapse>
      </Container>
    </Navbar>
  )
}

export default AppNavbar
