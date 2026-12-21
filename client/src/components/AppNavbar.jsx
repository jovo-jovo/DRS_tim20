import { useState } from 'react'
import Container from 'react-bootstrap/Container'
import Nav from 'react-bootstrap/Nav'
import Navbar from 'react-bootstrap/Navbar'
import { Link, NavLink } from 'react-router-dom'

function AppNavbar() {
  // Na uskom ekranu je meni sklopljen; zatvara se kad se izabere link
  const [expanded, setExpanded] = useState(false)
  const close = () => setExpanded(false)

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
            <Nav.Link as={NavLink} to="/locations">
              Lokacije
            </Nav.Link>
          </Nav>
          <Nav onClick={close}>
            <Nav.Link as={NavLink} to="/login">
              Prijava
            </Nav.Link>
            <Nav.Link as={NavLink} to="/register">
              Registracija
            </Nav.Link>
          </Nav>
        </Navbar.Collapse>
      </Container>
    </Navbar>
  )
}

export default AppNavbar
