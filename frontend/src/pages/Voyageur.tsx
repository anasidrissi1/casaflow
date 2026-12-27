import { api } from '../api/client'
import { EnConstruction } from '../components/EnConstruction'
import { useApi } from '../hooks/useApi'

/** Espace voyageur : alertes et signalements. Responsable : Salma. */
export function Voyageur() {
  const { donnees: alertes, erreur } = useApi(() => api.alertes())

  return (
    <section>
      <h1>Espace voyageur</h1>
      <h2>Alertes en cours</h2>
      {erreur && <p className="erreur">{erreur}</p>}
      {alertes?.length === 0 && <p>Aucune alerte en cours.</p>}
      {alertes?.map((a) => (
        <article key={a.id} className="alerte">
          <strong>{a.title}</strong>
          <p>{a.message}</p>
          <p className="discret">Alternative : {a.alternative}</p>
        </article>
      ))}
      <EnConstruction
        responsable="Salma"
        taches={[
          'Enregistrer mes trajets habituels',
          'N’afficher que les alertes qui touchent mes trajets',
          'Formulaire de signalement (api.signaler) : retard, incident, surcharge',
        ]}
      />
    </section>
  )
}
