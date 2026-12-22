import { useState } from 'react'
import { Link } from 'react-router-dom'
import { api } from '../api/client'
import { RESEAU_PAR_DEFAUT } from '../config'
import { useApi } from '../hooks/useApi'

/** Recherche de stations. Responsable : Salma. */
export function Recherche() {
  const [texte, setTexte] = useState('')
  const { donnees: stations, erreur } = useApi(
    () => api.chercherStations(RESEAU_PAR_DEFAUT, texte),
    [texte],
  )

  return (
    <section>
      <h1>Rechercher une station</h1>
      <input
        className="champ"
        placeholder="Ex. Anoual, Mohammed V…"
        value={texte}
        onChange={(e) => setTexte(e.target.value)}
        autoFocus
      />
      {erreur && <p className="erreur">{erreur}</p>}
      <ul className="liste">
        {stations?.map((s) => (
          <li key={s.stop_id}>
            <Link to={`/stations/${s.stop_id}`}>{s.name}</Link>
            <span className="badges">
              {s.routes.map((r) => (
                <span key={r} className="badge">
                  {r}
                </span>
              ))}
            </span>
          </li>
        ))}
      </ul>
      {/* TODO (Salma) : chercher aussi les lignes ; afficher « aucun résultat ». */}
    </section>
  )
}
