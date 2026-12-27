// Types des données de l'API.
// Ils DOIVENT correspondre à backend/app/schemas.py et à docs/api.md.

export interface Network {
  id: string
  name: string
  city: string
  nb_routes: number
  nb_stops: number
}

export interface Stop {
  stop_id: string
  name: string
  lat: number
  lon: number
  routes: string[]
}

export interface Departure {
  route_id: string
  route_short_name: string
  direction_id: number
  headsign: string
  time: string
  in_minutes: number
}

export interface StopDepartures {
  stop_id: string
  stop_name: string
  at: string
  departures: Departure[]
}

export interface Route {
  route_id: string
  short_name: string
  long_name: string
  mode: 'tram' | 'bus'
  color: string
}

export interface Schedule {
  route_id: string
  direction_id: number
  headsign: string
  day: 'weekday' | 'saturday' | 'sunday'
  stops: { stop_id: string; name: string; minutes_from_start: number }[]
  frequencies: { start: string; end: string; headway_min: number }[]
}

export interface NetworkStats {
  network_id: string
  nb_routes: number
  nb_stops: number
  departures_per_hour: { route_id: string; hour: number; departures: number }[]
}

export type Strategy = 'A' | 'B' | 'C'

export interface SimulationRequest {
  network_id: string
  perturbation: 'fermeture' | 'retard' | 'hausse_demande'
  route_id: string
  from_stop_id: string
  to_stop_id: string
  start: string
  end: string
  demand_factor?: number
  strategies?: Strategy[]
}

export interface SimulationResult {
  scenario_id: string
  request: SimulationRequest
  stop_names: Record<string, string>
  /** true tant que les chiffres sont des exemples */
  is_example: boolean
  affected_stops: string[]
  results: {
    strategy: Strategy
    label: string
    extra_minutes_avg: number
    affected_trips: number
    saturated_stops: string[]
    max_load_ratio: number
  }[]
  recommended: Strategy
}

export interface ChatMessage {
  role: 'user' | 'assistant'
  content: string
}

export interface ChatReply {
  reply: string
  tools_used: string[]
  proposed_plan: { scenario_id: string; strategy: Strategy } | null
}

export interface ReportCreate {
  network_id: string
  stop_id: string
  route_id?: string
  type: 'retard' | 'incident' | 'surcharge'
  comment?: string
}

export interface Report extends ReportCreate {
  id: string
  status: 'a_verifier' | 'confirme' | 'rejete'
  created_at: string
}

export interface Alert {
  id: string
  network_id: string
  title: string
  message: string
  routes: string[]
  stops: string[]
  alternative: string
  start: string
  end: string
}
