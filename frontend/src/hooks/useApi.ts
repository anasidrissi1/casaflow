import { useEffect, useState } from 'react'

/** Charge des données depuis l'API et gère les états « chargement » et « erreur ». */
export function useApi<T>(charger: () => Promise<T>, dependances: unknown[] = []) {
  const [donnees, setDonnees] = useState<T | null>(null)
  const [erreur, setErreur] = useState<string | null>(null)
  const [chargement, setChargement] = useState(true)

  useEffect(() => {
    let annule = false
    setChargement(true)
    setErreur(null)
    charger()
      .then((d) => !annule && setDonnees(d))
      .catch((e: Error) => !annule && setErreur(e.message))
      .finally(() => !annule && setChargement(false))
    return () => {
      annule = true
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, dependances)

  return { donnees, erreur, chargement }
}
