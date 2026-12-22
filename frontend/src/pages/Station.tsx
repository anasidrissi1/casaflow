import { useParams } from 'react-router-dom'
import { api } from '../api/client'
import { EnConstruction } from '../components/EnConstruction'
import { RESEAU_PAR_DEFAUT } from '../config'
import { useApi } from '../hooks/useApi'

/** Fiche station : prochains passages. Responsable : Salma. */
export function Station() {
  const { stopId = '' } = useParams()
  const { donnees, erreur, chargement } = useApi(
    () => api.prochainsPassages(RESEAU_PAR_DEFAUT, stopId),
    [stopId],
  )

  if (chargement) return <p>Chargement…</p>
  if (erreur) return <p className="erreur">{erreur}</p>
  if (!donnees) return null

  return (
    <section>
      <h1>{donnees.stop_name}</h1>
      <h2>Prochains passages</h2>
      <table className="tableau">
        <thead>
          <tr>
            <th>Ligne</th>
            <th>Direction</th>
            <th>Heure</th>
            <th>Dans</th>
          </tr>
        </thead>
        <tbody>
          {donnees.departures.map((d) => (
            <tr key={`${d.route_id}-${d.direction_id}-${d.time}`}>
              <td>
                <span className="badge">{d.route_short_name}</span>
              </td>
              <td>{d.headsign}</td>
              <td>{d.time}</td>
              <td>{d.in_minutes} min</td>
            </tr>
          ))}
        </tbody>
      </table>
      <EnConstruction
        responsable="Salma"
        taches={['Bouton « Ajouter aux favoris »', 'Rafraîchir automatiquement chaque minute', 'Alertes en cours sur cette station']}
      />
    </section>
  )
}
