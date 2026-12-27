import { useState } from 'react'
import { api } from '../api/client'
import type { ChatMessage, SimulationResult } from '../api/types'
import { ComparaisonStrategies } from '../components/ComparaisonStrategies'
import { EnConstruction } from '../components/EnConstruction'

const QUESTION_DEMO =
  'Si on ferme T1 entre Place Mohammed V et Croisement Abd El Moumen vendredi de 17h à 20h, comment réorganiser le réseau ?'

/** Espace opérateur : discussion avec l'agent IA, comparaison et validation. Responsable : Anas. */
export function Operateur() {
  const [messages, setMessages] = useState<ChatMessage[]>([])
  const [texte, setTexte] = useState(QUESTION_DEMO)
  const [simulation, setSimulation] = useState<SimulationResult | null>(null)
  const [enCours, setEnCours] = useState(false)
  const [erreur, setErreur] = useState<string | null>(null)

  async function envoyer() {
    if (!texte.trim()) return
    const conversation: ChatMessage[] = [...messages, { role: 'user', content: texte }]
    setMessages(conversation)
    setTexte('')
    setEnCours(true)
    setErreur(null)
    try {
      const reponse = await api.discuter(conversation)
      setMessages([...conversation, { role: 'assistant', content: reponse.reply }])
      if (reponse.proposed_plan) {
        setSimulation(await api.simulation(reponse.proposed_plan.scenario_id))
      }
    } catch (e) {
      setErreur((e as Error).message)
    } finally {
      setEnCours(false)
    }
  }

  return (
    <section>
      <h1>Espace opérateur</h1>
      <div className="discussion">
        {messages.map((m, i) => (
          <div key={i} className={`bulle ${m.role}`}>
            {m.content}
          </div>
        ))}
        {enCours && <div className="bulle assistant">L’agent analyse…</div>}
      </div>
      {erreur && <p className="erreur">{erreur}</p>}
      <div className="saisie">
        <textarea
          className="champ"
          rows={3}
          aria-label="Question à l’agent"
          value={texte}
          onChange={(e) => setTexte(e.target.value)}
        />
        <button onClick={envoyer} disabled={enCours || !texte.trim()}>
          Envoyer
        </button>
      </div>
      {simulation && <ComparaisonStrategies key={simulation.scenario_id} simulation={simulation} />}
      <EnConstruction
        responsable="Anas"
        taches={['Carte de saturation pendant la simulation (avec Salma)']}
      />
    </section>
  )
}
