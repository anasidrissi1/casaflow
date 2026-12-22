import { EnConstruction } from '../components/EnConstruction'

/** Stations et lignes favorites (stockées dans le navigateur). Responsable : Salma. */
export function Favoris() {
  return (
    <section>
      <h1>Mes favoris</h1>
      <EnConstruction
        responsable="Salma"
        taches={[
          'Hook useFavoris (src/hooks/) qui lit et écrit dans localStorage',
          'Afficher les stations favorites avec leurs prochains passages',
          'Retirer un favori',
        ]}
      />
    </section>
  )
}
