import maplibregl, { type GeoJSONSource, type MapGeoJSONFeature } from "maplibre-gl";
import "maplibre-gl/dist/maplibre-gl.css";
import "./style.css";

type ScoreField = "spi" | "T" | "A" | "E" | "R" | "I";
type Zone = "all" | "city" | "suburb" | "village";
type GridProperties = {
  cell_id: string;
  zone: Exclude<Zone, "all">;
  name: string;
  population: number;
  spi: number;
  T: number;
  A: number;
  E: number;
  R: number;
  I: number;
};
type GridCollection = GeoJSON.FeatureCollection<GeoJSON.Polygon, GridProperties>;

const apiUrl = import.meta.env.VITE_API_URL ?? "http://localhost:8000";
const docsLink = document.querySelector<HTMLAnchorElement>("#api-docs-link");
if (docsLink) docsLink.href = `${apiUrl}/docs`;
let collection: GridCollection | null = null;
let activeField: ScoreField = "spi";
let activeZone: Zone = "all";

const map = new maplibregl.Map({
  container: "map",
  center: [106.77, -6.64],
  zoom: 11.25,
  minZoom: 8,
  maxZoom: 16,
  attributionControl: false,
  style: {
    version: 8,
    sources: {},
    layers: [{ id: "background", type: "background", paint: { "background-color": "#edf1e7" } }],
  },
});

map.addControl(new maplibregl.NavigationControl({ visualizePitch: true }), "top-right");
map.addControl(new maplibregl.AttributionControl({ compact: true, customAttribution: "SPI Indonesia · data simulasi" }));

function colorExpression(field: ScoreField): maplibregl.ExpressionSpecification {
  return [
    "interpolate",
    ["linear"],
    ["to-number", ["get", field]],
    0, "#c75d55",
    40, "#e98b65",
    55, "#efc66f",
    70, "#68bea7",
    85, "#087f78",
    100, "#075e5a",
  ];
}

function visibleFeatures(): GridCollection["features"] {
  if (!collection) return [];
  return collection.features.filter((feature) => activeZone === "all" || feature.properties.zone === activeZone);
}

function updateSummary(): void {
  const features = visibleFeatures();
  const value = features.length
    ? features.reduce((sum, feature) => sum + Number(feature.properties[activeField]), 0) / features.length
    : 0;
  document.querySelector<HTMLElement>("#summary-score")!.textContent = value.toFixed(1);
}

function updateMap(): void {
  if (!collection || !map.getSource("spi-grid")) return;
  const filtered: GridCollection = { type: "FeatureCollection", features: visibleFeatures() };
  (map.getSource("spi-grid") as GeoJSONSource).setData(filtered);
  map.setPaintProperty("spi-fill", "fill-color", colorExpression(activeField));
  updateSummary();
}

function setActiveButton(containerId: string, button: HTMLButtonElement): void {
  document.querySelectorAll<HTMLButtonElement>(`#${containerId} button`).forEach((candidate) => {
    candidate.classList.toggle("active", candidate === button);
  });
}

document.querySelector("#layer-control")?.addEventListener("click", (event) => {
  const button = (event.target as HTMLElement).closest<HTMLButtonElement>("button[data-field]");
  if (!button) return;
  activeField = button.dataset.field as ScoreField;
  setActiveButton("layer-control", button);
  updateMap();
});

document.querySelector("#zone-control")?.addEventListener("click", (event) => {
  const button = (event.target as HTMLElement).closest<HTMLButtonElement>("button[data-zone]");
  if (!button) return;
  activeZone = button.dataset.zone as Zone;
  setActiveButton("zone-control", button);
  updateMap();
});

map.on("load", async () => {
  const status = document.querySelector<HTMLElement>("#api-status")!;
  try {
    const response = await fetch(`${apiUrl}/api/v1/grid`);
    if (!response.ok) throw new Error(`API returned ${response.status}`);
    collection = (await response.json()) as GridCollection;
    map.addSource("spi-grid", { type: "geojson", data: collection, promoteId: "cell_id" });
    map.addLayer({
      id: "spi-fill",
      type: "fill",
      source: "spi-grid",
      paint: {
        "fill-color": colorExpression(activeField),
        "fill-opacity": ["case", ["boolean", ["feature-state", "hover"], false], 0.96, 0.82],
      },
    });
    map.addLayer({
      id: "spi-outline",
      type: "line",
      source: "spi-grid",
      paint: { "line-color": "#ffffff", "line-width": 1.4, "line-opacity": 0.9 },
    });

    const counts: Record<Zone, number> = {
      all: collection.features.length,
      city: collection.features.filter((f) => f.properties.zone === "city").length,
      suburb: collection.features.filter((f) => f.properties.zone === "suburb").length,
      village: collection.features.filter((f) => f.properties.zone === "village").length,
    };
    (Object.keys(counts) as Zone[]).forEach((zone) => {
      document.querySelector<HTMLElement>(`#count-${zone}`)!.textContent = `${counts[zone]} grid`;
    });
    status.textContent = "API terhubung · data simulasi";
    document.querySelector(".status-dot")?.classList.add("online");
    updateSummary();
  } catch (error) {
    status.textContent = `API tidak tersedia: ${(error as Error).message}`;
  }
});

let hoveredId: string | number | undefined;
map.on("mousemove", "spi-fill", (event) => {
  const feature = event.features?.[0] as MapGeoJSONFeature | undefined;
  if (!feature) return;
  map.getCanvas().style.cursor = "pointer";
  if (hoveredId !== undefined) map.setFeatureState({ source: "spi-grid", id: hoveredId }, { hover: false });
  hoveredId = feature.id;
  map.setFeatureState({ source: "spi-grid", id: hoveredId }, { hover: true });
});

map.on("mouseleave", "spi-fill", () => {
  map.getCanvas().style.cursor = "";
  if (hoveredId !== undefined) map.setFeatureState({ source: "spi-grid", id: hoveredId }, { hover: false });
  hoveredId = undefined;
});

map.on("click", "spi-fill", (event) => {
  const feature = event.features?.[0];
  if (!feature) return;
  const properties = feature.properties as GridProperties;
  new maplibregl.Popup({ closeButton: true, maxWidth: "260px" })
    .setLngLat(event.lngLat)
    .setHTML(
      `<div class="popup"><span>${properties.cell_id} · ${properties.zone}</span>` +
      `<strong>${properties.name}</strong><p>${activeField.toUpperCase()} <b>${Number(properties[activeField]).toFixed(1)}</b></p>` +
      `<small>Populasi simulasi ${Number(properties.population).toLocaleString("id-ID")}</small></div>`,
    )
    .addTo(map);
});
