import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'
import { api } from '../api/client'
import { EnConstruction } from '../components/EnConstruction'
import { RESEAU_PAR_DEFAUT } from '../config'
import { useApi } from '../hooks/useApi'

/** Tableau de bord des fréquences. Responsable : Salma. */
export function TableauDeBord() {
  const { donnees: stats, erreur } = useApi(() => api.statistiques(RESEAU_PAR_DEFAUT))

  if (erreur) return <p className="erreur">{erreur}</p>
  if (!stats) return <p>Chargement…</p>

  return (
    <section>
      <h1>Tableau de bord</h1>
      <div className="chiffres">
        <div className="chiffre">
          <span>{stats.nb_routes}</span>lignes
        </div>
        <div className="chiffre">
          <span>{stats.nb_stops}</span>arrêts
        </div>
      </div>
      <h2>Départs par heure (T1)</h2>
      <div className="graphique">
        <ResponsiveContainer width="100%" height={260}>
          <BarChart data={stats.departures_per_hour.filter((d) => d.route_id === 'T1')}>
            <CartesianGrid strokeDasharray="3 3" vertical={false} />
            <XAxis dataKey="hour" tickFormatter={(h) => `${h}h`} />
            <YAxis allowDecimals={false} />
            <Tooltip labelFormatter={(h) => `${h}h`} />
            <Bar dataKey="departures" name="Départs" fill="#EF7C00" />
          </BarChart>
        </ResponsiveContainer>
      </div>
      <EnConstruction
        responsable="Salma"
        taches={['Choisir la ligne affichée', 'Comparer toutes les lignes', 'Heures de pointe mises en évidence']}
      />
    </section>
  )
}
