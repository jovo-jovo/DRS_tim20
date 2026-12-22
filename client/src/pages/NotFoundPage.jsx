import { Link } from 'react-router-dom'

function NotFoundPage() {
  return (
    <>
      <h1>Stranica nije pronađena</h1>
      <p>
        <Link to="/locations">Nazad na lokacije</Link>
      </p>
    </>
  )
}

export default NotFoundPage
