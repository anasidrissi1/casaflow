import { useNavigate } from 'react-router-dom'
import { CarteReseau } from '../components/CarteReseau'
import { RESEAU_PAR_DEFAUT } from '../config'

/** Page d'accueil : la carte du réseau. Responsable : Salma. */
export function Accueil() {
  const naviguer = useNavigate()
  return (
    <section className="page-carte">
      <h1>Réseau de Casablanca</h1>
      <p className="sous-titre">Tramway T1 à T4 et Busway BW1, BW2. Cliquez sur une station.</p>
      <CarteReseau
        reseau={RESEAU_PAR_DEFAUT}
        onStationClic={(stopId) => naviguer(`/stations/${stopId}`)}
      />
    </section>
  )
}
