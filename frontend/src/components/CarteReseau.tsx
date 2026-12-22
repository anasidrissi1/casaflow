import { useEffect, useRef } from 'react'
import { Map as CarteMapLibre, NavigationControl, Popup } from 'maplibre-gl'
import { api } from '../api/client'
import { CENTRE_CARTE, ZOOM_CARTE } from '../config'
import '../lib/maplibre'

interface Props {
  reseau: string
  /** Appelé quand on clique sur une station. */
  onStationClic?: (stopId: string, nom: string) => void
}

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
export function CarteReseau({ reseau, onStationClic }: Props) {
  const conteneur = useRef<HTMLDivElement>(null)
  // On garde le callback dans une ref pour ne pas recréer la carte à chaque rendu.
  const surClic = useRef(onStationClic)
  surClic.current = onStationClic

  useEffect(() => {
    if (!conteneur.current) return
    const carte = new CarteMapLibre({
      container: conteneur.current,
      style: STYLE_OSM,
      center: CENTRE_CARTE,
      zoom: ZOOM_CARTE,
    })
    carte.addControl(new NavigationControl(), 'top-right')

    carte.on('load', async () => {
      const donnees = await api.carte(reseau)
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
      carte.on('click', 'stations', (e) => {
        const station = e.features?.[0]?.properties
        if (!station) return
        new Popup().setLngLat(e.lngLat).setText(station.name).addTo(carte)
        surClic.current?.(station.stop_id, station.name)
      })
      carte.on('mouseenter', 'stations', () => (carte.getCanvas().style.cursor = 'pointer'))
      carte.on('mouseleave', 'stations', () => (carte.getCanvas().style.cursor = ''))
    })

    return () => carte.remove()
  }, [reseau])

  return <div ref={conteneur} className="carte" />
}
