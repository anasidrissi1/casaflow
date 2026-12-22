// MapLibre 6 charge son « worker » depuis un fichier voisin. Avec Vite, ce fichier
// n'est pas copié automatiquement : on l'importe comme URL et on l'indique à MapLibre.
// Importer ce module une fois avant de créer une carte.
import { setWorkerUrl } from 'maplibre-gl'
import workerUrl from 'maplibre-gl/dist/maplibre-gl-worker.mjs?url'

setWorkerUrl(workerUrl)
