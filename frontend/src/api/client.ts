// Toutes les fonctions d'appel à l'API sont ici : les pages n'utilisent jamais fetch directement.
import type { FeatureCollection } from 'geojson'
import type {
  Alert,
  ChatMessage,
  ChatReply,
  Network,
  NetworkStats,
  Report,
  ReportCreate,
  Route,
  Schedule,
  SimulationRequest,
  SimulationResult,
  Stop,
  StopDepartures,
  Strategy,
} from './types'

async function requete<T>(chemin: string, options?: RequestInit): Promise<T> {
  const reponse = await fetch(`/api${chemin}`, {
    headers: { 'Content-Type': 'application/json' },
    ...options,
  })
  if (!reponse.ok) {
    const corps = await reponse.json().catch(() => ({}))
    throw new Error(corps.detail ?? `Erreur ${reponse.status}`)
  }
  return reponse.json() as Promise<T>
}

const post = <T>(chemin: string, donnees: unknown) =>
  requete<T>(chemin, { method: 'POST', body: JSON.stringify(donnees) })

export const api = {
  reseaux: () => requete<Network[]>('/networks'),
  chercherStations: (reseau: string, q: string) =>
    requete<Stop[]>(`/networks/${reseau}/stops?q=${encodeURIComponent(q)}`),
  prochainsPassages: (reseau: string, stopId: string, at?: string) =>
    requete<StopDepartures>(
      `/networks/${reseau}/stops/${stopId}/departures${at ? `?at=${at}` : ''}`,
    ),
  lignes: (reseau: string) => requete<Route[]>(`/networks/${reseau}/routes`),
  horaires: (reseau: string, routeId: string, directionId = 0) =>
    requete<Schedule>(`/networks/${reseau}/routes/${routeId}/schedule?direction_id=${directionId}`),
  statistiques: (reseau: string) => requete<NetworkStats>(`/networks/${reseau}/stats`),
  carte: (reseau: string) => requete<FeatureCollection>(`/networks/${reseau}/map`),
  simuler: (demande: SimulationRequest) => post<SimulationResult>('/simulations', demande),
  simulation: (scenarioId: string) => requete<SimulationResult>(`/simulations/${scenarioId}`),
  validerPlan: (scenarioId: string, strategie: Strategy) =>
    post<Alert>('/plans', { scenario_id: scenarioId, strategy: strategie }),
  discuter: (messages: ChatMessage[]) => post<ChatReply>('/agent/chat', { messages }),
  signaler: (signalement: ReportCreate) => post<Report>('/reports', signalement),
  alertes: (stopId?: string) =>
    requete<Alert[]>(`/alerts${stopId ? `?stop_id=${stopId}` : ''}`),
}
