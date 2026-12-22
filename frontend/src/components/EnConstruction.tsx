interface Props {
  responsable: string
  taches: string[]
}

/** Encadré affiché sur les pages pas encore terminées : qui s'en occupe et ce qu'il reste à faire. */
export function EnConstruction({ responsable, taches }: Props) {
  return (
    <div className="en-construction">
      <strong>En construction — {responsable}</strong>
      <ul>
        {taches.map((t) => (
          <li key={t}>{t}</li>
        ))}
      </ul>
    </div>
  )
}
