import { NavLink, Outlet } from 'react-router-dom'

const LIENS = [
  { vers: '/', texte: 'Carte' },
  { vers: '/recherche', texte: 'Recherche' },
  { vers: '/lignes', texte: 'Lignes' },
  { vers: '/favoris', texte: 'Favoris' },
  { vers: '/tableau-de-bord', texte: 'Tableau de bord' },
  { vers: '/voyageur', texte: 'Espace voyageur' },
  { vers: '/operateur', texte: 'Espace opérateur' },
]

export function Layout() {
  return (
    <div className="app">
      <nav className="menu">
        <div className="logo">CasaFlow</div>
        {LIENS.map((l) => (
          <NavLink key={l.vers} to={l.vers} end={l.vers === '/'}>
            {l.texte}
          </NavLink>
        ))}
      </nav>
      <main className="contenu">
        <Outlet />
      </main>
    </div>
  )
}
