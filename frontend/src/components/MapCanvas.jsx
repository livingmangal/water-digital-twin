import React, { useEffect, useMemo, useRef, useState } from "react";
import Map, {
  FullscreenControl,
  Layer,
  Marker,
  NavigationControl,
  Popup,
  Source,
} from "react-map-gl";
import { KeyRound, Search } from "lucide-react";
import { useTwinStore } from "@/store/useTwinStore";
import { LayerPanel } from "@/components/LayerPanel";
import { LegendPanel } from "@/components/LegendPanel";
import { MapPopup } from "@/components/MapPopup";
import { Button, Dialog, Select, SelectItem } from "@/components/ui/primitives";

const MAP_STYLES = [
  { id: "mapbox://styles/mapbox/streets-v12", label: "Mapbox Streets" },
  { id: "mapbox://styles/mapbox/light-v11", label: "Mapbox Light" },
  { id: "mapbox://styles/mapbox/dark-v11", label: "Mapbox Dark" },
  { id: "mapbox://styles/mapbox/satellite-streets-v12", label: "Mapbox Satellite" },
  { id: "mapbox://styles/mapbox/outdoors-v12", label: "Mapbox Outdoors" },
];

export function MapCanvas() {
  const mapRef = useRef(null);
  const {
    mapboxToken,
    setMapboxToken,
    mapStyle,
    setMapStyle,
    geospatialLayers,
    mapsConfig,
    layerVisibility,
    searchQuery,
    setSearchQuery,
    selectedAsset,
    setSelectedAsset,
    flyToRequest,
    flyToAsset,
    getAssetRows,
    apiKeyModalOpen,
    setApiKeyModalOpen,
  } = useTwinStore();

  const [tokenInput, setTokenInput] = useState(mapboxToken || "");
  const [flySelection, setFlySelection] = useState("");
  const assetRows = getAssetRows();

  useEffect(() => {
    setTokenInput(mapboxToken || "");
  }, [mapboxToken]);

  useEffect(() => {
    if (flyToRequest && mapRef.current) {
      mapRef.current.flyTo({
        center: [flyToRequest.lon, flyToRequest.lat],
        zoom: flyToRequest.zoom || 10.5,
        duration: 900,
      });
    }
  }, [flyToRequest]);

  // Split river reaches into Ken vs Betwa GeoJSONs for clean cyan/teal styling
  const { kenRivers, betwaRivers } = useMemo(() => {
    const features = geospatialLayers?.rivers?.features || [];
    return {
      kenRivers: {
        type: "FeatureCollection",
        features: features.filter((f) => f.properties.river === "Ken"),
      },
      betwaRivers: {
        type: "FeatureCollection",
        features: features.filter((f) => f.properties.river !== "Ken"),
      },
    };
  }, [geospatialLayers]);

  const handlePlaceSearch = async (e) => {
    e.preventDefault();
    const q = searchQuery.trim().toLowerCase();
    if (!q) return;
    const localHit = assetRows.find((r) => r.name.toLowerCase().includes(q));
    if (localHit) {
      flyToAsset(localHit);
      return;
    }
    try {
      const res = await fetch(
        `https://nominatim.openstreetmap.org/search?format=json&limit=1&q=${encodeURIComponent(searchQuery + ", India")}`
      );
      const data = await res.json();
      if (data?.[0] && mapRef.current) {
        mapRef.current.flyTo({
          center: [parseFloat(data[0].lon), parseFloat(data[0].lat)],
          zoom: 10.5,
          duration: 900,
        });
      }
    } catch (err) {
      console.error(err);
    }
  };

  const handleFlySelect = (val) => {
    setFlySelection(val);
    const matchAsset = assetRows.find((a) => a.id === val);
    if (matchAsset) {
      flyToAsset(matchAsset);
      return;
    }
    const place = mapsConfig?.key_places?.find((p) => p.name === val);
    if (place && mapRef.current) {
      mapRef.current.flyTo({
        center: [place.lon, place.lat],
        zoom: place.zoom || 10.5,
        duration: 900,
      });
    }
  };

  const damMarkers = assetRows.filter(
    (r) =>
      (r.category === "Donor" || r.category === "Recipient") &&
      layerVisibility.reservoirs
  );
  const phase2Markers = assetRows.filter(
    (r) => r.category === "Phase-II" && layerVisibility.phase2
  );
  const gaugeFeatures = layerVisibility.gauges
    ? geospatialLayers?.gauges?.features || []
    : [];
  const demandFeatures = layerVisibility.demands
    ? geospatialLayers?.demands?.features || []
    : [];

  return (
    <div className="relative h-[540px] w-full overflow-hidden rounded-2xl border border-white/[0.08] bg-[#1a1a1a]">
      {/* Mapbox Map */}
      {mapboxToken ? (
        <Map
          ref={mapRef}
          mapboxAccessToken={mapboxToken}
          initialViewState={{ longitude: 79.1, latitude: 24.88, zoom: 7.5 }}
          mapStyle={mapStyle}
          style={{ width: "100%", height: "100%" }}
          attributionControl={true}
        >
          <NavigationControl position="bottom-left" />
          <FullscreenControl position="bottom-left" />

          {/* Basins */}
          {layerVisibility.basins && geospatialLayers?.basins && (
            <Source id="basins-src" type="geojson" data={geospatialLayers.basins}>
              <Layer
                id="basins-fill"
                type="fill"
                paint={{
                  "fill-color": [
                    "match",
                    ["get", "basin_id"],
                    "KEN_BASIN",
                    "#38bdf8",
                    "#2dd4bf",
                  ],
                  "fill-opacity": 0.12,
                }}
              />
              <Layer
                id="basins-outline"
                type="line"
                paint={{
                  "line-color": [
                    "match",
                    ["get", "basin_id"],
                    "KEN_BASIN",
                    "#38bdf8",
                    "#2dd4bf",
                  ],
                  "line-width": 1.5,
                  "line-dasharray": [3, 3],
                }}
              />
            </Source>
          )}

          {/* Ken River (Cyan) */}
          {layerVisibility.rivers && (
            <Source id="ken-river-src" type="geojson" data={kenRivers}>
              <Layer
                id="ken-river-line"
                type="line"
                paint={{ "line-color": "#38bdf8", "line-width": 3.5, "line-opacity": 0.9 }}
              />
            </Source>
          )}

          {/* Betwa River (Teal) */}
          {layerVisibility.rivers && (
            <Source id="betwa-river-src" type="geojson" data={betwaRivers}>
              <Layer
                id="betwa-river-line"
                type="line"
                paint={{ "line-color": "#2dd4bf", "line-width": 3.5, "line-opacity": 0.9 }}
              />
            </Source>
          )}

          {/* Link Canal (Dashed Orange) */}
          {layerVisibility.canal && geospatialLayers?.canals && (
            <Source id="canal-src" type="geojson" data={geospatialLayers.canals}>
              <Layer
                id="canal-line"
                type="line"
                paint={{
                  "line-color": "#f59e0b",
                  "line-width": 4.5,
                  "line-dasharray": [2.2, 1.5],
                }}
              />
            </Source>
          )}

          {/* Phase-I & Cascade Dam Dark Circular Pins */}
          {damMarkers.map((dam) => {
            const ring =
              dam.status === "Deficit Risk"
                ? "border-[#f43f5e]"
                : dam.status === "Flood Cushion"
                  ? "border-[#f59e0b]"
                  : "border-[#38bdf8]";
            return (
              <Marker
                key={dam.id}
                longitude={dam.lon}
                latitude={dam.lat}
                anchor="center"
                onClick={(e) => {
                  e.originalEvent.stopPropagation();
                  setSelectedAsset(dam);
                }}
              >
                <button
                  type="button"
                  title={`${dam.name} (${dam.fillPct}%)`}
                  aria-label={`Inspect ${dam.name}`}
                  className={`flex h-7 w-7 items-center justify-center rounded-full border-2 ${ring} bg-[#1a1a1a] text-[10px] font-bold text-white transition-transform duration-150 hover:scale-110 focus:outline-none focus:ring-2 focus:ring-[#38bdf8]`}
                >
                  {dam.name.charAt(0)}
                </button>
              </Marker>
            );
          })}

          {/* Phase-II Pins */}
          {phase2Markers.map((asset) => (
            <Marker
              key={asset.id}
              longitude={asset.lon}
              latitude={asset.lat}
              anchor="center"
              onClick={(e) => {
                e.originalEvent.stopPropagation();
                setSelectedAsset(asset);
              }}
            >
              <button
                type="button"
                title={asset.name}
                aria-label={`Inspect ${asset.name}`}
                className="h-4 w-4 rounded-full border-2 border-white bg-[#a855f7] transition-transform duration-150 hover:scale-125"
              />
            </Marker>
          ))}

          {/* CWC Gauges */}
          {gaugeFeatures.map((g) => (
            <Marker
              key={g.properties.station_id}
              longitude={g.geometry.coordinates[0]}
              latitude={g.geometry.coordinates[1]}
              anchor="center"
            >
              <div
                title={`${g.properties.name} (${g.properties.station_type})`}
                className="h-3 w-3 rounded-full border border-white bg-[#ec4899]"
              />
            </Marker>
          ))}

          {/* Demands & Panna E-Flow */}
          {demandFeatures.map((d) => {
            const isEflow = d.properties.demand_id.includes("EFLOW");
            return (
              <Marker
                key={d.properties.demand_id}
                longitude={d.geometry.coordinates[0]}
                latitude={d.geometry.coordinates[1]}
                anchor="center"
              >
                <div
                  title={`${d.properties.name} (${d.properties.annual_demand_mcm} MCM/yr)`}
                  className={`h-3.5 w-3.5 rounded-full border border-white ${
                    isEflow ? "bg-[#10b981]" : "bg-[#f59e0b]"
                  }`}
                />
              </Marker>
            );
          })}

          {/* Popup */}
          {selectedAsset && (
            <Popup
              longitude={selectedAsset.lon}
              latitude={selectedAsset.lat}
              anchor="top"
              closeButton={false}
              closeOnClick={false}
              offset={14}
            >
              <MapPopup asset={selectedAsset} onClose={() => setSelectedAsset(null)} />
            </Popup>
          )}
        </Map>
      ) : (
        <div className="flex h-full flex-col items-center justify-center gap-3 p-6 text-center">
          <p className="font-display text-base font-semibold text-white">Mapbox Token Required</p>
          <p className="max-w-md text-xs text-[#8e8e93]">
            Configure <code>MAPBOX_ACCESS_TOKEN</code> in your <code>.env</code> or click below to enter a Mapbox token in your browser.
          </p>
          <Button variant="primary" onClick={() => setApiKeyModalOpen(true)}>
            <KeyRound className="h-3.5 w-3.5" /> Add Mapbox Token
          </Button>
        </div>
      )}

      {/* Top-Left Search + Fly-to Asset + Style Switcher */}
      <div className="pointer-events-none absolute left-3 top-3 z-10 flex max-w-[calc(100%-240px)] flex-wrap items-center gap-2">
        <form
          onSubmit={handlePlaceSearch}
          className="pointer-events-auto flex items-center rounded-xl border border-white/[0.1] bg-[#1a1a1a]/95 px-2.5 py-1"
        >
          <Search className="mr-1.5 h-3.5 w-3.5 text-zinc-400" />
          <input
            type="text"
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            placeholder="Search Bundelkhand / filter..."
            aria-label="Search Bundelkhand places or filter assets"
            className="w-36 sm:w-44 bg-transparent text-xs text-zinc-100 placeholder:text-zinc-500 focus:outline-none"
          />
        </form>

        <div className="pointer-events-auto w-44">
          <Select
            value={flySelection}
            onValueChange={handleFlySelect}
            placeholder="Fly to Asset..."
            ariaLabel="Fly to Asset"
          >
            {assetRows.map((a) => (
              <SelectItem key={a.id} value={a.id}>
                {a.name}
              </SelectItem>
            ))}
          </Select>
        </div>

        <div className="pointer-events-auto w-36">
          <Select value={mapStyle} onValueChange={setMapStyle} ariaLabel="Map style">
            {MAP_STYLES.map((s) => (
              <SelectItem key={s.id} value={s.id}>
                {s.label}
              </SelectItem>
            ))}
          </Select>
        </div>

        <Button
          type="button"
          variant="secondary"
          size="sm"
          onClick={() => setApiKeyModalOpen(true)}
          aria-label="Configure Mapbox token"
          className="pointer-events-auto"
        >
          <KeyRound className="h-3.5 w-3.5 text-[#38bdf8]" />
        </Button>
      </div>

      {/* Top-Right Floating Spatial Layers */}
      <div className="absolute right-3 top-3 z-10 hidden sm:block">
        <LayerPanel />
      </div>

      {/* Bottom-Right Collapsible Legend */}
      <div className="absolute bottom-3 right-3 z-10 hidden sm:block">
        <LegendPanel />
      </div>

      {/* Mapbox Token Dialog */}
      <Dialog
        open={apiKeyModalOpen}
        onOpenChange={setApiKeyModalOpen}
        title="Mapbox Access Token"
        description="Stored locally in your browser if not provided by backend .env."
      >
        <div className="space-y-3">
          <input
            type="text"
            value={tokenInput}
            onChange={(e) => setTokenInput(e.target.value)}
            placeholder="pk.eyJ1..."
            className="w-full rounded-xl border border-white/[0.1] bg-[#121212] px-3 py-2 text-xs text-white focus:border-[#38bdf8] focus:outline-none"
          />
          <Button
            variant="primary"
            className="w-full justify-center"
            onClick={() => {
              setMapboxToken(tokenInput.trim());
              setApiKeyModalOpen(false);
            }}
          >
            Save & Apply Token
          </Button>
        </div>
      </Dialog>
    </div>
  );
}
