import Container from 'react-bootstrap/Container'
import { Outlet } from 'react-router-dom'
import AppNavbar from './AppNavbar'

/** Zajednički okvir svih stranica. Na mestu <Outlet /> crta se otvorena stranica. */
function Layout() {
  return (
    <>
      <AppNavbar />
      <Container as="main" className="py-4">
        <Outlet />
      </Container>
    </>
  )
}

export default Layout
