import { api } from '../api/client'
import { EnConstruction } from '../components/EnConstruction'
import { RESEAU_PAR_DEFAUT } from '../config'
import { useApi } from '../hooks/useApi'

/** Liste des lignes et horaires. Responsable : Salma. */
export function Lignes() {
  const { donnees: lignes, erreur } = useApi(() => api.lignes(RESEAU_PAR_DEFAUT))

  return (
    <section>
      <h1>Lignes</h1>
      {erreur && <p className="erreur">{erreur}</p>}
      <ul className="liste">
        {lignes?.map((l) => (
          <li key={l.route_id}>
            <span className="badge" style={{ background: l.color }}>
              {l.short_name}
            </span>
            {l.long_name}
            <span className="discret">{l.mode === 'tram' ? 'Tramway' : 'Busway'}</span>
          </li>
        ))}
      </ul>
      <EnConstruction
        responsable="Salma"
        taches={[
          'Page détail d’une ligne : arrêts dans l’ordre (api.horaires)',
          'Intervalles de passage par tranche horaire',
          'Choix du sens et du type de jour',
        ]}
      />
    </section>
  )
}
