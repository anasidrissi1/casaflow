import { useEffect, useRef, useState } from 'react'
import { LngLatBounds, Map as CarteMapLibre, NavigationControl, Popup } from 'maplibre-gl'
import { api } from '../api/client'
import { CENTRE_CARTE, ZOOM_CARTE } from '../config'
import '../lib/maplibre'

interface Props {
  reseau: string
  /** Appelé quand on clique sur une station. */
  onStationClic?: (stopId: string, nom: string) => void
  /** Stations touchées par une perturbation : point foncé. La carte se centre dessus au chargement. */
  touchees?: string[]
  /** Stations saturées : halo rouge. */
  saturees?: string[]
}

const AUCUNE: string[] = []

/** Filtre MapLibre : seulement les stations de la liste. */
const parmi = (stops: string[]): ['in', ['get', string], ['literal', string[]]] => [
  'in',
  ['get', 'stop_id'],
  ['literal', stops],
]

// Fond de carte OpenStreetMap (gratuit, sans clé). Respecter l'attribution.
const STYLE_OSM = {
  version: 8 as const,
  sources: {
    osm: {
      type: 'raster' as const,
      tiles: ['https://tile.openstreetmap.org/{z}/{x}/{y}.png'],
      tileSize: 256,
      attribution: '© contributeurs OpenStreetMap',
    },
  },
  layers: [{ id: 'osm', type: 'raster' as const, source: 'osm' }],
}

/** Carte du réseau : lignes dans leurs couleurs + stations cliquables. */
export function CarteReseau({ reseau, onStationClic, touchees = AUCUNE, saturees = AUCUNE }: Props) {
  const conteneur = useRef<HTMLDivElement>(null)
  const [cartePrete, setCartePrete] = useState<CarteMapLibre | null>(null)
  const [erreur, setErreur] = useState<string | null>(null)
  // On garde le callback dans une ref pour ne pas recréer la carte à chaque rendu.
  const surClic = useRef(onStationClic)
  surClic.current = onStationClic
  const aCadrer = useRef(touchees)
  aCadrer.current = touchees

  useEffect(() => {
    if (!conteneur.current) return
    let retiree = false
    const carte = new CarteMapLibre({
      container: conteneur.current,
      style: STYLE_OSM,
      center: CENTRE_CARTE,
      zoom: ZOOM_CARTE,
    })
    carte.addControl(new NavigationControl(), 'top-right')

    carte.on('load', async () => {
      let donnees
      try {
        donnees = await api.carte(reseau)
      } catch (e) {
        if (!retiree) setErreur((e as Error).message)
        return
      }
      if (retiree) return
      carte.addSource('reseau', { type: 'geojson', data: donnees })
      carte.addLayer({
        id: 'lignes',
        type: 'line',
        source: 'reseau',
        filter: ['==', ['get', 'kind'], 'route'],
        paint: { 'line-color': ['get', 'color'], 'line-width': 4 },
        layout: { 'line-cap': 'round', 'line-join': 'round' },
      })
      carte.addLayer({
        id: 'saturees',
        type: 'circle',
        source: 'reseau',
        filter: parmi([]),
        paint: {
          'circle-radius': 14,
          'circle-color': '#c0392b',
          'circle-opacity': 0.35,
          'circle-stroke-color': '#c0392b',
          'circle-stroke-width': 2,
        },
      })
      carte.addLayer({
        id: 'stations',
        type: 'circle',
        source: 'reseau',
        filter: ['==', ['get', 'kind'], 'stop'],
        paint: {
          'circle-radius': 4,
          'circle-color': '#ffffff',
          'circle-stroke-color': '#1f3a5f',
          'circle-stroke-width': 1.5,
        },
      })
      carte.addLayer({
        id: 'touchees',
        type: 'circle',
        source: 'reseau',
        filter: parmi([]),
        paint: {
          'circle-radius': 6,
          'circle-color': '#1f2933',
          'circle-stroke-color': '#ffffff',
          'circle-stroke-width': 2,
        },
      })

      const cadre = new LngLatBounds()
      for (const { geometry, properties } of donnees.features) {
        if (geometry.type === 'Point' && aCadrer.current.includes(properties?.stop_id)) {
          cadre.extend(geometry.coordinates as [number, number])
        }
      }
      if (!cadre.isEmpty()) carte.fitBounds(cadre, { padding: 70, maxZoom: 14, animate: false })

      carte.on('click', 'stations', (e) => {
        const station = e.features?.[0]?.properties
        if (!station) return
        new Popup().setLngLat(e.lngLat).setText(station.name).addTo(carte)
        surClic.current?.(station.stop_id, station.name)
      })
      carte.on('mouseenter', 'stations', () => (carte.getCanvas().style.cursor = 'pointer'))
      carte.on('mouseleave', 'stations', () => (carte.getCanvas().style.cursor = ''))
      setCartePrete(carte)
    })

    return () => {
      retiree = true
      setCartePrete(null)
      carte.remove()
    }
  }, [reseau])

  useEffect(() => {
    cartePrete?.setFilter('touchees', parmi(touchees))
    cartePrete?.setFilter('saturees', parmi(saturees))
  }, [cartePrete, touchees, saturees])

  return (
    <>
      {erreur && <p className="erreur">{erreur}</p>}
      <div ref={conteneur} className="carte" />
    </>
  )
}
