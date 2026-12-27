import { useState } from 'react'
import { Link } from 'react-router-dom'
import { api } from '../api/client'
import type { Alert, SimulationResult, Strategy } from '../api/types'
import { CarteReseau } from './CarteReseau'

const nombre = (n: number) => n.toLocaleString('fr-FR')

/**
 * Tableau comparatif des stratégies. L'opérateur choisit (la recommandation est
 * seulement présélectionnée), puis valide : l'alerte voyageurs est alors publiée.
 */
export function ComparaisonStrategies({ simulation }: { simulation: SimulationResult }) {
  const [choix, setChoix] = useState<Strategy>(simulation.recommended)
  const [alerte, setAlerte] = useState<Alert | null>(null)
  const [enCours, setEnCours] = useState(false)
  const [erreur, setErreur] = useState<string | null>(null)

  const { request: demande, stop_names: noms } = simulation
  const nom = (stopId: string) => noms[stopId] ?? stopId
  const saturees = simulation.results.find((r) => r.strategy === choix)?.saturated_stops

  async function valider() {
    setEnCours(true)
    setErreur(null)
    try {
      setAlerte(await api.validerPlan(simulation.scenario_id, choix))
    } catch (e) {
      setErreur((e as Error).message)
    } finally {
      setEnCours(false)
    }
  }

  return (
    <div className="comparaison">
      <h2>Comparaison des stratégies</h2>
      <p className="sous-titre">
        {demande.route_id}, de {nom(demande.from_stop_id)} à {nom(demande.to_stop_id)}, entre{' '}
        {demande.start} et {demande.end}
      </p>
      {simulation.is_example && (
        <p className="avertissement">
          Chiffres d’exemple : le moteur de simulation n’est pas encore branché.
        </p>
      )}
      <div className="defilement">
        <table className="tableau">
          <thead>
            <tr>
              <th>Stratégie</th>
              <th>Temps perdu moyen</th>
              <th>Trajets touchés</th>
              <th>Charge maximale</th>
              <th>Stations saturées</th>
            </tr>
          </thead>
          <tbody>
            {simulation.results.map((r) => (
              <tr key={r.strategy} className={r.strategy === choix ? 'choisie' : undefined}>
                <td>
                  <label>
                    <input
                      type="radio"
                      name={`strategie-${simulation.scenario_id}`}
                      checked={r.strategy === choix}
                      onChange={() => setChoix(r.strategy)}
                      disabled={alerte !== null || enCours}
                    />{' '}
                    <strong>{r.strategy}</strong> {r.label}
                  </label>
                  {r.strategy === simulation.recommended && (
                    <span className="recommandee">Recommandée</span>
                  )}
                </td>
                <td>{nombre(r.extra_minutes_avg)} min</td>
                <td>{nombre(r.affected_trips)}</td>
                <td className={r.max_load_ratio > 1 ? 'erreur' : undefined}>
                  {Math.round(r.max_load_ratio * 100)} %
                </td>
                <td>{r.saturated_stops.map(nom).join(', ') || 'Aucune'}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      {erreur && <p className="erreur">{erreur}</p>}
      {alerte ? (
        <div className="plan" role="status">
          <span>
            Plan {choix} validé. Alerte publiée : « {alerte.title} ».{' '}
            <Link to="/voyageur">Voir l’espace voyageur</Link>
          </span>
        </div>
      ) : (
        <button onClick={valider} disabled={enCours}>
          Valider le plan {choix}
        </button>
      )}
      <h2>Saturation avec la stratégie {choix}</h2>
      <p className="legende">
        <span className="point-touchee" /> Station touchée par la perturbation
        <span className="point-saturee" /> Station saturée ({saturees?.length ?? 0})
      </p>
      <CarteReseau
        reseau={demande.network_id}
        touchees={simulation.affected_stops}
        saturees={saturees}
      />
    </div>
  )
}
