import { useState } from 'react'
import { api } from '../api/client'
import type { ChatMessage, ChatReply } from '../api/types'
import { EnConstruction } from '../components/EnConstruction'

const QUESTION_DEMO =
  'Si on ferme T1 entre Place Mohammed V et Croisement Abd El Moumen vendredi de 17h à 20h, comment réorganiser le réseau ?'

/** Espace opérateur : discussion avec l'agent IA. Responsable : Anas. */
export function Operateur() {
  const [messages, setMessages] = useState<ChatMessage[]>([])
  const [texte, setTexte] = useState(QUESTION_DEMO)
  const [derniereReponse, setDerniereReponse] = useState<ChatReply | null>(null)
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
      setDerniereReponse(reponse)
      setMessages([...conversation, { role: 'assistant', content: reponse.reply }])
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
        <textarea className="champ" rows={3} value={texte} onChange={(e) => setTexte(e.target.value)} />
        <button onClick={envoyer} disabled={enCours}>
          Envoyer
        </button>
      </div>
      {derniereReponse?.proposed_plan && (
        <div className="plan">
          Plan proposé : stratégie <strong>{derniereReponse.proposed_plan.strategy}</strong>
          <button disabled title="À brancher">
            Valider le plan
          </button>
        </div>
      )}
      <EnConstruction
        responsable="Anas"
        taches={[
          'Afficher le tableau comparatif des stratégies A, B, C',
          'Carte de saturation pendant la simulation',
          '« Valider le plan » crée l’alerte voyageurs',
        ]}
      />
    </section>
  )
}
