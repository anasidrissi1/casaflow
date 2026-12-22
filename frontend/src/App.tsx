import { Route, Routes } from 'react-router-dom'
import { Layout } from './components/Layout'
import { Accueil } from './pages/Accueil'
import { Favoris } from './pages/Favoris'
import { Lignes } from './pages/Lignes'
import { Operateur } from './pages/Operateur'
import { Recherche } from './pages/Recherche'
import { Station } from './pages/Station'
import { TableauDeBord } from './pages/TableauDeBord'
import { Voyageur } from './pages/Voyageur'

export function App() {
  return (
    <Routes>
      <Route element={<Layout />}>
        <Route index element={<Accueil />} />
        <Route path="recherche" element={<Recherche />} />
        <Route path="stations/:stopId" element={<Station />} />
        <Route path="lignes" element={<Lignes />} />
        <Route path="favoris" element={<Favoris />} />
        <Route path="tableau-de-bord" element={<TableauDeBord />} />
        <Route path="voyageur" element={<Voyageur />} />
        <Route path="operateur" element={<Operateur />} />
        <Route path="*" element={<p>Page introuvable.</p>} />
      </Route>
    </Routes>
  )
}
